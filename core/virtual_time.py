# Make XTulator's timing.c use a virtual clock (advanced by the main loop from the instruction count).
import sys, re
p = sys.argv[1]
s = open(p).read()
old = "gettimeofday(&tv, NULL);\n\ttiming_cur = (uint64_t)tv.tv_sec * 1000000 + (uint64_t)tv.tv_usec;"
n = s.count(old)
assert n == 3, n
s = s.replace(old, "timing_cur = timing_now_us();")
hook = 'uint64_t timing_cur;\n'
assert hook in s
s = s.replace(hook, '''uint64_t timing_virtual_us = 0;
int timing_virtual_enable = 0;
static uint64_t timing_now_us(void) {
	if (timing_virtual_enable) return timing_virtual_us;
	struct timeval tv;
	gettimeofday(&tv, NULL);
	return (uint64_t)tv.tv_sec * 1000000 + (uint64_t)tv.tv_usec;
}
''' + hook, 1)
open(p, "w").write(s)
print("patched", n, "time sources")

# Fractional timer intervals. A timer's interval was whole microseconds, so 1e6/47727 = 20.95 us
# became 20: the PIT's tick ran 4.76 % fast (1.25 MHz instead of 1.193182 MHz) against the CPU
# and the CGA status bits. A game that measures a frame with the PIT and then times its raster
# interrupt with it (Ironman Super Off Road) fired that interrupt later every frame, and spent the
# whole frame waiting for the next vertical retrace inside it. Now the fraction is kept and
# accumulated, so a timer's long-run rate is exact.
s = open(p).read()
def sub(old, new, count=1):
    global s
    assert s.count(old) == count, (old, s.count(old))
    s = s.replace(old, new)
sub("timers[i].previous += timers[i].interval;\n",
    "timers[i].previous += timers[i].interval;\n"
    "\t\t\t\ttimers[i].acc += timers[i].frac;                    /* the interval's fraction */\n"
    "\t\t\t\tif (timers[i].acc >= 65536) { timers[i].acc -= 65536; timers[i].previous++; }\n")
sub("\ttimers[timers_count].interval = interval;\n",
    "\ttimers[timers_count].interval = interval;\n\ttimers[timers_count].frac = 0;\n\ttimers[timers_count].acc = 0;\n")
sub("\treturn timing_addTimerUsingInterval(callback, data, (uint64_t)((double)timing_freq / frequency), enabled);",
    "\tdouble iv = (double)timing_freq / frequency;\n"
    "\tuint32_t t = timing_addTimerUsingInterval(callback, data, (uint64_t)iv, enabled);\n"
    "\tif (t != TIMING_ERROR) timers[t].frac = (uint32_t)((iv - (double)(uint64_t)iv) * 65536.0);\n"
    "\treturn t;")
sub("\ttimers[tnum].interval = interval;\n}", "\ttimers[tnum].interval = interval;\n\ttimers[tnum].frac = 0;\n}")
sub("\ttimers[tnum].interval = (uint64_t)((double)timing_freq / frequency);\n}",
    "\tdouble iv = (double)timing_freq / frequency;\n"
    "\ttimers[tnum].interval = (uint64_t)iv;\n"
    "\ttimers[tnum].frac = (uint32_t)((iv - (double)(uint64_t)iv) * 65536.0);\n}")
open(p, "w").write(s)
h = p[:-1] + "h"                                      # timing.h: the two fields
t = open(h).read()
assert "\tuint64_t previous;\n" in t
t = t.replace("\tuint64_t previous;\n", "\tuint64_t previous;\n\tuint32_t frac, acc;\t/* interval fraction (1/65536 us) and its running sum */\n", 1)
open(h, "w").write(t)
print("fractional timer intervals")

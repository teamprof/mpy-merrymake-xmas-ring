# Copyright 2026 teamprof.net@gmail.com
#
# Permission is hereby granted, free of charge, to any person obtaining a copy of this
# software and associated documentation files (the "Software"), to deal in the Software
# without restriction, including without limitation the rights to use, copy, modify,
# merge, publish, distribute, sublicense, and/or sell copies of the Software, and to
# permit persons to whom the Software is furnished to do so, subject to the following
# conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
# INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A
# PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
# HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
# OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE
# SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
import uasyncio as asyncio
import time

from mpyprof.log import Debug


# ============ Power-Saving CPU Load Profiler ============
class _WorkTimer:
    """Reusable timer for active code blocks (zero heap allocations in loops)"""
    def __init__(self, profiler, name):
        self.profiler = profiler
        self.name = name
        self.t0 = 0

    def __enter__(self):
        self.t0 = time.ticks_us()

    def __exit__(self, exc_type, exc_val, exc_tb):
        dt = time.ticks_diff(time.ticks_us(), self.t0)
        self.profiler.record(self.name, dt)


class TaskProfiler:
    def __init__(self, report_interval_ms=1000):
        self.interval_ms = report_interval_ms
        self.active_us = 0
        self.load = 0
        # name -> [calls, total_us, max_us]
        self.task_stats = {}

    def record(self, name, dt_us):
        """Log active execution time for a single work cycle"""
        self.active_us += dt_us
        s = self.task_stats.get(name)
        if s is None:
            self.task_stats[name] = [1, dt_us, dt_us]
        else:
            s[0] += 1
            s[1] += dt_us
            if dt_us > s[2]:
                s[2] = dt_us

    def measure(self, name):
        """Context manager to time ONLY active CPU work (excluding await sleeps)"""
        return _WorkTimer(self, name)

    async def _reporter(self):
        last_ms = time.ticks_ms()
        while True:
            # Sleeps the CPU via __WFE() until report_interval_ms elapses
            await asyncio.sleep_ms(self.interval_ms)

            now_ms = time.ticks_ms()
            elapsed_us = time.ticks_diff(now_ms, last_ms) * 1000
            last_ms = now_ms

            if elapsed_us > 0:
                self.load = min(100, (self.active_us * 100) // elapsed_us)
            else:
                self.load = 0

            bar_len = self.load // 5
            bar = "#" * bar_len + "-" * (20 - bar_len)
            warn = " <-- HIGH! Audio may glitch" if self.load > 70 else ""
            # Debug.log(f"[CPU] {self.load:3}% [{bar}] active={self.active_us // 1000}ms{warn}")

            # Reset window counter
            self.active_us = 0

    def reset_task_stats(self):
        """Reset all per-task counters in-place (zero heap allocation)"""
        for s in self.task_stats.values():
            s[0] = 0
            s[1] = 0
            s[2] = 0

    def print_task_stats(self):
        Debug.log("--- Per-Task Stats (calls | avg_us | max_us) ---")
        for name, stats in self.task_stats.items():
            calls, total_us, max_us = stats
            avg_us = total_us // calls if calls else 0
            Debug.log(f"  {name:8}: {calls:5} calls | avg={avg_us:5}us | max={max_us:5}us")
            # Reset counters after printing
            stats[0] = 0
            stats[1] = 0
            stats[2] = 0

    def start(self):
        asyncio.create_task(self._reporter())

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
import utime
from machine import RTC

from mpyprof.mpyprof import mpyProf
from mpyprof.log import Debug
from utils.rtc import get_local_time_str, get_local_time
from app_event import AppEvent


###############################################################################
SIMULATION = False
# SIMULATION = True

# Hong Kong Time (UTC+8) = 8 * 3600 seconds
TZ_OFFSET_SEC = 8 * 3600

###############################################################################
class App(mpyProf):

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):  # Prevent re-initialization on subsequent calls
            super().__init__()
            self._initialized = True
            self._started = False
            self._syncNtp = False
            self._class_name = type(self).__name__
            # self._led = Pin(25,Pin.OUT)     # Onboard blue LED on Pro Micro nRF52840

    @classmethod
    def get_instance(cls, *args, **kwargs):
        return cls(*args, **kwargs)
    

    async def _timer_1hz(self, interval=1):
        """ generate timer event: 1Hz """
        while True:
            await asyncio.sleep(interval)
            await self.post_event(AppEvent.Timer1Hz)


    async def start(self, app_context, profiler = None):
        """ app task """
        if self._started:
            Debug.log(f'{self._class_name}: already started')
            return

        self._started = True
        self._profiler = profiler

        Debug.log(f'{self._class_name}: start() ...')
        self._app_context = app_context
        self._handlers = {
            AppEvent.SyncNtp: self._handler_sync_ntp,
            AppEvent.Timer1Hz: self._handler_timer1hz,
        }

        if not SIMULATION:
            # normal operation
            net = self._app_context.net
            asyncio.create_task(net.start(app_context, profiler=profiler))
            self.timer_task = asyncio.create_task(self._timer_1hz())
        else:
            #######################################################################
            # fast simulate test
            interval = 1        # test for seconds
            self._step_inc = 1  # increase 1 second on every timer event
            # interval = 0.05     # test for hours and minutes
            # self._step_inc = 60 # increase 60 seconds on every timer event

            # Set RTC to 24 Dec 2026 23:59:55 (23:59:55 HKT = 15:59:55 UTC)
            # Format: (year, month, day, weekday, hours, minutes, seconds, subseconds)
            rtc = RTC()
            #rtc.datetime((2026, 11, 20, 0, 15, 59, 40, 0)) # test NOT_DECEMBER
            #rtc.datetime((2026, 12, 10, 0, 15, 59, 40, 0)) # test COUNTDOWN
            #rtc.datetime((2026, 12, 24, 4, 15, 59, 40, 0)) # test Xmas after 20s
            #rtc.datetime((2026, 12, 25, 5, 15, 59, 50, 0)) # test boxing day after 10s
            rtc.datetime((2026, 12, 26, 6, 15, 0, 55, 0))   # test boxing day
            self._test_sec = utime.time()

            self._syncNtp = True

            self.timer_task = asyncio.create_task(self._timer_1hz(interval))
            Debug.log(f'{self._class_name}: _test_sec {self._test_sec}')
            #######################################################################

        await super().message_loop_forever()


    ###############################################################################
    async def _handler_sync_ntp(self, msg):
        self._syncNtp = True


    async def _handler_timer1hz(self, msg):
        """ Timer 1Hz handler """

        if SIMULATION:
            self._test_sec += self._step_inc
            Debug.log(f'{self._class_name}: _test_sec {self._test_sec}')
            t = utime.localtime(self._test_sec)
            year = t[0] 
            month = t[1]
            day = t[2]
            hour = t[3]
            minute = t[4]
            second = t[5]
            tm_wday = t[6]
            tm_yday = t[7]
            t = (year, month, day, tm_wday, hour, minute, second, 0)
            rtc = RTC()
            rtc.datetime(t)

        if self._syncNtp:
            Debug.log(f'{self._class_name}: Current Time: {get_local_time_str()}')
        else:
            Debug.log(f'{self._class_name}: handler_timer1hz')

        await self._app_context.strip.post_event(event=AppEvent.Timer1Hz, arg0=self._syncNtp)
        # self._led.value(not self._led.value())

    ###############################################################################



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
import utime
# import utime
# from machine import Pin

from mpyprof.mpyprof import mpyProf
from mpyprof.log import Debug
from peripherals.leds import Leds
from utils.rtc import get_local_time
from app_event import AppEvent
from colors import RED, GREEN, YELLOW, BLUE, ORANGE
from ui.scenes import Scenes

###############################################################################
# Animation frame interval: 50 ms = 20 fps, smooth enough for the scenes.
# (The 1 Hz timer only decides the state; it must not drive the animation.)
ANIMATION_INTERVAL_MS = 50

###############################################################################
class StripState:
    """Display state, decided from RTC sync + local date."""
    RTC_UNSYNCED = 0    # RTC not synced yet: red X blinking at 0.5 Hz
    NOT_DECEMBER = 1    # synced, but not December: green + at 0.5 Hz
    COUNTDOWN = 2       # 1-24 Dec: Advent countdown
    ON_XMAS_DAY = 3     # 25 Dec
    ON_BOXING_DAY = 4   # 26 Dec
    AFTER_XMAS = 5      # 27-31 Dec

    NAMES = {
        RTC_UNSYNCED: 'rtc-unsynced',
        NOT_DECEMBER: 'not-december',
        COUNTDOWN: 'countdown',
        ON_XMAS_DAY: 'on_xmas_day',
        ON_BOXING_DAY: 'on_boxing_day',
        AFTER_XMAS: 'after-xmas',
    }


###############################################################################
class Strip(mpyProf):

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
            self._state = None
            self._blink_task = None
            self._blink_color = RED
            self._blink_shape = 'x'
            self._countdown_task = None
            self._class_name = type(self).__name__


    @classmethod
    def get_instance(cls, *args, **kwargs):
        return cls(*args, **kwargs)
    

    async def start(self, app_context, profiler = None):
        """ LED Strip task """
        if self._started:
            Debug.log(f'{self._class_name}: already started')
            return

        self._started = True
        self._profiler = profiler

        Debug.log(f'{self._class_name}: start() ...')
        self._app_context = app_context
        self._handlers = {
            AppEvent.Timer1Hz: self._handler_timer1hz,
        }

        self._leds = Leds()
        self._scenes = Scenes(self._leds)
        self._anim_start_ms = utime.ticks_ms()
        self.animation_task = asyncio.create_task(self._animation_loop())
        
        await super().message_loop_forever()


    ###############################################################################
    async def _handler_timer1hz(self, msg):
        """ Timer 1Hz handler: update state from sync flag + date """
        is_sync_ntp = msg.arg0
        state = self._decide_state(is_sync_ntp)
        if state == self._state:
            return

        Debug.log(f'{self._class_name}: state -> {StripState.NAMES[state]}')
        self._state = state
        # Cancel the previous state's task before starting the new one.
        # (Clearing the handle without cancelling would leave the old
        # blink/countdown loop running and fighting the new display.)
        self._stop_blink()
        self._stop_countdown()

        if state == StripState.RTC_UNSYNCED:
            self._start_blink(RED, 'x')
        elif state == StripState.NOT_DECEMBER:
            self._start_blink(GREEN, '+')
        elif state == StripState.COUNTDOWN:
            self._start_countdown()
        elif state in (StripState.ON_XMAS_DAY, StripState.ON_BOXING_DAY):
            # Start the festive loop from its first scene on entry,
            # not from wherever the boot-time phase happens to be.
            self._anim_start_ms = utime.ticks_ms()
        else:  # AFTER_XMAS
            self._leds.show_blank()

    ###############################################################################
    def _decide_state(self, is_sync_ntp):
        if not is_sync_ntp:
            return StripState.RTC_UNSYNCED
        t = get_local_time()
        month, day = t[1], t[2]
        if month != 12:
            return StripState.NOT_DECEMBER
        if day == 25:
            return StripState.ON_XMAS_DAY
        if day == 26:
            return StripState.ON_BOXING_DAY
        if day < 25:
            return StripState.COUNTDOWN
        return StripState.AFTER_XMAS

    def _start_blink(self, color, shape):
        self._blink_color = color
        self._blink_shape = shape
        if self._blink_task is None:
            self._blink_task = asyncio.create_task(self._blink_loop())

    def _stop_countdown(self):
        if self._countdown_task is not None:
            self._countdown_task.cancel()
            self._countdown_task = None

    def _stop_blink(self):
        if self._blink_task is not None:
            self._blink_task.cancel()
            self._blink_task = None

    async def _blink_loop(self):
        """0.5 Hz blink: shape on for 1000 ms, blank for 1000 ms."""
        try:
            while True:
                if self._blink_shape == 'x':
                    self._scenes.cross(self._blink_color)
                else:
                    self._scenes.positive(self._blink_color)
                await asyncio.sleep_ms(1000)
                self._leds.show_blank()
                await asyncio.sleep_ms(1000)
        except asyncio.CancelledError:
            pass

    async def _animation_loop(self):
        """Draw animation frames at 20 fps for the festive states.
        Other states are drawn by their own blink/countdown tasks."""
        while True:
            if self._state in (StripState.ON_XMAS_DAY, StripState.ON_BOXING_DAY):
                now_ms = utime.ticks_diff(utime.ticks_ms(), self._anim_start_ms)
                if self._state == StripState.ON_XMAS_DAY:
                    self._scenes.christmas_day(now_ms)
                else:
                    self._scenes.boxing_day(now_ms)
                self._leds.write()
            await asyncio.sleep_ms(ANIMATION_INTERVAL_MS)

    def _start_countdown(self):
        if self._countdown_task is None:
            self._countdown_task = asyncio.create_task(self._countdown_loop())

    async def _countdown_loop(self):
        """Countdown sequence, 1 s per step, repeating:
        arc, off, tens digit, off, ones digit, off."""
        try:
            while True:
                # Final ten seconds before Christmas midnight: show the
                # ones digit of the seconds remaining, in blue, updating
                # every second (0 at 23:59:50, then 9, 8, ... 1).
                t = get_local_time()
                if t[1] == 12 and t[2] == 24:
                    secs_left = 86400 - (t[3] * 3600 + t[4] * 60 + t[5])
                    if 1 <= secs_left <= 10:
                        self._scenes.digit(secs_left % 10, BLUE)
                        await asyncio.sleep_ms(1000)
                        continue
                days_left = 25 - t[2]
                self._show_countdown()                      # 1. arc
                await asyncio.sleep_ms(1000)
                self._leds.show_blank()                     #    off
                await asyncio.sleep_ms(1000)
                if days_left >= 10:
                    self._scenes.digit(days_left // 10, ORANGE)  # 2. tens
                    await asyncio.sleep_ms(1000)
                    self._leds.show_blank()                 # 3. off
                    await asyncio.sleep_ms(1000)
                self._scenes.digit(days_left % 10, GREEN)  # 4. ones
                await asyncio.sleep_ms(1000)
                self._leds.show_blank()                     #    off
                await asyncio.sleep_ms(1000)
        except asyncio.CancelledError:
            pass

    def _show_countdown(self):
        t = get_local_time()
        days_left = 25 - t[2]
        self._leds.clear()
        slots = list(range(22, 38)) + list(range(10, 22))  # outer, then middle
        for diagram_no in slots[:days_left]:
            self._leds.set_diagram_led(diagram_no, YELLOW)
        self._leds.set_diagram_led(1, YELLOW)
        # Connect the centre to the arc endpoint: light the nearest
        # inner- and middle-ring LEDs on the way out to it.
        # e.g. 10 days left: endpoint 31, connection 1 -> 7 -> 17 -> 31.
        if 1 <= days_left <= 16:
            angle = (days_left - 1) * 22.5      # degrees clockwise from top
            inner = 2 + int(angle / 45 + 0.5) % 8
            middle = 10 + int(angle / 30 + 0.5) % 12
            self._leds.set_diagram_led(inner, YELLOW)
            self._leds.set_diagram_led(middle, YELLOW)
        self._leds.write()


    ###############################################################################
    def get_time(self):
        t = get_local_time()
        return t[3], t[4], t[5]


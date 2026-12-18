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
import network
import ntptime
import utime

from mpyprof.mpyprof import mpyProf
from mpyprof.log import Debug
from app_event import AppEvent

try:
    from private import secrets
except ImportError:
    import secrets


###############################################################################
class Net(mpyProf):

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
            self._class_name = type(self).__name__

    @classmethod
    def get_instance(cls, *args, **kwargs):
        return cls(*args, **kwargs)
    

    async def start(self, app_context, profiler = None):
        """ Network task """
        if self._started:
            Debug.log(f'{self._class_name}: already started')
            return

        self._started = True
        self._profiler = profiler

        Debug.log(f'{self._class_name}: start() ...')
        self._app_context = app_context
        self._handlers = {
            AppEvent.ConnectWifi: self._handler_connect_wifi,
            AppEvent.SyncNtp: self._handler_sync_ntp,
            AppEvent.Timer1Hz: self._handler_timer1hz,
        }

        await self.post_event(event=AppEvent.ConnectWifi)
        await super().message_loop_forever()


    ###############################################################################
    async def _handler_sync_ntp(self, msg):
        """ action: sync ntp """
        Debug.log(f'{self._class_name}: _handler_sync_ntp')
        if await self.sync_ntp():
            await self._app_context.app.post_event(event=AppEvent.SyncNtp)
        else:
            # retry sync NTP after some time
            Debug.log(f'{self._class_name}: sync NTP failed: retry later')
            await asyncio.sleep_ms(2000)
            await self.post_event(event=AppEvent.SyncNtp)


    async def _handler_connect_wifi(self, msg):
        """ action: connect wifi """
        Debug.log(f'{self._class_name}: _handler_connect_wifi')
        if await self.connect_wifi(secrets.wifi['ssid'], secrets.wifi['password']):
            await self.post_event(event=AppEvent.SyncNtp)
        else:
            # retry wifi connection after some time
            Debug.log(f'{self._class_name}: connect WiFi failed: retry later')
            await asyncio.sleep_ms(2000)
            await self.post_event(event=AppEvent.ConnectWifi)


    async def _handler_timer1hz(self, msg):
        """ Timer 1Hz handler """
        Debug.log(f'{self._class_name}: handler_timer1hz')


    ###############################################################################
    async def connect_wifi(self, ssid, password, timeout_s=15):
        wlan = network.WLAN(network.STA_IF)

        if wlan.isconnected():
            return True

        if not wlan.active():
            wlan.active(True)
            await asyncio.sleep_ms(100)
        else:
            # Clear any lingering mid-connection state from a previous attempt/reboot
            try:
                wlan.disconnect()
                await asyncio.sleep_ms(100)
            except OSError:
                wlan.active(False)
                await asyncio.sleep_ms(100)
                wlan.active(True)
                await asyncio.sleep_ms(100)

        # Catch state errors safely if an overlapping message arrives
        try:
            Debug.log(f"{self._class_name}: Connecting to Wi-Fi: {ssid}...")
            wlan.connect(ssid, password)
            for _ in range(timeout_s * 2):
                if wlan.isconnected():
                    break
                await asyncio.sleep_ms(500)

            if wlan.isconnected():
                Debug.log(f"{self._class_name}: Wi-Fi connected: {wlan.ifconfig()[0]}")
                return True
            else:
                Debug.log(f"{self._class_name}: Wi-Fi connection failed")
                return False
            
        except OSError as e:
            Debug.log(f"{self._class_name}: Wi-Fi connect state error, resetting radio: {e}")
            wlan.active(False)
            await asyncio.sleep_ms(200)
            wlan.active(True)
            return False


    async def sync_ntp(self, retries=3, host="pool.ntp.org"):
        ntptime.host = host
        for attempt in range(1, retries + 1):
            try:
                ntptime.settime()  # Syncs RTC to UTC
                Debug.log(f"{self._class_name}: NTP time synced (UTC)")
                return True
            except Exception as e:
                Debug.log(f"{self._class_name}: NTP sync attempt {attempt} failed: {e}")
                # await asyncio.sleep(2)
        return False




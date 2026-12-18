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
import sys 
import os 
import machine 

from mpyprof.log import Debug
from app_ver import AppVersion


def get_info(): 
    platform = sys.platform 
    uname = os.uname() 

    info = { 
        'platform': platform, 
        'machine': uname.machine, 
        'sysname': uname.sysname, 
        'version': uname.version, 
        'unique_id': machine.unique_id().hex(), 
    } 

    # Normalize to a friendly name 
    if 'esp32' in platform: 
        info['mcu'] = 'ESP32 family' 
        try: 
            import esp32 
            info['flash_size'] = esp32.flash_size() 
        except Exception: 
            pass 

    elif 'nrf' in platform: 
        info['mcu'] = 'nRF52840' 

    elif platform == 'rp2': 
        info['mcu'] = 'RP2040 / RP2350' 

    elif platform == 'stm32': 
        info['mcu'] = 'STM32' 

    else: 
        info['mcu'] = platform 

    # CPU freq if available 
    try: 
        info['freq_mhz'] = machine.freq() // 1_000_000 
    except Exception: 
        pass 

    return info 

 
def print_info():
    info = get_info()
    Debug.log(f'{__name__}: ============================================================================')
    Debug.log(f'{__name__}: App Firmware version: {AppVersion.get_firmware_version_string()}')
    Debug.log(f'{__name__}: machine: {info["machine"]}')
    Debug.log(f'{__name__}: platform: {info["platform"]}')
    # Debug.log(f'{__name__}: unique_id: {info["unique_id"]}')
    Debug.log(f'{__name__}: freq_mhz: {info["freq_mhz"]}')
    Debug.log(f'{__name__}: version: {info["version"]}')
    Debug.log(f'{__name__}: ============================================================================')

    # for k, v in get_info().items(): 
    #     print(f"{k}: {v}") 
 

 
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
from machine import Pin
import neopixel 

from mpyprof.log import Debug
from colors import *

###############################################################################
LED_PIN  = 5
NUM_LEDS = 37
# BRIGHTNESS = 0.1      # 0.0 - 1.0, keep low, 37 LEDs get hot 

# Ring layout
# 0=center, 1-8=inner(8), 9-20=middle(12), 21-36=outer(16) 
CENTER = 0 
INNER_START = 1       # 8 LEDs 
MIDDLE_START = 9      # 12 LEDs = HOURS 
OUTER_START = 21      # 16 LEDs = MINUTES / SECONDS 




###############################################################################
class Leds(neopixel.NeoPixel):
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, pin=Pin(LED_PIN , Pin.OUT), num_leds=NUM_LEDS):
        if not hasattr(self, '_initialized'):  # Prevent re-initialization on subsequent calls
            super().__init__(pin, num_leds)
            self._initialized = True
            self._strip_on = False
        self.clear()

    @classmethod
    def get_instance(cls, *args, **kwargs):
        return cls(*args, **kwargs)


    ###############################################################################


    ###############################################################################
    def clear(self):
        self.fill(BLACK)

    def set_diagram_led(self, diagram_no, color):
        """Set one LED by diagram number (1-37), applying brightness."""
        self[diagram_no - 1] = self.apply_brightness(color)

    def show_blank(self):
        self.clear()
        self.write()


    def apply_brightness(self, color): 
        return tuple(int(c * BRIGHTNESS) for c in color) 

 
    def dim_color(self, color, factor): 
        # factor 0.0 - 1.0 
        return tuple(int(c * factor) for c in color) 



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

# Animation scenes ported from xmas_xiao_esp32c3.py.
# Each scene draws one frame for now_ms into the Leds buffer; the caller
# (Strip animation task, every 50 ms) writes it out.

import math

RINGS = ((2, 8), (10, 12), (22, 16))  # (first diagram LED, count)
# Tree outline: two sloping edges meeting at the top (10), widening to
# the base row 17-16-15. Interior is dimmer green with ornaments.
TREE_EDGE_LEDS = (10, 21, 20, 18, 17, 11, 12, 14, 15)  # 19 and 13 off
TREE_FILL_LEDS = (1, 2, 3, 5, 6, 7, 9)  # centre + inner minus 8, 4
TREE_ORNAMENT_LEDS = (9, 3, 8, 4, 7, 5)
TREE_STAR = 22
TREE_TRUNK = 30
ORNAMENT_COLOURS = ((255, 30, 30), (255, 180, 0), (40, 120, 255), (255, 80, 200))

# Positive (+) shape in diagram numbers, no outer ring: vertical column
# 10-2-1-6-16 and horizontal row 19-8-1-4-13.
CROSS_LEDS = (10, 2, 6, 16, 19, 8, 1, 4, 13)  # + without the outer ring

# X shape in diagram numbers: centre + inner-ring diagonals only.
X_LEDS = (9, 3, 1, 5, 7)

# Hand-picked digit shapes in diagram numbers (same sets as digit-test.py).
DIGIT_LEDS = {
    0: tuple(range(2, 10)),   # whole inner ring
    1: (10, 2, 1, 6, 16),
    2: (21, 10, 11, 3, 1, 7, 17, 16, 15),
    3: (21, 10, 11, 3, 1, 8, 5, 15, 16, 17),
    4: (19, 20, 21, 10, 8, 1, 4, 13, 2, 6, 16),
    5: (10, 21, 9, 1, 5, 15, 16, 11, 17),
    6: (10, 21, 20, 19, 18, 17, 16, 15, 14, 4, 1, 8, 11),
    7: (20, 21, 10, 11, 3, 1, 6, 16),
    8: (21, 10, 9, 1, 7, 17, 16, 15, 5, 3, 11),
    9: (10, 21, 20, 8, 1, 6, 16, 11, 3),
}


def _pulse(now_ms, period, phase):
    return 0.5 + 0.5 * math.sin(((now_ms % period) / period + phase) * 6.28318)


def _hash01(seed):
    x = (seed * 251 + 11) & 0xFFFF
    x ^= (x << 7) & 0xFFFF
    x ^= x >> 9
    return (x & 0xFF) / 255.0


class Scenes:
    def __init__(self, leds):
        self._leds = leds

    def _set(self, diagram_no, color, factor=1.0):
        self._leds.set_diagram_led(
            diagram_no, self._leds.dim_color(color, factor))

    def _ring(self, ring, pos, color, factor=1.0):
        start, count = RINGS[ring]
        self._set(start + (pos % count), color, factor)

    def positive(self, color):
        """Draw a cross (+) in the given colour and write it out."""
        self._leds.clear()
        for diagram_no in CROSS_LEDS:
            self._leds.set_diagram_led(diagram_no, color)
        self._leds.write()

    def cross(self, color):
        """Draw an X in the given colour and write it out."""
        self._leds.clear()
        for diagram_no in X_LEDS:
            self._leds.set_diagram_led(diagram_no, color)
        self._leds.write()

    def digit(self, digit, color):
        """Draw one digit 0-9 in the given colour and write it out."""
        self._leds.clear()
        for diagram_no in DIGIT_LEDS[digit]:
            self._leds.set_diagram_led(diagram_no, color)
        self._leds.write()

    # Radial spokes centre -> inner -> middle -> outer. Only the four
    # cardinal directions line up exactly (rings have 8/12/16 LEDs).
    SPOKES = ((1, 2, 10, 22),    # top
              (1, 4, 13, 26),    # right
              (1, 6, 16, 30),    # bottom
              (1, 8, 19, 34))    # left

    def spoke(self, now_ms):
        """Rotating gold spoke, stepping clockwise every 400 ms."""
        self._leds.clear()
        for i in range(RINGS[2][1]):
            self._ring(2, i, (10, 20, 60), 0.5)
        step = (now_ms // 400) % 4
        for diagram_no in self.SPOKES[step - 1]:      # fading trail
            self._set(diagram_no, (255, 180, 0), 0.25)
        for diagram_no in self.SPOKES[step]:
            self._set(diagram_no, (255, 200, 60))
        self._set(1, (255, 255, 255))

    def tree(self, now_ms):
        self._leds.clear()
        # Faint snowy outer ring behind the tree.
        for i in range(RINGS[2][1]):
            self._ring(2, i, (10, 20, 60), _pulse(now_ms, 2400, _hash01(i + 40)))
        # Centre + inner fill solid green (8 and 4 off).
        for lid in TREE_FILL_LEDS:
            self._set(lid, (0, 180, 40))
        # Bright green outline so the triangle reads clearly.
        for lid in TREE_EDGE_LEDS:
            self._set(lid, (0, 200, 50), 0.8 + 0.2 * _pulse(now_ms, 1600, _hash01(lid)))
        # Trunk: middle-ring base centre + outer bottom.
        self._set(16, (140, 70, 25))
        self._set(TREE_TRUNK, (140, 70, 25))
        self._set(TREE_STAR, (255, 200, 40), 0.55 + 0.45 * _pulse(now_ms, 1200, 0))

    # Hand-picked wreath LEDs (red), everything else off.
    WREATH_LEDS = (9, 21, 37, 22, 23, 11, 3, 12, 25, 26, 27, 14, 5, 15,
                   29, 30, 31, 17, 7, 18, 33, 34, 35, 20)

    def wreath(self, now_ms):
        self._leds.clear()
        for lid in self.WREATH_LEDS:
            self._set(lid, (255, 25, 25))
        # Rotating green spoke: top, right, bottom, left.
        spoke = ((1, 2, 10), (1, 4, 13), (1, 6, 16), (1, 8, 19))
        for lid in spoke[(now_ms // 400) % 4]:
            self._set(lid, (0, 200, 50))

    def candy_cane(self, now_ms):
        # All inner-ring LEDs on in red, centre LED off. The stick is
        # one white middle-ring LED + one white outer-ring LED at the
        # same angle, rotating clockwise around the ring.
        self._leds.clear()
        for i in range(RINGS[0][1]):
            self._ring(0, i, (235, 20, 30))
        step = (now_ms // 200) % 16
        stick = (255, 245, 235)
        self._ring(2, step, stick)                       # outer LED
        self._ring(1, int(step * 12 / 16 + 0.5), stick)  # middle LED

    # Snowflake: centre + inner ring, eight arms through the middle
    # ring to every second outer LED.
    SNOWFLAKE_LEDS = (1, 2, 4, 6, 8,
                      10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21,
                      22, 24, 26, 28, 30, 32, 34, 36)

    def snow(self, now_ms):
        # White snowflake shape; the inner- and outer-ring LEDs rotate
        # clockwise together, one position every 400 ms. Centre and
        # middle ring stay steady.
        self._leds.clear()
        self._set(1, (255, 255, 255), 0.9)
        for i in range(RINGS[1][1]):
            self._ring(1, i, (255, 255, 255), 0.9)
        step = (now_ms // 400) % 16
        for base in (0, 2, 4, 6):
            self._ring(0, base + step, (255, 255, 255))
        for base in (0, 2, 4, 6, 8, 10, 12, 14):
            self._ring(2, base + step, (255, 255, 255))

    def _burst(self, now_ms, colours, cycle_ms):
        self._leds.clear()
        cycle = now_ms % cycle_ms
        burst = (now_ms // cycle_ms) % 4
        radius = cycle / cycle_ms * 3.6
        color = colours[burst]
        if radius < 0.7:
            self._set(1, color, 1.0 - radius)
        for ring in range(3):
            dist = abs(radius - (ring + 1))
            if dist > 0.85:
                continue
            factor = 1.0 - dist / 0.85
            for i in range(RINGS[ring][1]):
                sparkle = 1.0 if (i + burst) % 2 == 0 else 0.35
                self._ring(ring, i, color, factor * sparkle)

    def fireworks(self, now_ms):
        self._burst(now_ms, ((255, 40, 40), (40, 255, 90),
                             (255, 190, 0), (120, 160, 255)), 1600)

    def gift_burst(self, now_ms):
        self._burst(now_ms, ((0, 200, 200), (255, 195, 50),
                             (235, 240, 255), (255, 120, 190)), 1800)

    def gift_box(self, now_ms):
        # One LED spiralling outward: centre first, then the top of
        # the inner ring rotating clockwise, then the middle ring,
        # then the outer ring. 180 ms per step, 37 steps in total
        # (6.66 s, so the full spiral fits its 7 s Boxing Day slot;
        # at 200 ms it needed 7.4 s and the last outer LEDs were cut).
        # now_ms is time since this scene started (see boxing_day).
        self._leds.clear()
        step = min(now_ms // 180, 36)
        if step == 0:
            self._set(1, (40, 120, 255))            # centre, blue
        elif step <= 8:
            self._ring(0, step - 1, (40, 120, 255))  # inner, blue
        elif step <= 20:
            self._ring(1, step - 9, (40, 120, 255))  # middle, blue
        else:
            self._ring(2, step - 21, (40, 120, 255))  # outer, blue

    def bell(self, now_ms):
        """Ringing bell: gold dome, red rim, clapper swinging left-right
        every 250 ms, with three outer LEDs travelling round the bell."""
        self._leds.clear()
        step = (now_ms // 250) % 8           # shared by clapper + outer LEDs
        # Dome and body (diagram LEDs), gold with a gentle shimmer
        body = (21, 10, 11, 9, 3, 20, 12, 8, 4, 19, 13)
        for lid in body:
            self._set(lid, (255, 190, 50),
                      0.75 + 0.25 * _pulse(now_ms, 1000, lid / 37))
        self._set(2, (255, 220, 120))        # top knob
        self._set(1, (255, 255, 255))        # white centre LED
        # Rim, red
        for lid in (18, 17, 16, 15, 14):
            self._set(lid, (220, 30, 45))
        # White clapper on the inner ring, at the same angle as the
        # travelling outer LEDs: starts at 6 o'clock (LED 6), swings
        # clockwise to 9 o'clock (LED 8), back through the bottom to
        # 3 o'clock (LED 4), then back to 6 o'clock.
        clapper = (6, 7, 8, 7, 6, 5, 4, 5)[step]
        self._set(clapper, (255, 240, 200))
        # Three outer LEDs travel around the bell: start at 6 o'clock
        # (LED 30), clockwise in 45-degree steps (2 LED positions) to
        # 9 o'clock (LED 34), back through the bottom to 3 o'clock
        # (LED 26), then back to 6 o'clock. One step per 250 ms, in
        # time with the clapper.
        centre = (8, 10, 12, 10, 8, 6, 4, 6)[step]
        for offset in (-1, 0, 1):
            self._ring(2, centre + offset, (255, 215, 90))

    def _gold_star_overlay(self, now_ms, counter_clockwise=False):
        self._set(1, (255, 200, 40), 0.7 + 0.3 * _pulse(now_ms, 1000, 0))
        for i in range(RINGS[2][1]):
            step = now_ms // 300
            if (i - step if counter_clockwise else i + step) % 8 == 0:
                self._ring(2, i, (255, 215, 90))

    def christmas_day(self, now_ms):
        """25 Dec: bell -> tree -> wreath -> candy cane -> fireworks, 6 s each."""
        phase = (now_ms // 6000) % 5
        # Phase-relative time, so every scene starts from its first
        # frame on every loop (bell at 6 o'clock, wreath spoke at the
        # top, candy-cane stick at the top), not mid-animation.
        scene_ms = now_ms % 6000
        (self.bell, self.tree, self.wreath, self.candy_cane,
         self.fireworks)[phase](scene_ms)
        # No gold-star overlay on the bell (its outer-ring sparkles
        # would obscure the travelling trio), the wreath (kept calm), or
        # the candy cane (rotating white stick is the only motion).
        if phase not in (0, 2, 3):
            self._gold_star_overlay(scene_ms, counter_clockwise=(phase in (1, 4)))  # tree + fireworks

    def boxing_day(self, now_ms):
        """26 Dec: gift box -> gift burst -> snow -> wreath, 7 s each."""
        phase = (now_ms // 7000) % 4
        # Phase-relative time, so every scene starts from its first
        # frame on every loop (gift spiral at the centre, gift burst
        # at the centre, snowflake arms at the top), not mid-animation.
        scene_ms = now_ms % 7000
        if phase == 0:
            self.gift_box(scene_ms)
        elif phase == 1:
            self.gift_burst(scene_ms)
        elif phase == 2:
            self.snow(scene_ms)
        else:
            self.wreath(scene_ms)
            self._set(1, (255, 190, 110), 0.6 + 0.4 * _pulse(scene_ms, 2000, 0))

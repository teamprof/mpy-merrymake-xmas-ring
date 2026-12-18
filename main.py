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

###############################################################################
# mpremote mip install ./package.json
###############################################################################

import uasyncio as asyncio
import gc

from threads.app import App
from threads.net import Net
from threads.strip import Strip
from threads.task_profiler import TaskProfiler
import utils.chip_info as chip
from mpyprof.log import Debug
from app_context import AppContext


###############################################################################
PRINT_STATS_INTERVAL = 5    # number of seconds to print profiler statistic

###############################################################################
async def main():
    """ main entry point for the application """
    """ it creates the app context and starts the app and strip tasks """
    Debug.log(f'{__name__}: main() ...')
    chip.print_info()

    gc.collect()
    gc.threshold(32768)

    profiler = TaskProfiler(report_interval_ms=1000)
    profiler.start()

    app = App.get_instance()
    net = Net.get_instance()
    strip = Strip.get_instance()
    app_context = AppContext(app=app, net=net, strip=strip)

    asyncio.create_task(app.start(app_context, profiler=profiler))
    ## asyncio.create_task(net.start(app_context, profiler=profiler))
    asyncio.create_task(strip.start(app_context, profiler=profiler))

    while True:
        await asyncio.sleep(PRINT_STATS_INTERVAL)
        profiler.print_task_stats()

###############################################################################
try:
    asyncio.run(main())
except KeyboardInterrupt:
    Debug.log(f'{__name__}: main() exit')
    pass


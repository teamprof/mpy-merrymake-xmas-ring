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

#
# v0.1.0: first release
# 
MAJOR_VER = 0
MINOR_VER = 1
BUILD_VER = 0

class AppVersion:
    @staticmethod
    def get_firmware_version() -> int:
        return (MAJOR_VER << 24) | (MINOR_VER << 16) | BUILD_VER

    @staticmethod
    def get_firmware_version_string() -> str:
        return f"{MAJOR_VER}.{MINOR_VER}.{BUILD_VER}"

# Example usage:
# ver_int = AppVersion.get_firmware_version()        # Returns 65536 (0x00010000)
# ver_str = AppVersion.get_firmware_version_string() # Returns "0.1.0"

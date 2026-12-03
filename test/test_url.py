#! /usr/bin/env python
#
# This file is part of pySerial - Cross platform serial port support for Python
# (C) 2001-2015 Chris Liechti <cliechti@gmx.net>
#
# SPDX-License-Identifier:    BSD-3-Clause
"""\
Some tests for the serial module.
Part of pySerial (https://github.com/pyserial/pyserial)  (C)2001-2011 cliechti@gmx.net

Intended to be run on different platforms, to ensure portability of
the code.

Cover some of the aspects of serial_for_url and the extension mechanism.
"""

import unittest
import serial


class Test_URL(unittest.TestCase):
    """Test serial_for_url"""

    def test_loop(self):
        """loop interface"""
        serial.serial_for_url('loop://', do_not_open=True)

    def test_bad_url(self):
        """invalid protocol specified"""
        self.assertRaises(ValueError, serial.serial_for_url, "imnotknown://")

    def test_hwgrep_n_first(self):
        """Resolve the numbered matching port, without accessing real devices."""
        from serial.tools import list_ports
        from serial.tools.list_ports_common import ListPortInfo
        ports = [ListPortInfo('/dev/ttyUSB1'), ListPortInfo('/dev/ttyUSB0')]
        for port in ports:
            port.description = 'test adapter'
            port.hwid = 'USB VID:PID=1234:5678'
        original_comports = list_ports.comports
        list_ports.comports = lambda *args, **kwargs: ports
        try:
            for option, expected in (('', '/dev/ttyUSB0'), ('&n=1', '/dev/ttyUSB0'),
                                     ('&n=2', '/dev/ttyUSB1')):
                selected = serial.serial_for_url(
                    'hwgrep://1234:5678' + option, do_not_open=True)
                self.assertEqual(selected.port, expected)
            self.assertRaises(serial.SerialException, serial.serial_for_url,
                              'hwgrep://1234:5678&n=3', do_not_open=True)
            self.assertRaises(serial.SerialException, serial.serial_for_url,
                              'hwgrep://does-not-match&n=1', do_not_open=True)
            for invalid in ('0', '-1', 'not-a-number'):
                self.assertRaises(ValueError, serial.serial_for_url,
                                  'hwgrep://1234:5678&n=' + invalid, do_not_open=True)
        finally:
            list_ports.comports = original_comports

    def test_custom_url(self):
        """custom protocol handlers"""
        # it's unknown
        self.assertRaises(ValueError, serial.serial_for_url, "test://")
        # add search path
        serial.protocol_handler_packages.append('handlers')
        # now it should work
        serial.serial_for_url("test://")
        # remove our handler again
        serial.protocol_handler_packages.remove('handlers')
        # so it should not work anymore
        self.assertRaises(ValueError, serial.serial_for_url, "test://")


if __name__ == '__main__':
    import sys
    sys.stdout.write(__doc__)
    sys.argv[1:] = ['-v']
    # When this module is executed from the command-line, it runs all its tests
    unittest.main()

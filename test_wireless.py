#!/usr/bin/env python3
"""
Wireless ADB helpers, exercised against the real `adb` and `ip` binaries.

Run: python3 -m unittest test_wireless -v
"""

import shutil
import socket
import subprocess
import unittest

from windscribe_ip_changer import (
    WindscribeIPChanger,
    normalize_adb_address,
    parse_inet_address,
)


class NormalizeAdbAddressTest(unittest.TestCase):
    def test_adds_default_port(self):
        self.assertEqual(normalize_adb_address("192.168.1.42"), "192.168.1.42:5555")

    def test_keeps_explicit_port(self):
        self.assertEqual(normalize_adb_address(" 10.0.0.7:37099 "), "10.0.0.7:37099")


@unittest.skipUnless(shutil.which("ip"), "iproute2 `ip` not installed")
class ParseInetAddressTest(unittest.TestCase):
    def test_reads_loopback_from_host_ip_command(self):
        out = subprocess.run(
            ["ip", "-f", "inet", "addr", "show", "lo"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        self.assertEqual(parse_inet_address(out), "127.0.0.1")

    def test_no_inet_line(self):
        self.assertIsNone(parse_inet_address(""))


@unittest.skipUnless(shutil.which("adb"), "adb not installed")
class ConnectWirelessTest(unittest.TestCase):
    def test_refused_port_reports_failure(self):
        # Bind then release an ephemeral port so nothing is listening on it.
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]

        changer = WindscribeIPChanger(adb_path=shutil.which("adb"))
        serial, output = changer.connect_wireless(f"127.0.0.1:{port}")

        self.assertIsNone(serial)
        self.assertTrue(output)


if __name__ == "__main__":
    unittest.main(verbosity=2)

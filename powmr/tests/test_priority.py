"""Verify priority mappings without connecting to an inverter or broker."""

import sys
import types
import unittest

stub = types.ModuleType("app.mqtt_publish")
stub.MqttPublisher = object
sys.modules.setdefault("app.mqtt_publish", stub)

from app.inverter_client import InverterError
from app.main import map_command
from app.parser import parse_qpiri


class PriorityTests(unittest.TestCase):
    def test_12kp_readback_and_commands(self):
        values = "230.0 47.8 230.0 60.0 47.8 1000 1000 48.0 46.0 41.5 56.0 54.0 2 20 020 1 {code} 0 9 01 0 0 52.0 1 1"
        for code, priority, command in (
            (0, "solar_utility_battery", "POP00"),
            (1, "solar_battery_utility", "POP01"),
        ):
            self.assertEqual(parse_qpiri(values.format(code=code), "hvm12kp")["output_source_priority"], priority)
            self.assertEqual(map_command("output_source_priority", priority, "hvm12kp"), command)

    def test_reject_unsupported_12kp_priority(self):
        with self.assertRaises(InverterError):
            map_command("output_source_priority", "utility_solar_battery", "hvm12kp")

    def test_legacy_mapping_remains_available(self):
        self.assertEqual(map_command("output_source_priority", "solar_battery_utility"), "POP02")


if __name__ == "__main__":
    unittest.main()

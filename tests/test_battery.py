"""The battery of the N900 from the text of hal-device (made-up values that have the shape of the real ones): python3 -m unittest discover -s tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from gothi import sysinfo  # noqa: E402

HAL = """  battery.type = 'pda'  (string)
  battery.charge_level.design = 8  (0x8)  (int)
  battery.charge_level.current = 8  (0x8)  (int)
  battery.charge_level.percentage = {pct}  (0x59)  (int)
  battery.charge_level.last_full = 1  (0x1)  (int)
  battery.rechargeable.is_charging = {charging}  (bool)
  battery.reporting.unit = 'mAh'  (string)
  battery.reporting.design = 1284  (0x504)  (int)
  battery.reporting.last_full = {last_full}  (0x5)  (int)
  battery.reporting.current = {current}  (0x47c)  (int)
  battery.voltage.design = 4200  (0x1068)  (int)
  battery.voltage.current = 4028  (0xfbc)  (int)
"""


def hal(pct=89, charging="false", last_full=5, current=1148):
    return HAL.format(pct=pct, charging=charging, last_full=last_full, current=current)


class Battery(unittest.TestCase):
    def test_the_real_n900_report_gives_a_sane_capacity_and_the_system_percentage(self):
        b = sysinfo.parse_hal_battery(hal())
        self.assertEqual((b["percent"], b["mAh"], b["full_mAh"], b["mV"], b["charging"]), (89, 1148, 1284, 4028, False))

    def test_a_last_full_that_is_not_a_capacity_is_ignored(self):
        for lf in (0, 1, 5, 600):                     # below the charge or below half of the design capacity
            self.assertEqual(sysinfo.parse_hal_battery(hal(last_full=lf))["full_mAh"], 1284)

    def test_a_plausible_last_full_of_an_aged_battery_is_used(self):
        b = sysinfo.parse_hal_battery(hal(last_full=1100, current=1000))
        self.assertEqual(b["full_mAh"], 1100)

    def test_charging_and_the_percentage_never_pass_100(self):
        b = sysinfo.parse_hal_battery(hal(pct=130, charging="true"))
        self.assertEqual((b["percent"], b["charging"]), (100, True))

    def test_without_the_system_percentage_it_is_worked_out_from_the_charge(self):
        out = "\n".join(l for l in hal().splitlines() if "percentage" not in l)
        self.assertEqual(sysinfo.parse_hal_battery(out)["percent"], 100 * 1148 // 1284)

    def test_an_empty_report_is_all_none(self):
        b = sysinfo.parse_hal_battery("")
        self.assertEqual((b["percent"], b["mAh"], b["full_mAh"], b["mV"]), (None, None, None, None))


if __name__ == "__main__":
    unittest.main()

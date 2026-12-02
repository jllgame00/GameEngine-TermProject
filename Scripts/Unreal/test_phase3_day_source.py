import json
from pathlib import Path
import unittest


class DayPresentationContentTest(unittest.TestCase):
    def test_early_mid_late_reflections_fit_the_existing_card(self):
        path = Path(__file__).with_name("phase3_day_content.json")
        content = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        self.assertEqual(list(content.get("opening", {})), [str(day) for day in range(1, 8)])
        self.assertEqual(list(content.get("reflections", {})), ["1", "3", "6"])
        self.assertEqual(len(set(content["opening"].values())), 7)
        for line in content["reflections"].values():
            self.assertTrue(10 <= len(line) <= 35)
            self.assertNotIn("\n", line)


if __name__ == "__main__":
    unittest.main()

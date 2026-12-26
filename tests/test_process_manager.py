import unittest
from unittest.mock import patch

import process_manager


class ActiveProcessTests(unittest.TestCase):
    def test_reports_only_the_foreground_process(self):
        foreground = {
            "process_name": "browser.exe",
            "pid": 1234,
            "window_handle": 5678,
        }
        with patch(
            "process_manager._get_foreground_window_info",
            return_value=foreground,
        ):
            self.assertEqual(
                process_manager.get_active_process(),
                {
                    "process_name": "browser.exe",
                    "pid": 1234,
                },
            )

    def test_returns_no_process_when_no_window_is_focused(self):
        with patch(
            "process_manager._get_foreground_window_info",
            return_value=None,
        ):
            self.assertIsNone(process_manager.get_active_process())


if __name__ == "__main__":
    unittest.main()

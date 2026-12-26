import os
import unittest
from unittest.mock import patch

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt5.QtCore import Qt
from PyQt5.QtTest import QTest
from PyQt5.QtWidgets import QApplication

import fire_wall

with patch.object(fire_wall, "firewall"):
    import main


class LockScreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_lock_screen_is_fullscreen_and_exits_with_hotkey(self):
        lockscreen = main.LockScreen()
        try:
            self.app.processEvents()

            self.assertTrue(lockscreen.isVisible())
            self.assertTrue(lockscreen.isFullScreen())
            self.assertEqual(lockscreen.windowType(), Qt.Tool)

            lockscreen.close()
            self.app.processEvents()
            self.assertTrue(lockscreen.isVisible())

            QTest.keyPress(lockscreen, Qt.Key_G)
            QTest.keyPress(lockscreen, Qt.Key_Space)
            self.app.processEvents()
            self.assertFalse(lockscreen.isVisible())
        finally:
            lockscreen.allow_exit = True
            lockscreen.close()
            self.app.processEvents()

    def test_lock_screen_never_displays_the_image_url(self):
        image_url = "https://images.example.org/private.png"
        lockscreen = main.LockScreen("Свой смешной текст", image_url)
        try:
            self.assertEqual(
                lockscreen.message_label.text(),
                "Свой смешной текст",
            )
            self.assertNotIn(image_url, lockscreen.message_label.text())
            self.assertNotIn("G + Space", lockscreen.message_label.text())
            self.assertNotIn("Space + G", lockscreen.message_label.text())
            self.assertFalse(lockscreen.image_label.isVisible())
        finally:
            lockscreen.allow_exit = True
            lockscreen.close()
            self.app.processEvents()


if __name__ == "__main__":
    unittest.main()

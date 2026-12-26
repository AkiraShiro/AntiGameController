import os
import ssl
import tempfile
import unittest
from io import BytesIO
from unittest.mock import patch

from auto_updater import AutoUpdater


class AutoUpdaterTests(unittest.TestCase):
    def setUp(self):
        self.updater = AutoUpdater({"auto_update": True})

    def test_versions_are_compared_as_numeric_components(self):
        self.assertGreater(
            self.updater._parse_version("v0.20"),
            self.updater._parse_version("0.9"),
        )
        self.assertEqual(
            self.updater._parse_version("0.20"),
            self.updater._parse_version("0.20.0"),
        )
        self.assertIsNone(self.updater._parse_version("release-0.21"))

    def test_ssl_context_keeps_certificate_verification_enabled(self):
        context = self.updater._get_ssl_context()

        self.assertIsInstance(context, ssl.SSLContext)
        self.assertTrue(context.check_hostname)
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)

    def test_asset_picker_rejects_non_github_download_urls(self):
        release = {
            "assets": [
                {
                    "name": "AntiGameController.exe",
                    "browser_download_url": "http://github.com/user/repo/update.exe",
                },
                {
                    "name": "other.exe",
                    "browser_download_url": "https://example.com/update.exe",
                },
            ]
        }

        self.assertIsNone(self.updater._pick_asset(release))

    def test_source_run_does_not_replace_python_script(self):
        release = {
            "tag_name": "v99.0",
            "html_url": "https://github.com/AkiraShiro/AntiGameController/releases",
            "assets": [{
                "name": "AntiGameController.exe",
                "browser_download_url": "https://github.com/AkiraShiro/AntiGameController/releases/download/v99.0/AntiGameController.exe",
            }],
        }
        with patch("auto_updater.sys.frozen", False, create=True), patch.object(
            self.updater, "_download_and_replace"
        ) as download:
            self.updater._maybe_apply(release)

        download.assert_not_called()

    def test_invalid_download_is_not_passed_to_replacement(self):
        class Response:
            headers = {"Content-Length": "128"}

            def __init__(self):
                self.body = BytesIO(b"<html>" + b"x" * 122)

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def read(self, _size):
                return self.body.read(_size)

        with tempfile.TemporaryDirectory() as tmp, patch(
            "auto_updater.tempfile.gettempdir", return_value=tmp
        ), patch("auto_updater.urllib.request.urlopen", return_value=Response()), patch.object(
            self.updater, "_run_updater_bat"
        ) as replace:
            with self.assertRaisesRegex(ValueError, "не является EXE"):
                self.updater._download_and_replace(
                    "https://github.com/AkiraShiro/AntiGameController/releases/download/v1.0/update.exe",
                    "1.0",
                )

            replace.assert_not_called()
            self.assertEqual(os.listdir(os.path.join(tmp, "antigame_updates")), [])

    def test_windows_replacement_script_has_bounded_wait_and_staged_copy(self):
        with tempfile.TemporaryDirectory() as tmp, patch(
            "auto_updater.tempfile.gettempdir", return_value=tmp
        ), patch("auto_updater.os.name", "nt"), patch(
            "auto_updater.sys.frozen", True, create=True
        ), patch("auto_updater.subprocess.Popen") as popen, patch(
            "auto_updater.os._exit"
        ), patch("watchdog.mark_main_shutting_down"):
            self.updater._run_updater_bat(os.path.join(tmp, "download.exe"), "1.0")

            with open(
                os.path.join(tmp, "antigame_updater.bat"), encoding="utf-8"
            ) as script_file:
                script = script_file.read()
            self.assertIn("if !waits! GEQ 60 goto failed", script)
            self.assertIn(".update", script)
            self.assertIn(".previous", script)
            self.assertIn("fc /b", script)
            self.assertIn("timeout /t 30", script)
            self.assertIn(":rollback", script)
            popen.assert_called_once()
        self.assertNotIn("installed_version", self.updater.config)


if __name__ == "__main__":
    unittest.main()

import os
import threading
import time
import unittest
from contextlib import ExitStack
from types import SimpleNamespace
from unittest.mock import Mock, call, patch

os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PyQt5.QtWidgets import QApplication

import fire_wall

with patch.object(fire_wall, "firewall"):
    import main


class ServerCommandDispatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_command_from_worker_executes_and_reports_in_gui_thread(self):
        config_manager = Mock()
        config_manager.load.return_value = {
            "auto_start": False,
            "enable_autostart": False,
        }
        config_manager.config_dir = os.path.abspath("test-lockscreen-cache")
        config_manager.save.return_value = True
        patches = (
            patch("main.ConfigManager", return_value=config_manager),
            patch("main.TaskSchedulerManager"),
            patch("main.AutostartManager"),
            patch("main.AutoUpdater"),
            patch.object(main.MainWindow, "init_ui"),
            patch.object(main.MainWindow, "apply_theme"),
            patch.object(main.MainWindow, "init_tray"),
            patch.object(main.MainWindow, "load_lists_to_ui"),
            patch.object(main.MainWindow, "refresh_profiles_list"),
            patch.object(main.MainWindow, "update_status"),
            patch.object(main.MainWindow, "_integrity_guard_loop", lambda _self: None),
            patch.object(main.MainWindow, "_start_network_agent"),
            patch.object(main.MainWindow, "_refresh_admin_qr"),
        )
        with ExitStack() as stack:
            for patcher in patches:
                stack.enter_context(patcher)
            window = main.MainWindow()

        reported_threads = []
        report_result = Mock(
            side_effect=lambda *_args: reported_threads.append(threading.get_ident())
        )
        window.network_agent = SimpleNamespace(report_command_result=report_result)
        window._safe_start_protection = Mock(return_value=True)
        window._safe_stop_protection = Mock(return_value=True)
        window.lockscreen_on = Mock(return_value=True)
        window.lockscreen_off = Mock(return_value=True)
        window._block_process_from_server = Mock(return_value=True)
        window._close_browser_tab_from_server = Mock(return_value=True)
        commands = [
            {"command": "start_protection", "command_id": 1, "payload": {}},
            {"command": "stop_protection", "command_id": 2, "payload": {}},
            {"command": "lockscreen_on", "command_id": 3, "payload": {}},
            {"command": "lockscreen_off", "command_id": 4, "payload": {}},
            {
                "command": "block_process",
                "command_id": 5,
                "payload": {"process_name": "game.exe"},
            },
            {
                "command": "close_browser_tab",
                "command_id": 6,
                "payload": {
                    "title": "Blocked page",
                    "process_name": "browser.exe",
                    "pid": 4321,
                    "window_handle": 8765,
                },
            },
            {
                "command": "set_lockscreen_content",
                "command_id": 7,
                "payload": {
                    "text": "Фокус-покус, работаем!",
                    "image_url": "https://images.example.org/meme.png",
                },
            },
        ]

        def dispatch_commands():
            for command in commands:
                window.on_server_command(command)

        worker = threading.Thread(target=dispatch_commands)
        with patch(
            "main.download_lockscreen_image",
            side_effect=ValueError("unsupported image"),
        ):
            worker.start()
            worker.join()
            deadline = time.monotonic() + 2
            while report_result.call_count < len(commands) and time.monotonic() < deadline:
                self.app.processEvents()
                time.sleep(0.01)

        window._safe_start_protection.assert_called_once_with()
        window._safe_stop_protection.assert_called_once_with(from_remote=True)
        window.lockscreen_on.assert_called_once_with()
        window.lockscreen_off.assert_called_once_with()
        window._block_process_from_server.assert_called_once_with("game.exe")
        window._close_browser_tab_from_server.assert_called_once_with(
            "Blocked page", "browser.exe", 4321, 8765
        )
        self.assertEqual(
            window.config["lockscreen_text"], "Фокус-покус, работаем!"
        )
        self.assertEqual(window.config["lockscreen_image_path"], "")
        self.assertEqual(
            window.config["lockscreen_image_url"],
            "https://images.example.org/meme.png",
        )
        report_result.assert_has_calls([
            call(command_id, "completed", "")
            for command_id in range(1, len(commands))
        ] + [
            call(
                len(commands),
                "completed",
                "Картинка не загрузилась; отображается только текст.",
            )
        ])
        self.assertEqual(report_result.call_count, len(commands))
        self.assertEqual(reported_threads, [threading.get_ident()] * len(commands))
        window.deleteLater()
        self.app.processEvents()


if __name__ == "__main__":
    unittest.main()

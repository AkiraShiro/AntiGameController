import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

from lockscreen_content import DEFAULT_LOCKSCREEN_TEXT
from network_server import Store, _Handler, _ThreadedServer


class LockscreenApiTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.store = Store(os.path.join(self.temp_dir.name, "network.sqlite3"))
        self.store.upsert_agent({
            "agent_id": "agent-1",
            "agent_name": "Classroom PC",
            "hostname": "PC-1",
            "ip": "192.168.1.10",
        })
        _Handler.store = self.store
        _Handler.admin_password_hash = None
        self.server = _ThreadedServer(("127.0.0.1", 0), _Handler)
        self.server_thread = threading.Thread(
            target=self.server.serve_forever,
            daemon=True,
        )
        self.server_thread.start()
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.server_thread.join(timeout=2)
        self.temp_dir.cleanup()

    def request_json(self, method, path, body=None):
        data = json.dumps(body).encode("utf-8") if body is not None else None
        request = urllib.request.Request(
            self.base_url + path,
            data=data,
            headers={"Content-Type": "application/json"},
            method=method,
        )
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, json.loads(response.read().decode("utf-8"))

    def test_settings_are_saved_and_queued_for_the_selected_agent(self):
        _, defaults = self.request_json("GET", "/api/agents/agent-1/lockscreen")
        self.assertEqual(defaults, {"text": DEFAULT_LOCKSCREEN_TEXT, "image_url": ""})

        status, saved = self.request_json(
            "POST",
            "/api/agents/agent-1/lockscreen",
            {
                "text": "Фокус-покус!",
                "image_url": "https://images.example.org/meme.png",
            },
        )
        self.assertEqual(status, 200)
        self.assertGreater(saved["command_id"], 0)

        _, settings = self.request_json("GET", "/api/agents/agent-1/lockscreen")
        _, response = self.request_json(
            "GET", "/api/agents/agent-1/commands?since=0"
        )
        self.assertEqual(
            settings,
            {
                "text": "Фокус-покус!",
                "image_url": "https://images.example.org/meme.png",
            },
        )
        self.assertEqual(response["commands"][0]["command"], "set_lockscreen_content")
        self.assertEqual(response["commands"][0]["text"], "Фокус-покус!")
        self.assertEqual(
            response["commands"][0]["image_url"],
            "https://images.example.org/meme.png",
        )

    def test_http_image_url_is_rejected_without_changing_settings(self):
        with self.assertRaises(urllib.error.HTTPError) as error:
            self.request_json(
                "POST",
                "/api/agents/agent-1/lockscreen",
                {"text": "Остался текст", "image_url": "http://example.org/a.png"},
            )

        self.assertEqual(error.exception.code, 400)
        _, settings = self.request_json("GET", "/api/agents/agent-1/lockscreen")
        self.assertEqual(settings["text"], DEFAULT_LOCKSCREEN_TEXT)
        self.assertEqual(settings["image_url"], "")


if __name__ == "__main__":
    unittest.main()

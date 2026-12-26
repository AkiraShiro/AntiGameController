import os
import sqlite3
import tempfile
import unittest

from network_server import Store


class ActiveProcessStoreTests(unittest.TestCase):
    def test_migrates_existing_database_and_stores_focused_process(self):
        with tempfile.TemporaryDirectory() as tmp:
            db_path = os.path.join(tmp, "network.sqlite3")
            conn = sqlite3.connect(db_path)
            conn.execute(
                """CREATE TABLE agents (
                    agent_id TEXT PRIMARY KEY,
                    agent_name TEXT,
                    hostname TEXT,
                    ip TEXT,
                    is_monitoring INTEGER,
                    auto_start INTEGER,
                    config_id TEXT,
                    client_version TEXT,
                    last_seen REAL,
                    processes TEXT,
                    active_browser_tab TEXT
                )"""
            )
            conn.commit()
            conn.close()

            store = Store(db_path)
            store.upsert_agent({
                "agent_id": "agent-1",
                "agent_name": "Classroom PC",
                "hostname": "PC-1",
                "ip": "192.168.1.10",
                "active_process": {
                    "process_name": "browser.exe",
                    "title": "Focused tab",
                    "pid": 4321,
                },
            })

            agent = store.list_agents()[0]
            self.assertEqual(
                agent["active_process"],
                {
                    "process_name": "browser.exe",
                    "title": "Focused tab",
                    "pid": 4321,
                },
            )
            self.assertNotIn("processes", agent)


if __name__ == "__main__":
    unittest.main()

import os
import sqlite3
import tempfile
import time
import unittest

from network_server import Store
from lockscreen_content import DEFAULT_LOCKSCREEN_TEXT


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
            self.assertEqual(
                store.get_agent_lockscreen_config("agent-1"),
                {"text": DEFAULT_LOCKSCREEN_TEXT, "image_url": ""},
            )


class AdminFeatureStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Store(os.path.join(self.tmp.name, "network.sqlite3"))
        self.store.upsert_agent({
            "agent_id": "agent-1",
            "agent_name": "Classroom PC",
            "hostname": "PC-1",
            "ip": "192.168.1.10",
        })

    def tearDown(self):
        self.tmp.cleanup()

    def test_group_membership_and_deletion(self):
        group_id = self.store.upsert_group("Class 5A")
        self.assertTrue(self.store.set_agent_group("agent-1", group_id))
        self.assertEqual(self.store.list_agents()[0]["group_id"], group_id)
        self.assertEqual(self.store.list_groups(), [{"id": group_id, "name": "Class 5A"}])

        self.store.delete_group(group_id)

        self.assertIsNone(self.store.list_agents()[0]["group_id"])
        self.assertEqual(self.store.list_groups(), [])

    def test_command_status_tracks_delivery_and_result(self):
        command_id = self.store.enqueue_command("agent-1", "start_protection")

        commands, cursor = self.store.fetch_commands("agent-1", 0)

        self.assertEqual(cursor, command_id)
        self.assertEqual(commands[0]["command_id"], command_id)
        self.assertEqual(
            self.store.get_command_status("agent-1", command_id)["status"],
            "received",
        )
        self.assertTrue(self.store.set_command_status(
            "agent-1", command_id, "failed", "Не удалось запустить"
        ))
        status = self.store.recent_command_statuses()[0]
        self.assertEqual(status["status"], "failed")
        self.assertEqual(status["result"], "Не удалось запустить")

    def test_fetching_commands_does_not_consume_another_agents_queue(self):
        self.store.upsert_agent({
            "agent_id": "agent-2",
            "agent_name": "Classroom PC 2",
            "hostname": "PC-2",
            "ip": "192.168.1.11",
        })
        second_agent_command = self.store.enqueue_command(
            "agent-2", "start_protection"
        )
        first_agent_command = self.store.enqueue_command(
            "agent-1", "stop_protection"
        )

        commands, cursor = self.store.fetch_commands("agent-1", 0)
        other_commands, other_cursor = self.store.fetch_commands("agent-2", 0)

        self.assertEqual([c["command_id"] for c in commands], [first_agent_command])
        self.assertEqual(cursor, first_agent_command)
        self.assertEqual(
            [c["command_id"] for c in other_commands], [second_agent_command]
        )
        self.assertEqual(other_cursor, second_agent_command)

    def test_lockscreen_settings_are_persisted_per_agent(self):
        self.store.upsert_agent({
            "agent_id": "agent-2",
            "agent_name": "Classroom PC 2",
            "hostname": "PC-2",
            "ip": "192.168.1.11",
        })
        self.store.set_agent_lockscreen_config(
            "agent-1", "Фокус-покус!", "https://images.example.org/a.png"
        )
        self.store.set_agent_lockscreen_config(
            "agent-2", "Космопатруль!", ""
        )
        self.store.upsert_agent({
            "agent_id": "agent-1",
            "agent_name": "Classroom PC",
            "hostname": "PC-1",
            "ip": "192.168.1.10",
        })

        reloaded_store = Store(self.store.path)

        self.assertEqual(
            reloaded_store.get_agent_lockscreen_config("agent-1"),
            {
                "text": "Фокус-покус!",
                "image_url": "https://images.example.org/a.png",
            },
        )
        self.assertEqual(
            reloaded_store.get_agent_lockscreen_config("agent-2"),
            {"text": "Космопатруль!", "image_url": ""},
        )
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            reloaded_store.set_agent_lockscreen_config(
                "agent-1", "Не безопасно", "http://images.example.org/a.png"
            )

    def test_event_summary_counts_legacy_events_and_enforces_retention(self):
        self.store.set_event_retention_days(7)
        self.store.add_log("agent-1", "Событие")
        self.store.add_log("agent-1", "Предупреждение", severity="warning")
        conn = sqlite3.connect(self.store.path)
        try:
            conn.execute(
                "INSERT INTO logs (agent_id, message, created_at) VALUES (?, ?, ?)",
                ("agent-1", "Старое событие", time.time() - 10 * 86400),
            )
            conn.commit()
        finally:
            conn.close()

        summary = self.store.event_summary(hours=720)

        self.assertEqual(summary["counts"]["info"], 1)
        self.assertEqual(summary["counts"]["warning"], 1)
        self.assertEqual(summary["total"], 2)
        self.assertNotIn("Старое событие", [event["message"] for event in summary["events"]])
        self.assertEqual(
            {event["message"]: event["severity"] for event in summary["events"]},
            {"Событие": "info", "Предупреждение": "warning"},
        )


if __name__ == "__main__":
    unittest.main()

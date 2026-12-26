import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

from network_agent import NetworkAgent


def make_agent(role):
    agent = NetworkAgent.__new__(NetworkAgent)
    agent._election_lock = threading.Lock()
    agent.config = {"host_mode": False}
    agent.agent_id = "local-agent"
    agent.agent_name = "local"
    agent.started_at = 1.0
    agent.local_ip = "192.168.1.10"
    agent.local_port = 8765
    agent.role = role
    agent.host_url = "http://192.168.1.10:8765/" if role == "host" else None
    agent._first_seen_others_ts = 0.0
    agent._last_host_seen = 0.0
    agent._start_local_server = Mock()
    agent._stop_local_server = Mock()
    return agent


class AgentElectionTests(unittest.TestCase):
    def test_auto_elected_host_is_not_restarted_each_cycle(self):
        agent = make_agent("idle")

        agent._decide_role([], 10.0)
        agent._decide_role([], 15.0)

        self.assertEqual(agent.role, "host")
        self.assertEqual(agent.host_url, "http://192.168.1.10:8765/")
        agent._start_local_server.assert_called_once_with()
        agent._stop_local_server.assert_not_called()

    def test_host_without_priority_remains_host_when_alone(self):
        agent = make_agent("host")

        agent._decide_role([], 10.0)

        self.assertEqual(agent.role, "host")
        agent._start_local_server.assert_not_called()
        agent._stop_local_server.assert_not_called()

    def test_heartbeat_reports_one_focused_process_not_a_process_list(self):
        agent = NetworkAgent.__new__(NetworkAgent)
        agent.host_url = "http://host:8765/"
        agent.agent_id = "local-agent"
        agent.local_ip = "192.168.1.10"
        agent.config = {"auto_start": True}
        agent.main = SimpleNamespace(is_monitoring=False)
        agent._sync_agent_name = Mock(return_value="local")
        agent._http_json = Mock(return_value={"ok": True})
        focused_process = {
            "process_name": "browser.exe",
            "pid": 4321,
        }

        with patch(
            "network_agent.get_active_process",
            return_value=focused_process,
        ), patch("network_agent.get_active_browser_tab", return_value=None):
            agent._heartbeat()

        payload = agent._http_json.call_args.args[2]
        self.assertEqual(payload["active_process"], focused_process)
        self.assertNotIn("processes", payload)


if __name__ == "__main__":
    unittest.main()

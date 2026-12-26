"""
Встроенный сервер + веб-админка для Anti-Game Controller.
Используется, когда нет внешнего сервера: этот ПК становится
главным и предоставляет админку остальным ноутбукам в локальной сети.
"""

import os
import json
import time
import base64
import hashlib
import uuid
import threading
import sqlite3
import socket
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

from logger import get_logger
from lockscreen_content import (
    DEFAULT_LOCKSCREEN_TEXT,
    validate_image_url,
    validate_lockscreen_text,
)

logger = get_logger("NetServer")
ONLINE_TIMEOUT_SECONDS = 90

# HTML-админка
from web import html as ADMIN_HTML


class Store:
    """SQLite-backed хранилище агентов, команд и конфигов с автозакрытием соединений."""

    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.lock = threading.Lock()
        self._init_db()

    def _get_conn(self):
        conn = sqlite3.connect(self.path, timeout=10.0, check_same_thread=False)
        conn.execute("PRAGMA journal_mode=DELETE;")
        conn.execute("PRAGMA busy_timeout=10000;")
        return conn

    def _init_db(self):
        with self.lock:
            conn = self._get_conn()
            try:
                conn.executescript("""
                    CREATE TABLE IF NOT EXISTS agents (
                        agent_id TEXT PRIMARY KEY,
                        agent_name TEXT,
                        hostname TEXT,
                        ip TEXT,
                        is_monitoring INTEGER,
                        auto_start INTEGER,
                        config_id TEXT,
                        client_version TEXT,
                        last_seen REAL,
                        active_browser_tab TEXT,
                        active_process TEXT,
                        group_id TEXT,
                        lockscreen_text TEXT,
                        lockscreen_image_url TEXT
                    );
                    CREATE TABLE IF NOT EXISTS commands (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        agent_id TEXT,
                        command TEXT,
                        payload TEXT,
                        created_at REAL,
                        delivered_at REAL
                    );
                    CREATE TABLE IF NOT EXISTS configs (
                        id TEXT PRIMARY KEY,
                        name TEXT,
                        body TEXT,
                        created_at REAL
                    );
                    CREATE TABLE IF NOT EXISTS logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        agent_id TEXT,
                        message TEXT,
                        created_at REAL,
                        event_type TEXT,
                        severity TEXT
                    );
                    CREATE TABLE IF NOT EXISTS agent_groups (
                        id TEXT PRIMARY KEY,
                        name TEXT UNIQUE COLLATE NOCASE
                    );
                    CREATE TABLE IF NOT EXISTS command_status (
                        command_id INTEGER PRIMARY KEY,
                        agent_id TEXT NOT NULL,
                        command TEXT NOT NULL,
                        status TEXT NOT NULL,
                        result TEXT,
                        updated_at REAL NOT NULL
                    );
                    CREATE TABLE IF NOT EXISTS event_settings (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL
                    );
                """)
                agent_columns = {
                    row[1] for row in conn.execute("PRAGMA table_info(agents)")
                }
                if "active_browser_tab" not in agent_columns:
                    conn.execute(
                        "ALTER TABLE agents ADD COLUMN active_browser_tab TEXT"
                    )
                if "active_process" not in agent_columns:
                    conn.execute("ALTER TABLE agents ADD COLUMN active_process TEXT")
                if "group_id" not in agent_columns:
                    conn.execute("ALTER TABLE agents ADD COLUMN group_id TEXT")
                if "lockscreen_text" not in agent_columns:
                    conn.execute("ALTER TABLE agents ADD COLUMN lockscreen_text TEXT")
                if "lockscreen_image_url" not in agent_columns:
                    conn.execute(
                        "ALTER TABLE agents ADD COLUMN lockscreen_image_url TEXT"
                    )
                log_columns = {
                    row[1] for row in conn.execute("PRAGMA table_info(logs)")
                }
                if "event_type" not in log_columns:
                    conn.execute("ALTER TABLE logs ADD COLUMN event_type TEXT")
                if "severity" not in log_columns:
                    conn.execute("ALTER TABLE logs ADD COLUMN severity TEXT")
                conn.execute(
                    "INSERT OR IGNORE INTO event_settings (key, value) VALUES ('retention_days', '30')"
                )
                conn.commit()
            finally:
                conn.close()

    def get_command_status(self, agent_id: str, command_id: int):
        with self.lock:
            conn = self._get_conn()
            try:
                row = conn.execute(
                    """SELECT command_id, status, result, updated_at
                       FROM command_status
                       WHERE agent_id=? AND command_id=?""",
                    (agent_id, command_id),
                ).fetchone()
                if row is None:
                    return None
                return {
                    "command_id": row[0],
                    "status": row[1],
                    "result": row[2] or "",
                    "updated_at": row[3],
                }
            finally:
                conn.close()

    # --- агенты ---

    def upsert_agent(self, a: dict):
        with self.lock:
            conn = self._get_conn()
            try:
                agent_id = str(a["agent_id"])
                hostname = str(a.get("hostname") or "").strip()
                ip = str(a.get("ip") or "").strip()
                merge_config_id = None
                merge_group_id = None

                if hostname and ip:
                    duplicate_ids = [
                        row[0]
                        for row in conn.execute(
                            """SELECT agent_id FROM agents
                               WHERE agent_id != ? AND hostname = ? AND ip = ?""",
                            (agent_id, hostname, ip),
                        )
                    ]
                    for duplicate_id in duplicate_ids:
                        row = conn.execute(
                            "SELECT config_id, group_id FROM agents WHERE agent_id=?",
                            (duplicate_id,),
                        ).fetchone()
                        if row and row[0]:
                            merge_config_id = str(row[0])
                        if row and row[1]:
                            merge_group_id = str(row[1])
                        conn.execute(
                            "UPDATE commands SET agent_id=? WHERE agent_id=?",
                            (agent_id, duplicate_id),
                        )
                        conn.execute(
                            "UPDATE command_status SET agent_id=? WHERE agent_id=?",
                            (agent_id, duplicate_id),
                        )
                        conn.execute(
                            "UPDATE logs SET agent_id=? WHERE agent_id=?",
                            (agent_id, duplicate_id),
                        )
                        conn.execute(
                            "DELETE FROM agents WHERE agent_id=?",
                            (duplicate_id,),
                        )

                conn.execute(
                    """INSERT INTO agents
                       (agent_id, agent_name, hostname, ip, is_monitoring,
                        auto_start, client_version, last_seen, active_browser_tab,
                        active_process)
                       VALUES (?,?,?,?,?,?,?,?,?,?)
                       ON CONFLICT(agent_id) DO UPDATE SET
                         agent_name=excluded.agent_name,
                         hostname=excluded.hostname,
                         ip=excluded.ip,
                         is_monitoring=excluded.is_monitoring,
                         auto_start=excluded.auto_start,
                         client_version=excluded.client_version,
                         last_seen=excluded.last_seen,
                         active_browser_tab=excluded.active_browser_tab,
                         active_process=excluded.active_process
                    """,
                    (
                        a["agent_id"], a.get("agent_name", ""),
                        a.get("hostname", ""), a.get("ip", ""),
                        int(bool(a.get("is_monitoring"))),
                        int(bool(a.get("auto_start"))),
                        a.get("client_version", ""),
                        time.time(),
                        json.dumps(a.get("active_browser_tab"), ensure_ascii=False)
                        if isinstance(a.get("active_browser_tab"), dict)
                        else None,
                        json.dumps(a.get("active_process"), ensure_ascii=False)
                        if isinstance(a.get("active_process"), dict)
                        else None,
                    ),
                )
                if merge_config_id:
                    conn.execute(
                        "UPDATE agents SET config_id=COALESCE(config_id, ?) WHERE agent_id=?",
                        (merge_config_id, agent_id),
                    )
                if merge_group_id:
                    conn.execute(
                        "UPDATE agents SET group_id=COALESCE(group_id, ?) WHERE agent_id=?",
                        (merge_group_id, agent_id),
                    )
                conn.commit()
            finally:
                conn.close()

    def list_agents(self):
        with self.lock:
            conn = self._get_conn()
            try:
                cur = conn.execute(
                    """SELECT agent_id, agent_name, hostname, ip,
                              is_monitoring, auto_start, config_id,
                              client_version, last_seen, active_browser_tab,
                              active_process, group_id
                       FROM agents
                       ORDER BY
                         CASE WHEN agent_name IS NULL OR agent_name=''
                              THEN 1 ELSE 0 END,
                         LOWER(agent_name) ASC,
                         agent_id ASC"""
                )
                cols = [d[0] for d in cur.description]
                agents = [dict(zip(cols, r)) for r in cur.fetchall()]
                for agent in agents:
                    try:
                        active_tab = json.loads(
                            agent.pop("active_browser_tab") or "null"
                        )
                        agent["active_browser_tab"] = (
                            active_tab if isinstance(active_tab, dict) else None
                        )
                    except (TypeError, ValueError):
                        logger.warning(
                            "Некорректные данные вкладки агента %s",
                            agent["agent_id"],
                        )
                        agent["active_browser_tab"] = None
                    try:
                        active_process = json.loads(
                            agent.pop("active_process") or "null"
                        )
                        agent["active_process"] = (
                            active_process
                            if isinstance(active_process, dict)
                            else None
                        )
                    except (TypeError, ValueError):
                        logger.warning(
                            "Некорректные данные активного процесса агента %s",
                            agent["agent_id"],
                        )
                        agent["active_process"] = None
                return agents
            finally:
                conn.close()

    def list_groups(self):
        with self.lock:
            conn = self._get_conn()
            try:
                return [
                    {"id": row[0], "name": row[1]}
                    for row in conn.execute(
                        "SELECT id, name FROM agent_groups ORDER BY name COLLATE NOCASE"
                    )
                ]
            finally:
                conn.close()

    def upsert_group(self, name: str, group_id: str | None = None):
        name = (name or "").strip()
        if not name or len(name) > 80:
            raise ValueError("Имя группы должно содержать от 1 до 80 символов")
        group_id = group_id or uuid.uuid4().hex
        with self.lock:
            conn = self._get_conn()
            try:
                conn.execute(
                    """INSERT INTO agent_groups (id, name) VALUES (?, ?)
                       ON CONFLICT(id) DO UPDATE SET name=excluded.name""",
                    (group_id, name),
                )
                conn.commit()
            except sqlite3.IntegrityError as exc:
                raise ValueError("Группа с таким именем уже существует") from exc
            finally:
                conn.close()
        return group_id

    def delete_group(self, group_id: str):
        with self.lock:
            conn = self._get_conn()
            try:
                conn.execute("UPDATE agents SET group_id=NULL WHERE group_id=?", (group_id,))
                conn.execute("DELETE FROM agent_groups WHERE id=?", (group_id,))
                conn.commit()
            finally:
                conn.close()

    def set_agent_group(self, agent_id: str, group_id: str | None):
        with self.lock:
            conn = self._get_conn()
            try:
                if group_id and not conn.execute(
                    "SELECT 1 FROM agent_groups WHERE id=?", (group_id,)
                ).fetchone():
                    return False
                cur = conn.execute(
                    "UPDATE agents SET group_id=? WHERE agent_id=?",
                    (group_id or None, agent_id),
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    def list_online_agents(self):
        now = time.time()
        return [
            a for a in self.list_agents()
            if now - float(a.get("last_seen") or 0) <= ONLINE_TIMEOUT_SECONDS
        ]

    def delete_offline_agents(self, timeout_seconds: int = ONLINE_TIMEOUT_SECONDS) -> int:
        cutoff = time.time() - timeout_seconds
        with self.lock:
            conn = self._get_conn()
            try:
                cur = conn.execute(
                    "SELECT agent_id FROM agents WHERE last_seen < ? OR last_seen IS NULL",
                    (cutoff,),
                )
                agent_ids = [row[0] for row in cur.fetchall()]
                if agent_ids:
                    placeholders = ",".join("?" for _ in agent_ids)
                    conn.execute(
                        f"DELETE FROM commands WHERE agent_id IN ({placeholders})",
                        agent_ids,
                    )
                    conn.execute(
                        f"DELETE FROM logs WHERE agent_id IN ({placeholders})",
                        agent_ids,
                    )
                    conn.execute(
                        f"DELETE FROM agents WHERE agent_id IN ({placeholders})",
                        agent_ids,
                    )
                    conn.commit()
                return len(agent_ids)
            finally:
                conn.close()

    def set_agent_config(self, agent_id: str, config_id: str):
        with self.lock:
            conn = self._get_conn()
            try:
                conn.execute(
                    "UPDATE agents SET config_id=? WHERE agent_id=?",
                    (config_id or None, agent_id),
                )
                conn.commit()
            finally:
                conn.close()

    def set_agent_name(self, agent_id: str, agent_name: str):
        with self.lock:
            conn = self._get_conn()
            try:
                conn.execute(
                    "UPDATE agents SET agent_name=? WHERE agent_id=?",
                    ((agent_name or "").strip(), agent_id),
                )
                conn.commit()
            finally:
                conn.close()

    def get_agent_lockscreen_config(self, agent_id: str):
        with self.lock:
            conn = self._get_conn()
            try:
                row = conn.execute(
                    """SELECT lockscreen_text, lockscreen_image_url
                       FROM agents WHERE agent_id=?""",
                    (agent_id,),
                ).fetchone()
                if row is None:
                    return None
                return {
                    "text": row[0] or DEFAULT_LOCKSCREEN_TEXT,
                    "image_url": row[1] or "",
                }
            finally:
                conn.close()

    def set_agent_lockscreen_config(
        self, agent_id: str, text: str, image_url: str
    ) -> bool:
        text = validate_lockscreen_text(text)
        image_url = validate_image_url(image_url)
        with self.lock:
            conn = self._get_conn()
            try:
                cur = conn.execute(
                    """UPDATE agents
                       SET lockscreen_text=?, lockscreen_image_url=?
                       WHERE agent_id=?""",
                    (text, image_url, agent_id),
                )
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    # --- команды ---

    def enqueue_command(self, agent_id: str, command: str,
                        payload: dict | None = None):
        created_at = time.time()
        with self.lock:
            conn = self._get_conn()
            try:
                cur = conn.execute(
                    """INSERT INTO commands
                       (agent_id, command, payload, created_at)
                       VALUES (?,?,?,?)""",
                    (agent_id, command,
                     json.dumps(payload or {}),
                     created_at),
                )
                command_id = cur.lastrowid
                conn.execute(
                    """INSERT INTO command_status
                       (command_id, agent_id, command, status, result, updated_at)
                       VALUES (?, ?, ?, 'queued', '', ?)""",
                    (command_id, agent_id, command, created_at),
                )
                conn.execute(
                    """INSERT INTO logs
                       (agent_id, message, created_at, event_type, severity)
                       VALUES (?, ?, ?, 'command_queued', 'info')""",
                    (agent_id, f"Команда поставлена в очередь: {command}", created_at),
                )
                conn.commit()
                return command_id
            finally:
                conn.close()

    def fetch_commands(self, agent_id: str, since: float):
        with self.lock:
            conn = self._get_conn()
            try:
                cur = conn.execute(
                    """SELECT id, command, payload, created_at
                       FROM commands
                       WHERE agent_id=? AND id > ? AND delivered_at IS NULL
                       ORDER BY id""",
                    (agent_id, since),
                )
                rows = cur.fetchall()
                if not rows:
                    return [], 0.0
                last_id = rows[-1][0]
                conn.execute(
                    """UPDATE commands
                       SET delivered_at=?
                       WHERE agent_id=? AND id <= ? AND delivered_at IS NULL""",
                    (time.time(), agent_id, last_id),
                )
                updated_at = time.time()
                for row in rows:
                    conn.execute(
                        """UPDATE command_status
                           SET status='received', result='', updated_at=?
                           WHERE command_id=? AND status='queued'""",
                        (updated_at, row[0]),
                    )
                    if conn.execute("SELECT changes()").fetchone()[0]:
                        conn.execute(
                            """INSERT INTO logs
                               (agent_id, message, created_at, event_type, severity)
                               VALUES (?, ?, ?, 'command_received', 'info')""",
                            (
                                agent_id,
                                f"Команда получена агентом: {row[1]}",
                                updated_at,
                            ),
                        )
                conn.commit()
                return (
                    [{"id": r[0], "command_id": r[0], "command": r[1],
                      "payload": json.loads(r[2] or "{}"),
                      "created_at": r[3]} for r in rows],
                    last_id,
                )
            finally:
                conn.close()

    def set_command_status(
        self, agent_id: str, command_id: int, status: str, result: str = ""
    ):
        if status not in {"received", "completed", "failed"}:
            raise ValueError("Недопустимый статус команды")
        result = (result or "").strip()[:1000]
        updated_at = time.time()
        with self.lock:
            conn = self._get_conn()
            try:
                cur = conn.execute(
                    """UPDATE command_status
                       SET status=?, result=?, updated_at=?
                       WHERE command_id=? AND agent_id=?""",
                    (status, result, updated_at, command_id, agent_id),
                )
                if cur.rowcount:
                    conn.execute(
                        """INSERT INTO logs
                           (agent_id, message, created_at, event_type, severity)
                           VALUES (?, ?, ?, 'command_' || ?, ?)""",
                        (
                            agent_id,
                            f"Команда {command_id}: {status}"
                            + (f" — {result}" if result else ""),
                            updated_at,
                            status,
                            "error" if status == "failed" else "info",
                        ),
                    )
                    conn.commit()
                    return True
                return False
            finally:
                conn.close()

    def recent_command_statuses(self, limit: int = 100):
        limit = max(1, min(int(limit), 500))
        with self.lock:
            conn = self._get_conn()
            try:
                return [
                    {
                        "command_id": row[0],
                        "agent_id": row[1],
                        "agent_name": row[2] or "Без имени",
                        "command": row[3],
                        "status": row[4],
                        "result": row[5] or "",
                        "updated_at": row[6],
                    }
                    for row in conn.execute(
                        """SELECT s.command_id, s.agent_id, a.agent_name,
                                  s.command, s.status, s.result, s.updated_at
                           FROM command_status s
                           LEFT JOIN agents a ON a.agent_id=s.agent_id
                           ORDER BY s.updated_at DESC LIMIT ?""",
                        (limit,),
                    )
                ]
            finally:
                conn.close()

    # --- конфиги ---

    def upsert_config(self, cfg: dict):
        config_id = cfg.get("id") or uuid.uuid4().hex
        name = (cfg.get("name") or "").strip() or "Без названия"
        body = cfg.get("body")
        if isinstance(body, str):
            try:
                body = json.loads(body)
            except Exception:
                body = {}
        if not isinstance(body, dict):
            body = {}
        with self.lock:
            conn = self._get_conn()
            try:
                conn.execute(
                    """INSERT INTO configs (id, name, body, created_at)
                       VALUES (?,?,?,?)
                       ON CONFLICT(id) DO UPDATE SET
                         name=excluded.name, body=excluded.body""",
                    (config_id, name, json.dumps(body), time.time()),
                )
                conn.commit()
            finally:
                conn.close()
        return config_id

    def delete_config(self, config_id: str):
        with self.lock:
            conn = self._get_conn()
            try:
                conn.execute("DELETE FROM configs WHERE id=?", (config_id,))
                conn.execute("UPDATE agents SET config_id=NULL WHERE config_id=?", (config_id,))
                conn.commit()
            finally:
                conn.close()
        return True

    def list_configs(self):
        with self.lock:
            conn = self._get_conn()
            try:
                cur = conn.execute(
                    "SELECT id, name, body, created_at FROM configs ORDER BY name"
                )
                cols = [d[0] for d in cur.description]
                return [
                    {**dict(zip(cols, r)), "body": json.loads(r[2] or "{}")}
                    for r in cur.fetchall()
                ]
            finally:
                conn.close()

    def get_config(self, config_id: str):
        with self.lock:
            conn = self._get_conn()
            try:
                cur = conn.execute(
                    "SELECT id, name, body FROM configs WHERE id=?",
                    (config_id,),
                )
                r = cur.fetchone()
                if not r:
                    return None
                return {"id": r[0], "name": r[1],
                        "body": json.loads(r[2] or "{}")}
            finally:
                conn.close()

    # --- логи ---

    def add_log(
        self,
        agent_id: str,
        message: str,
        event_type: str = "agent_event",
        severity: str = "info",
    ):
        if severity not in {"info", "warning", "error"}:
            raise ValueError("Недопустимый уровень события")
        retention_days = self.get_event_retention_days()
        created_at = time.time()
        with self.lock:
            conn = self._get_conn()
            try:
                conn.execute(
                    """INSERT INTO logs (agent_id, message, created_at)
                       VALUES (?,?,?)""",
                    (agent_id, message, created_at),
                )
                conn.execute(
                    """UPDATE logs SET event_type=?, severity=?
                       WHERE id=last_insert_rowid()""",
                    (event_type, severity),
                )
                conn.execute(
                    "DELETE FROM logs WHERE created_at < ?",
                    (created_at - retention_days * 86400,),
                )
                conn.commit()
            finally:
                conn.close()

    def get_event_retention_days(self):
        with self.lock:
            conn = self._get_conn()
            try:
                row = conn.execute(
                    "SELECT value FROM event_settings WHERE key='retention_days'"
                ).fetchone()
                return int(row[0]) if row else 30
            finally:
                conn.close()

    def set_event_retention_days(self, days: int):
        if days not in {7, 30, 90}:
            raise ValueError("Срок хранения должен быть 7, 30 или 90 дней")
        with self.lock:
            conn = self._get_conn()
            try:
                conn.execute(
                    """INSERT INTO event_settings (key, value)
                       VALUES ('retention_days', ?)
                       ON CONFLICT(key) DO UPDATE SET value=excluded.value""",
                    (str(days),),
                )
                conn.execute(
                    "DELETE FROM logs WHERE created_at < ?",
                    (time.time() - days * 86400,),
                )
                conn.commit()
            finally:
                conn.close()

    def recent_logs(self, limit: int = 100, hours: int | None = None):
        limit = max(1, min(int(limit), 500))
        cutoff = time.time() - max(1, min(int(hours), 2160)) * 3600 if hours else 0
        with self.lock:
            conn = self._get_conn()
            try:
                cur = conn.execute(
                    """SELECT l.agent_id, a.agent_name, l.message, l.created_at,
                              COALESCE(l.event_type, 'agent_event') AS event_type,
                              COALESCE(l.severity, 'info') AS severity
                       FROM logs l
                       LEFT JOIN agents a ON a.agent_id=l.agent_id
                       WHERE l.created_at >= ?
                       ORDER BY l.id DESC LIMIT ?""",
                    (cutoff, limit),
                )
                cols = [d[0] for d in cur.description]
                return [dict(zip(cols, r)) for r in cur.fetchall()]
            finally:
                conn.close()

    def event_summary(self, hours: int = 24, limit: int = 100):
        hours = max(1, min(int(hours), 2160))
        counts = {"info": 0, "warning": 0, "error": 0}
        cutoff = time.time() - hours * 3600
        retention_days = self.get_event_retention_days()
        with self.lock:
            conn = self._get_conn()
            try:
                conn.execute(
                    "DELETE FROM logs WHERE created_at < ?",
                    (time.time() - retention_days * 86400,),
                )
                for severity, total in conn.execute(
                    """SELECT COALESCE(severity, 'info'), COUNT(*)
                       FROM logs WHERE created_at >= ?
                       GROUP BY COALESCE(severity, 'info')""",
                    (cutoff,),
                ):
                    if severity in counts:
                        counts[severity] += total
                conn.commit()
            finally:
                conn.close()
        events = self.recent_logs(limit, hours)
        return {
            "hours": hours,
            "total": sum(counts.values()),
            "counts": counts,
            "retention_days": retention_days,
            "events": events,
        }


# --------------------- HTTP-обработчик ---------------------

class _Handler(BaseHTTPRequestHandler):
    store: Store = None
    admin_password_hash: str | None = None
    server_version = "AntiGameController/1.0"

    def log_message(self, format, *args):
        logger.info(format, *args)

    def _send_json(self, status: int, body: dict):
        data = json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def _read_json(self):
        n = int(self.headers.get("Content-Length", 0))
        if not n:
            return {}
        return json.loads(self.rfile.read(n).decode("utf-8"))

    def _send_unauthorized(self):
        body = b"Unauthorized"
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="AntiGameController"')
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _require_admin_auth(self) -> bool:
        expected_hash = self.admin_password_hash or ""
        if not expected_hash:
            return True

        header = self.headers.get("Authorization", "")
        if not header.startswith("Basic "):
            self._send_unauthorized()
            return False

        try:
            raw = base64.b64decode(header.split(" ", 1)[1]).decode("utf-8")
        except Exception:
            self._send_unauthorized()
            return False

        if ":" not in raw:
            self._send_unauthorized()
            return False

        _, password = raw.split(":", 1)
        digest = hashlib.sha256((password or "").encode("utf-8")).hexdigest()
        if digest != expected_hash:
            self._send_unauthorized()
            return False

        return True

    # --- маршруты ---

    def do_GET(self):
        p = urlparse(self.path)
        path = p.path.rstrip("/")
        qs = parse_qs(p.query)
        if path == "" or path == "/":
            if not self._require_admin_auth():
                return
            body = ADMIN_HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/agents":
            if not self._require_admin_auth():
                return
            self._send_json(200, {
                "agents": self.store.list_agents(),
                "configs": self.store.list_configs(),
                "groups": self.store.list_groups(),
            })
            return
        if path.startswith("/api/agents/") and path.endswith("/lockscreen"):
            if not self._require_admin_auth():
                return
            agent_id = path.split("/")[3]
            settings = self.store.get_agent_lockscreen_config(agent_id)
            if settings is None:
                self._send_json(404, {"error": "agent not found"})
                return
            self._send_json(200, settings)
            return
        if path == "/api/groups":
            if not self._require_admin_auth():
                return
            self._send_json(200, {"groups": self.store.list_groups()})
            return
        if path == "/api/commands":
            if not self._require_admin_auth():
                return
            self._send_json(200, {
                "commands": self.store.recent_command_statuses()
            })
            return
        if path == "/api/events":
            if not self._require_admin_auth():
                return
            try:
                hours = int((qs.get("hours") or ["24"])[0])
                limit = int((qs.get("limit") or ["100"])[0])
            except ValueError:
                self._send_json(400, {"error": "invalid event range"})
                return
            self._send_json(200, self.store.event_summary(hours, limit))
            return
        if path == "/api/configs":
            if not self._require_admin_auth():
                return
            self._send_json(200, {"configs": self.store.list_configs()})
            return
        if path == "/api/configs/export":
            if not self._require_admin_auth():
                return
            self._send_json(200, {
                "configs": self.store.list_configs(),
                "exported_at": time.time(),
            })
            return
        if path.startswith("/api/configs/"):
            if not self._require_admin_auth():
                return
            config_id = path.split("/")[3]
            cfg = self.store.get_config(config_id)
            if not cfg:
                self._send_json(404, {"error": "not found"})
                return
            self._send_json(200, cfg)
            return
        if path.startswith("/api/agents/") and path.endswith("/commands"):
            parts = path.split("/")
            agent_id = parts[3]
            since = float((qs.get("since") or ["0"])[0])
            cmds, new_since = self.store.fetch_commands(agent_id, since)
            self._send_json(200, {
                "commands": [
                    {
                        "command_id": c["command_id"],
                        "command": c["command"],
                        **c["payload"],
                    }
                    for c in cmds
                ],
                "server_ts": new_since,
            })
            return
        if path.startswith("/api/agents/") and path.endswith("/command-results"):
            agent_id = path.split("/")[3]
            try:
                command_id = int((qs.get("command_id") or ["0"])[0])
            except ValueError:
                self._send_json(400, {"error": "invalid command_id"})
                return
            if not command_id:
                self._send_json(400, {"error": "command_id is required"})
                return
            status = self.store.get_command_status(agent_id, command_id)
            if not status:
                self._send_json(404, {"error": "command not found"})
                return
            self._send_json(200, status)
            return
        if path.startswith("/api/agents/") and path.endswith("/group"):
            if not self._require_admin_auth():
                return
            agent_id = path.split("/")[3]
            agent = next(
                (a for a in self.store.list_agents() if a["agent_id"] == agent_id),
                None,
            )
            if agent is None:
                self._send_json(404, {"error": "agent not found"})
                return
            self._send_json(200, {"group_id": agent.get("group_id")})
            return
        if path == "/api/logs":
            if not self._require_admin_auth():
                return
            self._send_json(200, {"logs": self.store.recent_logs()})
            return
        self._send_json(404, {"error": "not found"})

    def do_POST(self):
        p = urlparse(self.path)
        path = p.path.rstrip("/")
        if path.startswith("/api/agents/") and path.endswith("/heartbeat"):
            agent_id = path.split("/")[3]
            body = self._read_json()
            body["agent_id"] = agent_id
            self.store.upsert_agent(body)
            self._send_json(200, {"ok": True})
            return
        if path.startswith("/api/agents/") and path.endswith("/command-results"):
            agent_id = path.split("/")[3]
            body = self._read_json()
            try:
                command_id = int(body.get("command_id") or 0)
                status = body.get("status")
                result = body.get("result") or ""
                updated = self.store.set_command_status(
                    agent_id, command_id, status, result
                )
            except (TypeError, ValueError) as exc:
                self._send_json(400, {"error": str(exc)})
                return
            if not updated:
                self._send_json(404, {"error": "command not found"})
                return
            self._send_json(200, {"ok": True})
            return
        if path == "/api/groups":
            if not self._require_admin_auth():
                return
            body = self._read_json()
            try:
                group_id = self.store.upsert_group(
                    body.get("name", ""),
                    body.get("id"),
                )
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            self._send_json(200, {"ok": True, "id": group_id})
            return
        if path == "/api/events/retention":
            if not self._require_admin_auth():
                return
            body = self._read_json()
            try:
                self.store.set_event_retention_days(int(body.get("days")))
            except (TypeError, ValueError) as exc:
                self._send_json(400, {"error": str(exc)})
                return
            self._send_json(200, {
                "ok": True,
                "retention_days": self.store.get_event_retention_days(),
            })
            return
        if path.startswith("/api/agents/") and path.endswith("/logs"):
            agent_id = path.split("/")[3]
            body = self._read_json()
            self.store.add_log(agent_id, body.get("message", ""))
            self._send_json(200, {"ok": True})
            return
        if path == "/api/agents/cleanup-offline":
            if not self._require_admin_auth():
                return
            removed = self.store.delete_offline_agents()
            self._send_json(200, {"ok": True, "removed": removed})
            return
        if path.startswith("/api/agents/") and path.endswith("/lockscreen"):
            if not self._require_admin_auth():
                return
            agent_id = path.split("/")[3]
            body = self._read_json()
            try:
                text = validate_lockscreen_text(body.get("text"))
                image_url = validate_image_url(body.get("image_url", ""))
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
                return
            if not self.store.set_agent_lockscreen_config(
                agent_id, text, image_url
            ):
                self._send_json(404, {"error": "agent not found"})
                return
            command_id = self.store.enqueue_command(
                agent_id,
                "set_lockscreen_content",
                {"text": text, "image_url": image_url},
            )
            self._send_json(200, {
                "ok": True,
                "command_id": command_id,
            })
            return
        if path.startswith("/api/agents/") and path.endswith("/command"):
            if not self._require_admin_auth():
                return
            agent_id = path.split("/")[3]
            body = self._read_json()
            cmd = body.get("command")
            payload = {k: v for k, v in body.items() if k != "command"}
            if cmd == "apply_config":
                config_id = body.get("config_id")
                if config_id:
                    cfg = self.store.get_config(config_id)
                    if cfg:
                        payload["config_id"] = config_id
                        payload["config"] = cfg.get("body", {})
                        self.store.set_agent_config(agent_id, config_id)
                        # if payload["config"].get("agent_name"):
                        #     self.store.set_agent_name(agent_id, payload["config"].get("agent_name"))
            if cmd == "rename_agent":
                agent_name = body.get("agent_name", "")
                payload["agent_name"] = agent_name
                self.store.set_agent_name(agent_id, agent_name)
            command_id = self.store.enqueue_command(agent_id, cmd, payload)
            self._send_json(200, {
                "ok": True,
                "queued": cmd,
                "command_id": command_id,
            })
            return
        if path.startswith("/api/agents/") and path.endswith("/group"):
            if not self._require_admin_auth():
                return
            agent_id = path.split("/")[3]
            body = self._read_json()
            group_id = body.get("group_id") or None
            if not self.store.set_agent_group(agent_id, group_id):
                self._send_json(400, {"error": "agent or group not found"})
                return
            self._send_json(200, {"ok": True})
            return
        if path.startswith("/api/groups/"):
            if not self._require_admin_auth():
                return
            group_id = path.split("/")[3]
            self.store.delete_group(group_id)
            self._send_json(200, {"ok": True})
            return
        if path == "/api/configs":
            if not self._require_admin_auth():
                return
            body = self._read_json()
            config_id = self.store.upsert_config(body)
            self._send_json(200, {"ok": True, "id": config_id})
            return
        if path.startswith("/api/configs/"):
            if not self._require_admin_auth():
                return
            config_id = path.split("/")[3]
            self.store.delete_config(config_id)
            self._send_json(200, {"ok": True})
            return
        self._send_json(404, {"error": "not found"})


class _ThreadedServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def start_local_server(port: int, db_path: str, admin_password_hash: str | None = None):
    """Запускает локальный сервер и админку в фоне."""
    store = Store(db_path)
    _Handler.store = store
    _Handler.admin_password_hash = admin_password_hash
    try:
        srv = _ThreadedServer(("0.0.0.0", port), _Handler)
    except OSError as e:
        logger.error(f"Не удалось запустить локальный сервер: {e}")
        return None
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    ip = get_local_ip()
    logger.info(
        f"Локальная админка запущена: http://{ip}:{port}/"
    )
    return srv


def get_local_ip() -> str:
    BAD_PREFIXES = (
        "127.", "0.",
        "172.0.", "172.16.", "172.17.", "172.18.", "172.19.",
        "172.20.", "172.30.", "172.31.",
        "192.168.56.", "192.168.122.", "169.254.",
    )
    for test_target in [("8.8.8.8", 80), ("1.1.1.1", 80)]:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.settimeout(0.5)
            s.connect(test_target)
            ip = s.getsockname()[0]
            s.close()
            if ip and not any(ip.startswith(p) for p in BAD_PREFIXES):
                return ip
        except Exception:
            pass
    try:
        hostname = socket.gethostname()
        infos = socket.gethostbyname_ex(hostname)
        for ip in infos[2]:
            if (
                (ip.startswith("192.168.") or ip.startswith("10."))
                and not any(ip.startswith(p) for p in BAD_PREFIXES)
                and ":" not in ip
            ):
                return ip
    except Exception:
        pass
    return "127.0.0.1"
"""
Автообновление через GitHub Releases.

Логика:
1. При запуске и периодически (раз в N часов) проверяем
   GET https://api.github.com/repos/{owner}/{repo}/releases/latest
2. Сравниваем тег с сохранённым в конфиге installed_version.
3. Если есть новая версия и включён auto_update -> скачиваем .exe и
   запускаем updater.bat, который:
   - дождётся, пока текущий EXE закроется
   - заменит файл на новый
   - запустит его
4. Если включён auto_update=False -> уведомление в UI, ручной апдейт.

Используется чистый stdlib (urllib.request), без внешних зависимостей.
"""
import os
import sys
import json
import time
import tempfile
import threading
import urllib.request
import subprocess
import ssl
import re
from urllib.parse import urlparse
from logger import get_logger
from version import CURRENT_VERSION


def _hidden_startupinfo():
    """STARTUPINFO, которая скрывает дочернее консольное окно на Windows."""
    if os.name != "nt":
        return None
    try:
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = subprocess.SW_HIDE
        return si
    except Exception:
        return None


logger = get_logger("Updater")

CHECK_INTERVAL = 6 * 3600   # 6 часов
GITHUB_REPOSITORY = "AkiraShiro/antigamecontroller"


class AutoUpdater:
    def __init__(self, config: dict, main_window=None):
        self.config = config
        self.main = main_window
        self.running = False
        self.thread: threading.Thread | None = None
        self._update_lock = threading.Lock()

    # ----- публичный API -----

    def start(self):
        if self.running:
            return
        if not self.config.get("auto_update", True):
            logger.info("Автообновление отключено в конфиге")
            return
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False

    def check_now(self):
        """Принудительная проверка (для UI-кнопки)."""
        try:
            info = self._fetch_release()
            self._maybe_apply(info)
            return True, info
        except Exception as e:
            logger.error(f"Проверка обновлений не удалась: {e}")
            return False, {"error": str(e)}

    # ----- фоновый цикл -----

    def _loop(self):
        while self.running:
            try:
                info = self._fetch_release()
                self._maybe_apply(info)
            except Exception as e:
                logger.debug(f"updater tick: {e}")
            time.sleep(CHECK_INTERVAL)

    # ----- GitHub API & SSL -----

    def _get_ssl_context(self):
        return ssl.create_default_context()

    def _api_url(self) -> str:
        repo = GITHUB_REPOSITORY
        if not repo or "/" not in repo:
            raise ValueError(
                "github_repo не задан (формат: 'owner/repo')"
            )
        return f"https://api.github.com/repos/{repo}/releases/latest"

    def _fetch_release(self) -> dict:
        url = self._api_url()
        req = urllib.request.Request(url, headers={
            "User-Agent": "AntiGameController-Updater",
            "Accept": "application/vnd.github+json",
        })
        context = self._get_ssl_context()
        with urllib.request.urlopen(req, timeout=15, context=context) as r:
            data = json.loads(r.read().decode("utf-8"))
        return data

    def _maybe_apply(self, release: dict):
        tag = release.get("tag_name") or ""
        version = self._parse_version(tag)
        if version is None:
            logger.warning("Пропускаю релиз с некорректным тегом версии: %r", tag)
            return
        current = self.config.get("installed_version", CURRENT_VERSION)
        current_version = self._parse_version(current)
        if current_version is None:
            logger.warning("Некорректная установленная версия: %r", current)
            return

        if version <= current_version:
            logger.debug(
                "Уже установлена актуальная или более новая версия "
                "(текущая: %s, на сервере: %s)",
                current,
                tag,
            )
            return

        logger.info("Доступна новая версия: %s (текущая %s)", tag, current)
        asset = self._pick_asset(release)
        if not asset:
            logger.warning("В релизе нет подходящего .exe-ассета")
            return
        if not self.config.get("auto_update", True):
            self._notify_new_version(tag, release.get("html_url"))
            return
        if not getattr(sys, "frozen", False):
            logger.info("Автоустановка обновлений доступна только в собранном EXE")
            self._notify_new_version(tag, release.get("html_url"))
            return
        self._download_and_replace(asset["browser_download_url"], tag)

    @staticmethod
    def _parse_version(version: str):
        match = re.fullmatch(r"v?(\d+(?:\.\d+){1,3})", str(version).strip())
        if not match:
            return None
        return tuple(int(part) for part in match.group(1).split(".")) + (0,) * (
            4 - len(match.group(1).split("."))
        )

    def _pick_asset(self, release: dict) -> dict | None:
        """Ищет .exe, желательно с 'AntiGame' в имени."""
        assets = release.get("assets", [])
        if not isinstance(assets, list):
            return None
        cands = [
            asset for asset in assets
            if isinstance(asset, dict)
            and isinstance(asset.get("name"), str)
            and asset["name"].lower().endswith(".exe")
            and self._is_github_asset_url(asset.get("browser_download_url"))
        ]
        if not cands:
            return None
        for a in cands:
            if "antigame" in a["name"].lower():
                return a
        return cands[0]

    @staticmethod
    def _is_github_asset_url(url: str | None) -> bool:
        if not isinstance(url, str):
            return False
        parsed = urlparse(url)
        return parsed.scheme == "https" and parsed.hostname == "github.com"

    # ----- скачивание и замена -----

    def _download_and_replace(self, url: str, new_version: str):
        if not self._update_lock.acquire(blocking=False):
            raise RuntimeError("Установка обновления уже выполняется")
        try:
            self._download_and_replace_locked(url, new_version)
        finally:
            self._update_lock.release()

    def _download_and_replace_locked(self, url: str, new_version: str):
        if not self._is_github_asset_url(url):
            raise ValueError("URL установщика должен вести на github.com по HTTPS")
        if self._parse_version(new_version) is None:
            raise ValueError("Некорректная версия установщика")

        logger.info("Скачиваю обновление %s...", new_version)
        download_dir = os.path.join(tempfile.gettempdir(), "antigame_updates")
        os.makedirs(download_dir, exist_ok=True)
        new_exe = os.path.join(download_dir, f"update_{new_version}.exe")
        partial_exe = new_exe + ".download"

        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "AntiGameController-Updater"}
            )
            context = self._get_ssl_context()
            with urllib.request.urlopen(req, timeout=60, context=context) as response:
                content_length = response.headers.get("Content-Length")
                if content_length and int(content_length) > 500 * 1024 * 1024:
                    raise ValueError("Размер установщика превышает 500 МБ")
                total = 0
                with open(partial_exe, "wb") as out_file:
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > 500 * 1024 * 1024:
                            raise ValueError("Размер установщика превышает 500 МБ")
                        out_file.write(chunk)
                if content_length and total != int(content_length):
                    raise ValueError("Скачан неполный установщик")
            with open(partial_exe, "rb") as downloaded:
                if downloaded.read(2) != b"MZ" or total < 64:
                    raise ValueError("Скачанный файл не является EXE")
            os.replace(partial_exe, new_exe)
            self._run_updater_bat(new_exe, new_version)
        except Exception as e:
            for path in (partial_exe, new_exe):
                try:
                    if os.path.isfile(path):
                        os.remove(path)
                except OSError:
                    logger.warning("Не удалось удалить временный файл обновления: %s", path)
            logger.error("Скачивание/замена не удались: %s", e)
            raise

    def _run_updater_bat(self, new_exe: str, new_version: str):
        """Создаёт .bat, который заменит текущий EXE и перезапустит."""
        if os.name != "nt" or not getattr(sys, "frozen", False):
            raise RuntimeError("Замена установщика поддерживается только в Windows EXE")
        current_exe = os.path.abspath(sys.executable)

        bat_path = os.path.join(tempfile.gettempdir(), "antigame_updater.bat")
        marker_dir = os.path.join(tempfile.gettempdir(), "AntiGameController")
        os.makedirs(marker_dir, exist_ok=True)
        update_marker = os.path.join(marker_dir, "update.pending")
        staging_exe = current_exe + ".update"
        backup_exe = current_exe + ".previous"
        
        script = f"""@echo off
setlocal EnableDelayedExpansion
chcp 65001 > nul
set _MEIPASS=
set _MEIPASS2=
set PYINSTALLER_RESET_ENVIRONMENT=1
timeout /t 2 /nobreak > nul
set /a waits=0
:waitloop
tasklist /FI "IMAGENAME eq {os.path.basename(current_exe)}" 2>NUL | find /I "{os.path.basename(current_exe)}" >NUL
if "%ERRORLEVEL%"=="0" (
    set /a waits+=1
    if !waits! GEQ 60 goto failed
    timeout /t 1 /nobreak > nul
    goto waitloop
)
copy /Y "{new_exe}" "{staging_exe}" > nul
if errorlevel 1 goto failed
fc /b "{new_exe}" "{staging_exe}" > nul
if errorlevel 1 goto failed
move /Y "{current_exe}" "{backup_exe}" > nul
if errorlevel 1 goto failed
move /Y "{staging_exe}" "{current_exe}" > nul
if errorlevel 1 (
    move /Y "{backup_exe}" "{current_exe}" > nul
    goto failed
)
fc /b "{new_exe}" "{current_exe}" > nul
if errorlevel 1 (
    del /Q "{current_exe}" > nul
    move /Y "{backup_exe}" "{current_exe}" > nul
    goto failed
)
start "" "{current_exe}"
timeout /t 30 /nobreak > nul
tasklist /FI "IMAGENAME eq {os.path.basename(current_exe)}" 2>NUL | find /I "{os.path.basename(current_exe)}" >NUL
if errorlevel 1 goto rollback
del /Q "{update_marker}" > nul
del /Q "{new_exe}" > nul
del /Q "{backup_exe}" > nul
del /Q "{bat_path}"
exit /b 0
:rollback
del /Q "{current_exe}" > nul
move /Y "{backup_exe}" "{current_exe}" > nul
del /Q "{update_marker}" > nul
del /Q "{new_exe}" > nul
start "" "{current_exe}"
del /Q "{bat_path}"
exit /b 1
:failed
if exist "{backup_exe}" move /Y "{backup_exe}" "{current_exe}" > nul
if exist "{staging_exe}" del /Q "{staging_exe}" > nul
del /Q "{update_marker}" > nul
del /Q "{new_exe}" > nul
del /Q "{backup_exe}" > nul
tasklist /FI "IMAGENAME eq {os.path.basename(current_exe)}" 2>NUL | find /I "{os.path.basename(current_exe)}" >NUL
if errorlevel 1 start "" "{current_exe}"
del /Q "{bat_path}"
exit /b 1
"""
        logger.info("Запускаю updater.bat для замены на %s", new_version)
        try:
            with open(bat_path, "w", encoding="utf-8") as f:
                f.write(script)
            with open(update_marker, "w", encoding="ascii") as marker:
                marker.write(new_version)
            kwargs = {"shell": False, "close_fds": True}
            if os.name == "nt":
                kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
                kwargs["startupinfo"] = _hidden_startupinfo()
            
            # Удаляем переменные PyInstaller из передаваемого окружения
            env = os.environ.copy()
            env.pop("_MEIPASS", None)
            env.pop("_MEIPASS2", None)
            env.pop("PYINSTALLER_RESET_ENVIRONMENT", None)
            env["PYINSTALLER_RESET_ENVIRONMENT"] = "1"

            # Очищаем PATH от старой папки PyInstaller во избежание ошибки DLL
            if hasattr(sys, '_MEIPASS'):
                meipass_dir = sys._MEIPASS
                path_list = env.get("PATH", "").split(os.pathsep)
                # Оставляем только те пути, которые не совпадают со старым _MEIPASS
                path_list = [p for p in path_list if p.lower() != meipass_dir.lower()]
                env["PATH"] = os.pathsep.join(path_list)

            subprocess.Popen(["cmd", "/c", bat_path], env=env, **kwargs)
            
            # Завершаем текущее приложение, чтобы освободить .exe файл для копирования
            logger.info("Завершаем процесс для проведения обновления...")
            try:
                import watchdog
                watchdog.mark_main_shutting_down()
            except Exception:
                pass
            os._exit(0)
        except Exception as e:
            for path in (update_marker, bat_path):
                try:
                    os.remove(path)
                except OSError:
                    pass
            logger.error(f"Не удалось запустить updater.bat: {e}")
            raise

    # ----- UI уведомление -----

    def _notify_new_version(self, tag: str, html_url: str | None):
        """Показывает уведомление в главном окне (если есть)."""
        if not self.main:
            return
        try:
            from PyQt5.QtCore import QMetaObject, Q_ARG, Qt
            # Безопасный вызов окна из фонового потока в основной поток GUI
            QMetaObject.invokeMethod(
                self.main,
                "show_update_notification",
                Qt.QueuedConnection,
                Q_ARG(str, tag),
                Q_ARG(str, html_url or "")
            )
        except Exception as e:
            logger.warning(f"Не удалось отправить уведомление в UI: {e}")
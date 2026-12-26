import psutil
import os
import ctypes
from ctypes import wintypes
from logger import get_logger

# Получаем logger для модуля
logger = get_logger("ProcessManager")

BROWSER_PROCESS_NAMES = {
    "brave.exe",
    "chrome.exe",
    "firefox.exe",
    "msedge.exe",
    "opera.exe",
    "vivaldi.exe",
}


def _get_foreground_window_info():
    if os.name != "nt":
        return None

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowTextW.argtypes = (
        wintypes.HWND,
        wintypes.LPWSTR,
        ctypes.c_int,
    )
    user32.GetWindowThreadProcessId.argtypes = (
        wintypes.HWND,
        ctypes.POINTER(wintypes.DWORD),
    )

    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return None

    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    try:
        process_name = psutil.Process(pid.value).name()
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return None

    title = ctypes.create_unicode_buffer(1024)
    user32.GetWindowTextW(hwnd, title, len(title))
    return {
        "process_name": process_name,
        "title": title.value,
        "pid": pid.value,
        "window_handle": int(hwnd),
    }


def get_active_process():
    """Возвращает имя процесса и PID окна, находящегося в фокусе."""
    window = _get_foreground_window_info()
    if not window:
        return None

    return {
        "process_name": window["process_name"],
        "pid": window["pid"],
    }


def get_active_browser_tab():
    """Возвращает активную вкладку поддерживаемого браузера Windows."""
    window = _get_foreground_window_info()
    if (
        not window
        or window["process_name"].lower() not in BROWSER_PROCESS_NAMES
        or not window["title"]
    ):
        return None
    return window


def close_active_browser_tab(
    expected_title,
    expected_process_name,
    expected_pid,
    expected_window_handle,
):
    """Закрывает вкладку только если ожидаемое окно браузера всё ещё активно."""
    active_tab = get_active_browser_tab()
    if (
        not active_tab
        or active_tab["title"] != expected_title
        or active_tab["process_name"].lower() != str(expected_process_name).lower()
        or active_tab["pid"] != expected_pid
        or active_tab["window_handle"] != expected_window_handle
    ):
        raise RuntimeError("Активная вкладка браузера изменилась")

    from pynput.keyboard import Controller, Key

    keyboard = Controller()
    try:
        keyboard.press(Key.ctrl)
        keyboard.press("w")
        keyboard.release("w")
    finally:
        keyboard.release(Key.ctrl)


def kill_processes(process_names, notification_callback=None):
    """
    Завершает процессы по списку имен

    Args:
        process_names: список имен процессов для завершения
        notification_callback: функция для показа уведомления при закрытии процесса

    Returns:
        список закрытых процессов
    """
    if not process_names:
        return []

    killed_processes = []
    processed_pids = set()  # Отслеживаем уже обработанные PID

    try:
        # Получаем список процессов один раз для эффективности
        processes = list(psutil.process_iter(['pid', 'name']))
        logger.debug(f"Получено {len(processes)} процессов для проверки")
    except Exception as e:
        logger.error(f"Не удалось получить список процессов: {e}")
        return []

    for proc in processes:
        try:
            # Пропускаем уже обработанные процессы
            pid = proc.info['pid']
            if pid in processed_pids:
                continue

            process_name = proc.info['name']

            # Проверяем, есть ли процесс в списке заблокированных
            for blocked_name in process_names:
                if process_name.lower() == blocked_name.lower():
                    # Отмечаем PID как обработанный
                    processed_pids.add(pid)

                    try:
                        # Пытаемся завершить процесс
                        logger.info(
                            f"Завершаем процесс '{process_name}' (PID: {pid})")
                        proc.kill()

                        # Ждем подтверждения завершения (с таймаутом)
                        try:
                            proc.wait(timeout=1)
                            logger.debug(
                                f"Процесс {pid} завершен через kill()")
                        except psutil.TimeoutExpired:
                            # Процесс не завершился за 1 секунду, пробуем
                            # terminate
                            logger.warning(
                                f"Процесс {pid} не завершился через kill(), пробуем terminate()")
                            try:
                                proc.terminate()
                                proc.wait(timeout=2)
                                logger.debug(
                                    f"Процесс {pid} завершен через terminate()")
                            except BaseException:
                                logger.error(
                                    f"Процесс {pid} не удалось завершить даже через terminate()")

                        killed_processes.append(process_name)

                        # Показываем уведомление если передан callback
                        if notification_callback:
                            try:
                                notification_callback(process_name)
                            except Exception as callback_error:
                                logger.error(
                                    f"Ошибка в callback для '{process_name}': {callback_error}")

                    except psutil.NoSuchProcess:
                        # Процесс уже завершился
                        logger.debug(
                            f"Процесс '{process_name}' (PID: {pid}) уже завершен")
                    except psutil.AccessDenied:
                        # Нет прав для завершения
                        logger.warning(
                            f"Нет прав для завершения '{process_name}' (PID: {pid})")
                    except Exception as kill_error:
                        logger.error(
                            f"Не удалось завершить '{process_name}' (PID: {pid}): {kill_error}")

                    break  # Переходим к следующему процессу

        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            # Игнорируем процессы, которые уже не существуют или к которым нет
            # доступа
            continue
        except Exception as e:
            logger.error(f"Ошибка при обработке процесса: {e}")
            continue

    if killed_processes:
        logger.info(f"Всего завершено процессов: {len(killed_processes)}")

    return killed_processes


def get_running_processes():
    """
    Возвращает список всех запущенных процессов

    Returns:
        список словарей с информацией о процессах
    """
    processes = []

    for proc in psutil.process_iter(['pid', 'name', 'username']):
        try:
            processes.append({
                'pid': proc.info['pid'],
                'name': proc.info['name'],
                'username': proc.info['username']
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    return processes


def is_process_running(process_name):
    """
    Проверяет, запущен ли процесс с заданным именем

    Args:
        process_name: имя процесса для проверки

    Returns:
        True если процесс запущен, иначе False
    """
    for proc in psutil.process_iter(['name']):
        try:
            if proc.info['name'].lower() == process_name.lower():
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    return False


if __name__ == "__main__":
    # Тест модуля
    print("Запущенные процессы:")
    for proc in get_running_processes()[:10]:  # Показываем первые 10
        print(f"  {proc['name']} (PID: {proc['pid']})")

import sys
import time

import psutil
import win32con
import win32gui
import win32process
from pywinauto import Application

from logger_config import setup_logging, get_logger

setup_logging()
logger = get_logger(__name__)

# APP_NAME = "UniVPN"
APP_NAME = ""
EXE_NAME = "UniVPN.exe"
BUTTON_TEXT = ["确定", "连接"]

def _window_matches(hwnd):
    if not win32gui.IsWindowVisible(hwnd):
        logger.debug("Window %d not visible", hwnd)
        return False
    title = win32gui.GetWindowText(hwnd)
    if APP_NAME:
        if APP_NAME not in title:
            logger.debug("Window %d title does not contain app name: %s", hwnd, title)
            return False
    _, pid = win32process.GetWindowThreadProcessId(hwnd)
    try:
        process = psutil.Process(pid)
    except psutil.Error:
        logger.exception("Failed to get process for pid %s", pid)
        return False
    return process.name().lower() == EXE_NAME.lower()


def find_app_window():
    matched = []

    def callback(hwnd, _):
        if _window_matches(hwnd):
            matched.append(hwnd)
        return True

    win32gui.EnumWindows(callback, None)
    if matched:
        logger.info("Found window hwnd=%d", matched[0])
        return matched[0]
    logger.warning("No UniVPN window found")
    return None


def bring_to_foreground(hwnd):
    logger.info("Bringing window %d to foreground", hwnd)
    try:
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        win32gui.SetForegroundWindow(hwnd)
    except Exception:
        logger.exception("Failed to bring window %d to foreground", hwnd)


def click_connect_button(pid):
    logger.info("Attempting to connect via process %d", pid)
    try:
        app = Application(backend="uia").connect(process=pid)
        window = app.top_window()
        for text in BUTTON_TEXT:
            button = window.child_window(title=text, control_type="Button")
            if button.exists(timeout=1):
                button.click_input()
                logger.info("Button %s clicked.", text)
                return True
        logger.warning("No button(s) %s found in window for pid %d", ",".join(BUTTON_TEXT), pid)
        return False
    except Exception:
        logger.exception("Error interacting with application process %d", pid)
        return False


def main():
    logger.info("Starting UniVPN connect helper")
    attempts_counter = 1
    while attempts_counter<=5:
        logger.info("Attempt %d of 5", attempts_counter)
        hwnd = find_app_window()
        if hwnd:
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            bring_to_foreground(hwnd)
            if not click_connect_button(pid):
                logger.error("Failed to click connect button for pid %d", pid)
        attempts_counter += 1
        time.sleep(1)
    logger.info("Finished attempt to connect UniVPN")
    return 0


if __name__ == "__main__":
    sys.exit(main())

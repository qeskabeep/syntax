# ©️ Codrago, 2024-2030
# ©️ qeska, 2026-2036
# This file is a part of Syntax Userbot
# 🌐 https://github.com/qeskabeep/syntax
# You can redistribute it and/or modify it under the terms of the GNU AGPLv3
# 🔑 https://www.gnu.org/licenses/agpl-3.0.html

import contextlib
import logging
import os
import time
from datetime import timedelta

import herokutl

parser = herokutl.utils.sanitize_parse_mode("html")
logger = logging.getLogger(__name__)

IS_DOCKER = "DOCKER" in os.environ
IS_HIKKAHOST = "HIKKAHOST" in os.environ
IS_MACOS = "com.apple" in os.environ.get("PATH", "")
IS_USERLAND = "userland" in os.environ.get("USER", "")
IS_WSL = False
IS_WINDOWS = False
with contextlib.suppress(Exception):
    from platform import uname

    if "microsoft-standard" in uname().release:
        IS_WSL = True
    elif uname().system == "Windows":
        IS_WINDOWS = True


def get_named_platform() -> str:
    """
    Returns formatted platform name
    :return: Platform name
    """

    with contextlib.suppress(Exception):
        if os.path.isfile("/proc/device-tree/model"):
            with open("/proc/device-tree/model") as f:
                model = f.read().strip()
                if any(board in model for board in ("Orange", "Raspberry")):
                    return model

    match True:

        case _ if IS_WSL:
            return "WSL"

        case _ if IS_WINDOWS:
            return "Windows"

        case _ if IS_MACOS:
            return "MacOS"

        case _ if IS_USERLAND:
            return "UserLand"

        case _ if IS_HIKKAHOST:
            return "HikkaHost"

        case _ if IS_DOCKER:
            return "Docker"

        case _:
            return "VDS"


def get_named_platform_emoji() -> str:
    """
    Returns emoji for current platform
    """

    with contextlib.suppress(Exception):
        if os.path.isfile("/proc/device-tree/model"):
            with open("/proc/device-tree/model") as f:
                model = f.read()
                if "Orange" in model:
                    return "🍊 "

                if "Raspberry" in model:
                    return "🍇 "
                else:
                    return "?"

    match True:

        case _ if IS_WSL:
            return "🍀 "

        case _ if IS_WINDOWS:
            return "💻 "

        case _ if IS_MACOS:
            return "🍏 "

        case _ if IS_USERLAND:
            return "🐧 "

        case _ if IS_HIKKAHOST:
            return "🌼 "

        case _ if IS_DOCKER:
            return "🐳 "

        case _:
            return "💎 "


# Custom Telegram Premium emoji of the Syntax pack (qeskabeep/syntax, assets/emoji)
# name -> (fallback emoji, emoji-id or None)
BRAND_EMOJI = {
    "star": ("✨", "5008179613734537681"),
    "planet": ("🪐", "5008392699946993812"),
    "s": ("⚾", "5008174425414043601"),
    "y": ("🫵", "5008316124975073555"),
    "n": ("⛔", "5008214634897869369"),
    "t": ("🥀", "5008387640475519267"),
    "a": ("🅰️", "5008548993806895407"),
    "x": ("✖️", "5008047075338750224"),
    "terminal": ("🏧", "5008299851343988944"),
    "code": ("📟", "5008251292443740242"),
    "bolt": ("⚡", "5008444282504219068"),
    "gear": ("⚙️", "5008555535042086914"),
    "shield": ("🛡️", "5008022868903070270"),
    "moon": ("🌖", "5005959691168122757"),
    "crown": ("👑", "5006194698893658483"),
    "check": ("✅", "5028280593255762117"),
    "cross": ("❌", "5028306131131303939"),
    "warn": ("⚠️", "5028346254715783283"),
    "search": ("🔍", "5028392769211599082"),
    "lock": ("🔒", "5028475503166622340"),
    "bell": ("🔔", "5028464761453414701"),
    "play": ("▶️", "5028306255685355584"),
    "music": ("🎵", "5028554152607748397"),
    "cloud": ("☁️", "5028408974123207779"),
    "update": ("🔄", "5028483917007554169"),
}

TOPIC_EMOJI = {
    "trash": ("🗑️", "5005927289934842065"),
    "offtopic": ("✉️", "5006244219866581120"),
    "support": ("🛟", "5008088929795049337"),
    "bugs": ("🪲", "5005906691271691078"),
    "ideas": ("💡", "5006173846827437045"),
    "commit": ("📍", "5006093887421286926"),
    "info": ("❔", "5008285016526949037"),
    "faq": ("❓", "5008371255175284825"),
}


def _custom_emoji(fallback: str, emoji_id: str | None) -> str:
    if not emoji_id:
        return fallback

    return f'<tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji>'


def get_brand_emoji(name: str) -> str:
    """
    Returns HTML of a Syntax brand custom emoji
    :param name: Key of BRAND_EMOJI
    :return: HTML string
    """
    fallback, emoji_id = BRAND_EMOJI.get(name, ("✦", None))
    return _custom_emoji(fallback, emoji_id)


def get_topic_emoji(name: str) -> str:
    """
    Returns HTML of a Syntax topic custom emoji
    :param name: Key of TOPIC_EMOJI
    :return: HTML string
    """
    fallback, emoji_id = TOPIC_EMOJI.get(name, ("💬", None))
    return _custom_emoji(fallback, emoji_id)


def get_platform_emoji() -> str:
    """
    Returns the Syntax brand emoji
    :return: Emoji string
    """
    return get_brand_emoji("star") + " "


def uptime() -> int:
    """
    Returns userbot uptime in seconds
    """
    current_uptime = round(time.perf_counter() - init_ts)
    return current_uptime


def formatted_uptime() -> str:
    """
    Returns formatted uptime including days if applicable.
    :return: Formatted uptime
    """
    total_seconds = uptime()
    days, remainder = divmod(total_seconds, 86400)
    time_formatted = str(timedelta(seconds=remainder))
    if days > 0:
        return f"{days} day(s), {time_formatted}"
    return time_formatted


def get_ram_usage() -> float:
    """Returns current process tree memory usage in MB"""
    try:
        import psutil

        current_process = psutil.Process(os.getpid())
        mem = current_process.memory_info()[0] / 2.0**20
        for child in current_process.children(recursive=True):
            mem += child.memory_info()[0] / 2.0**20
        return round(mem, 1)
    except Exception:
        return 0


def get_ram_usage_system() -> dict:
    """
    Get system-wide RAM usage information
    :return: Dictionary with used, total in MB and percent
    """
    try:
        import psutil

        vm = psutil.virtual_memory()
        return {
            "percent": round(vm.percent, 1),
            "used": round(vm.used / 1024 / 1024),
            "total": round(vm.total / 1024 / 1024),
        }
    except Exception:
        return {"error": "Failed to get RAM usage"}


def get_swap_usage() -> dict:
    """
    Get swap usage information
    :return: Dictionary with used, total in MB and percent, or error string
    """
    try:
        import psutil

        swap = psutil.swap_memory()
        if swap.total == 0:
            return {"error": "Swap is not configured on this system"}
        return {
            "percent": round(swap.percent, 1),
            "used": round(swap.used / 1024 / 1024),
            "total": round(swap.total / 1024 / 1024),
        }
    except Exception:
        return {"error": "Failed to get swap usage"}


def get_cpu_usage():
    """
    Get CPU usage percentage using system-wide metrics
    Falls back to psutil.cpu_percent() to avoid /proc/stat permission issues
    """
    import psutil

    try:
        cpu_percent = psutil.cpu_percent(interval=0.1)
        return f"{cpu_percent:.2f}"
    except PermissionError:
        try:
            cpu_percent = psutil.cpu_percent(interval=0)
            return f"{cpu_percent:.2f}" if cpu_percent != 0 else "0.00"
        except Exception:
            return "0.00"
    except Exception:
        return "0.00"


init_ts = time.perf_counter()

get_platform_name = get_named_platform


def get_ip_address() -> str:
    """
    Get the public IP address
    :return: IP address string
    """
    try:
        import requests

        response = requests.get("https://api.ipify.org?format=json", timeout=5)
        return response.json()["ip"]
    except Exception:
        return "Unknown"


def get_disk_usage() -> dict:
    """
    Get disk usage information
    :return: Dictionary with total, used, free in GB
    """
    try:
        import psutil

        disk = psutil.disk_usage("/")
        return {
            "total": round(disk.total / (1024**3), 2),
            "used": round(disk.used / (1024**3), 2),
            "free": round(disk.free / (1024**3), 2),
            "percent": disk.percent,
        }
    except Exception:
        return {"total": 0, "used": 0, "free": 0, "percent": 0}

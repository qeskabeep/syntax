# ©️ qeska, 2026-2036
# This file is a part of Syntax Userbot
# 🌐 https://github.com/qeskabeep/syntax
# You can redistribute it and/or modify it under the terms of the GNU AGPLv3
# 🔑 https://www.gnu.org/licenses/agpl-3.0.html

import contextlib
import glob
import io
import logging
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

import requests
from herokutl.tl.custom import Message

from .. import loader, utils

logger = logging.getLogger(__name__)

API = "https://api.github.com"
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "Syntax-Userbot",
}
WEB_HEADERS = {
    "Accept": "text/html,application/xhtml+xml",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
}
RAW_HEADERS = {
    "User-Agent": "Syntax-Userbot",
}

BROWSER_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "/usr/bin/microsoft-edge",
    "/usr/bin/microsoft-edge-stable",
    "/usr/bin/google-chrome",
    "/usr/bin/google-chrome-stable",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
    "/snap/bin/chromium",
    "/usr/lib/chromium/chromium",
    "/opt/google/chrome/chrome",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]

_BROWSER_SETUP_STATE = {"tried": False, "failed_at": 0.0}
_BROWSER_SETUP_RETRY = 1800


def _request(url: str, token: str = "") -> requests.Response:
    headers = dict(HEADERS)
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return requests.get(url, headers=headers, timeout=10)


def _web_request(url: str) -> requests.Response:
    return requests.get(url, headers=WEB_HEADERS, timeout=10)


def _raw_request(url: str) -> requests.Response:
    return requests.get(url, headers=RAW_HEADERS, timeout=10)


def _strip_tags(value: str) -> str:
    return re.sub(r"<[^>]+>", "", value or "").strip()


def _count(value: str):
    value = (value or "").strip().lower().replace(",", "")
    if not value:
        return None
    mult = 1
    if value.endswith("k"):
        mult = 1000
        value = value[:-1]
    elif value.endswith("m"):
        mult = 1000000
        value = value[:-1]
    try:
        return int(float(value) * mult)
    except ValueError:
        return None


def _find_browser():
    for path in BROWSER_CANDIDATES:
        if os.path.isfile(path):
            return path
    for name in (
        "msedge",
        "microsoft-edge",
        "google-chrome",
        "chromium",
        "chromium-browser",
        "chrome",
    ):
        found = shutil.which(name)
        if found:
            return found

    patterns = [
        os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome"),
        os.path.expanduser(
            "~/.cache/ms-playwright/chromium-*/chrome-linux*/headless_shell"
        ),
        os.path.expanduser(
            "~/Library/Caches/ms-playwright/chromium-*/chrome-mac*/Chromium.app/Contents/MacOS/Chromium"
        ),
        os.path.join(
            os.environ.get("LOCALAPPDATA", ""),
            "ms-playwright",
            "chromium-*",
            "chrome-win",
            "chrome.exe",
        ),
    ]
    for pattern in patterns:
        matches = sorted(glob.glob(pattern), reverse=True)
        for match in matches:
            if os.path.isfile(match):
                return match
    return None


def _install_playwright_browser() -> bool:
    logger.info("GitHub screenshot: installing Playwright Chromium")
    try:
        import playwright  # noqa: F401
    except ImportError:
        logger.info("Installing playwright package…")
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "--quiet",
                "--disable-pip-version-check",
                "playwright",
            ],
            timeout=600,
            capture_output=True,
            check=False,
        )
        if result.returncode != 0:
            logger.warning(
                "Playwright pip install failed: %s",
                (result.stderr or b"")[-300:],
            )
            return False

    logger.info("Downloading Chromium for Playwright…")
    result = subprocess.run(
        [sys.executable, "-m", "playwright", "install", "chromium"],
        timeout=900,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        logger.warning(
            "Playwright chromium install failed: %s",
            (result.stderr or b"")[-500:],
        )
        return False

    try:
        subprocess.run(
            [sys.executable, "-m", "playwright", "install-deps", "chromium"],
            timeout=300,
            capture_output=True,
            check=False,
        )
    except Exception:
        pass

    return _find_browser() is not None


def _ensure_browser():
    browser = _find_browser()
    if browser:
        return browser

    state = _BROWSER_SETUP_STATE
    if state["failed_at"] and time.time() - state["failed_at"] < _BROWSER_SETUP_RETRY:
        return None

    state["tried"] = True
    if _install_playwright_browser():
        state["failed_at"] = 0.0
        return _find_browser()

    state["failed_at"] = time.time()
    return None


def _screenshot(url: str, out_path: str, width: int = 1280, height: int = 800) -> bool:
    browser = _ensure_browser()
    if not browser:
        logger.warning("GitHub screenshot: no browser found")
        return False

    for headless_flag in ("--headless=new", "--headless"):
        profile_dir = tempfile.mkdtemp(prefix="syntax_gh_browser_")
        try:
            result = subprocess.run(
                [
                    browser,
                    headless_flag,
                    "--disable-gpu",
                    "--no-sandbox",
                    "--hide-scrollbars",
                    "--no-first-run",
                    "--disable-extensions",
                    "--disable-background-networking",
                    f"--user-data-dir={profile_dir}",
                    f"--window-size={width},{height}",
                    f"--screenshot={out_path}",
                    url,
                ],
                timeout=90,
                capture_output=True,
                check=False,
            )
            if result.returncode != 0:
                logger.warning(
                    "GitHub screenshot failed (%s): %s",
                    result.returncode,
                    (result.stderr or b"")[-300:],
                )
        except Exception:
            logger.exception("GitHub screenshot failed")
        finally:
            shutil.rmtree(profile_dir, ignore_errors=True)

        if os.path.isfile(out_path) and os.path.getsize(out_path) > 0:
            return True

    return False


def _markdown_to_html(md: str) -> str:
    text = md.replace("\r\n", "\n")
    blocks = []

    def code_repl(match):
        blocks.append(match.group(1))
        return f"\x00BLOCK{len(blocks) - 1}\x00"

    text = re.sub(r"```[^\n]*\n(.*?)```", code_repl, text, flags=re.S)
    text = utils.escape_html(text)
    text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"(?m)^\s{0,3}#{1,6}\s+(.*)$", r"<b>\1</b>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"__(.+?)__", r"<b>\1</b>", text)
    text = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", text)
    for index, block in enumerate(blocks):
        text = text.replace(
            f"\x00BLOCK{index}\x00",
            f"<pre>{utils.escape_html(block)}</pre>",
        )
    return text


def _parse_user_html(html: str, username: str):
    if not html:
        return None

    login = username
    name = None
    if m := re.search(r'<span[^>]*class="[^"]*p-name[^"]*"[^>]*>(.*?)</span>', html, re.S):
        name = _strip_tags(m.group(1)) or None

    bio = None
    if m := re.search(r'<div[^>]*class="[^"]*p-note[^"]*"[^>]*>(.*?)</div>', html, re.S):
        bio = _strip_tags(m.group(1)) or None
    if not bio:
        if m := re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', html):
            desc = m.group(1)
            if not re.search(r"has \d+ repositor", desc):
                bio = desc or None

    data = {
        "login": login,
        "name": name,
        "bio": bio,
        "html_url": f"https://github.com/{username}",
        "public_repos": None,
        "followers": None,
        "following": None,
        "company": None,
        "location": None,
        "blog": None,
        "created_at": None,
    }

    if m := re.search(r'<meta[^>]+name="description"[^>]+content="[^"]*has (\d+) repositor', html):
        data["public_repos"] = int(m.group(1))

    m = re.search(
        r'href="[^"]*tab=followers"[^>]*>.*?<span[^>]*class="[^"]*text-bold[^"]*"[^>]*>([^<]+)</span>\s*followers',
        html,
        re.S,
    )
    if m:
        data["followers"] = _count(m.group(1))

    m = re.search(
        r'href="[^"]*tab=following"[^>]*>.*?<span[^>]*class="[^"]*text-bold[^"]*"[^>]*>([^<]+)</span>\s*following',
        html,
        re.S,
    )
    if m:
        data["following"] = _count(m.group(1))

    if m := re.search(r'<span[^>]*itemprop="worksFor"[^>]*>(.*?)</span>', html, re.S):
        data["company"] = _strip_tags(m.group(1)) or None
    if m := re.search(r'<span[^>]*itemprop="homeLocation"[^>]*>(.*?)</span>', html, re.S):
        data["location"] = _strip_tags(m.group(1)) or None
    if m := re.search(r'<li[^>]*itemprop="url"[^>]*>.*?<a[^>]+href="([^"]+)"', html, re.S):
        data["blog"] = m.group(1)

    return data


def _parse_repo_html(html: str, owner: str, repo: str):
    if not html:
        return None

    full_name = f"{owner}/{repo}"
    description = None
    if m := re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', html):
        description = m.group(1)
        suffix = f" - {full_name}"
        if description.endswith(suffix):
            description = description[: -len(suffix)]
        if description == full_name:
            description = None

    def prop(name, default=None):
        m = re.search(rf'"{name}"\s*:\s*(\d+|true|false)', html)
        if not m:
            return default
        value = m.group(1)
        if value in ("true", "false"):
            return value == "true"
        return int(value)

    return {
        "full_name": full_name,
        "description": description,
        "private": prop("isPrivate", False),
        "archived": prop("isArchived", False),
        "fork": prop("isFork", False),
        "stargazers_count": prop("stargazerCount", 0),
        "forks_count": prop("forksCount", 0),
        "watchers_count": prop("watcherCount", 0),
        "subscribers_count": prop("watcherCount", 0),
        "open_issues_count": None,
        "language": None,
        "license": None,
        "pushed_at": None,
        "updated_at": None,
        "html_url": f"https://github.com/{full_name}",
    }


@loader.tds
class GitHubMod(loader.Module):
    """Looks up GitHub profiles and repositories"""

    strings = {
        "name": "GitHub",
        "network_error": "<tg-emoji emoji-id=5028306131131303939>❌</tg-emoji> GitHub did not answer. Try again later.",
        "rate_limit": "<tg-emoji emoji-id=5028306131131303939>❌</tg-emoji> GitHub rate limit reached. Try again in a few minutes.",
        "not_found_user": "<tg-emoji emoji-id=5028306131131303939>❌</tg-emoji> User <b>{}</b> was not found on GitHub.",
        "not_found_repo": "<tg-emoji emoji-id=5028306131131303939>❌</tg-emoji> Repository <b>{}</b> was not found on GitHub.",
        "bad_repo": "<tg-emoji emoji-id=5028306131131303939>❌</tg-emoji> Use <code>{prefix}ghrepo owner/repo</code>.",
        "bad_user": "<tg-emoji emoji-id=5028306131131303939>❌</tg-emoji> Not a valid GitHub username: <b>{}</b>.",
        "menu_repo": "<b>{}</b>\n<i>{}</i>\n\nWhat to show?",
        "menu_user": "<b>{}</b>\n<i>{}</i>\n\nWhat to show?",
        "btn_shot": "🖼 Screenshot",
        "btn_fullshot": "🌐 Full page screenshot",
        "btn_readme": "📄 README",
        "shot_failed": "<tg-emoji emoji-id=5028306131131303939>❌</tg-emoji> Could not take a screenshot.",
        "no_browser": "<tg-emoji emoji-id=5028306131131303939>❌</tg-emoji> No browser found on the server to take a screenshot.",
        "preparing_browser": "<tg-emoji emoji-id=5028483917007554169>🔄</tg-emoji> Preparing browser for screenshots, this takes a couple of minutes…",
        "no_readme": "<tg-emoji emoji-id=5008285016526949037>❔</tg-emoji> This page has no README.md.",
        "readme_header": "<b>{}</b> — README\n\n{}",
        "_cfg_doc_token": "GitHub token (optional). Raises API rate limit from 60 to 5000 requests per hour",
    }

    def __init__(self):
        self.config = loader.ModuleConfig(
            loader.ConfigValue(
                "token",
                "",
                lambda: self.strings["_cfg_doc_token"],
                validator=loader.validators.String(),
            ),
        )

    USERNAME_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")
    REPO_PART_RE = re.compile(r"^[A-Za-z0-9_.-]+$")

    async def _api(self, path: str):
        """Returns (data, error, rate_limited)"""
        try:
            response = await utils.run_sync(
                _request, f"{API}{path}", self.config["token"]
            )
        except requests.RequestException:
            logger.exception("GitHub request failed: %s", path)
            return None, self.strings["network_error"], False

        if response.status_code == 404:
            return None, None, False

        if response.status_code == 403 or response.status_code == 429:
            body = response.text[:500].lower()
            remaining = response.headers.get("x-ratelimit-remaining")
            limited = (
                remaining == "0"
                or "rate limit" in body
                or response.status_code == 429
            )
            if limited:
                logger.warning("GitHub API rate limit hit for %s", path)
                return None, None, True
            return None, self.strings["network_error"], False

        if response.status_code != 200:
            return None, self.strings["network_error"], False

        try:
            return response.json(), None, False
        except ValueError:
            return None, self.strings["network_error"], False

    async def _fetch_readme(self, owner: str, repo: str):
        """Fetches README.md text from raw.githubusercontent.com"""
        for name in ("README.md", "readme.md", "Readme.md", "README.markdown"):
            try:
                response = await utils.run_sync(
                    _raw_request,
                    f"https://raw.githubusercontent.com/{owner}/{repo}/HEAD/{name}",
                )
            except requests.RequestException:
                continue
            if response.status_code == 200 and response.text.strip():
                return response.text
        return None

    def _shot_markup(self, url: str, caption: str, owner: str | None, repo: str | None):
        url_html = utils.escape_html(url)
        buttons = [
            [
                {
                    "text": self.strings["btn_shot"],
                    "callback": self.inline__gh_shot,
                    "args": (url, caption, 800),
                },
                {
                    "text": self.strings["btn_fullshot"],
                    "callback": self.inline__gh_shot,
                    "args": (url, caption, 2000),
                },
            ]
        ]
        if owner and repo:
            buttons.append(
                [
                    {
                        "text": self.strings["btn_readme"],
                        "callback": self.inline__gh_readme,
                        "args": (owner, repo, caption, url_html),
                    }
                ]
            )
        return buttons

    async def inline__gh_shot(self, call, url: str, caption: str, height: int):
        await call.answer("Taking a screenshot…")
        target = self.tg_id
        out_path = os.path.join(
            tempfile.gettempdir(), f"syntax_gh_{utils.rand(10)}.png"
        )
        try:
            if not _find_browser():
                await self.inline.bot.send_message(
                    target,
                    self.strings["preparing_browser"],
                    parse_mode="html",
                )

            ok = await utils.run_sync(_screenshot, url, out_path, 1280, int(height))
            if not ok:
                await self.inline.bot.send_message(
                    target,
                    self.strings["shot_failed"],
                    parse_mode="html",
                )
                return

            with open(out_path, "rb") as f:
                photo = io.BytesIO(f.read())
            photo.name = "screenshot.png"

            await self.inline.bot.send_photo(
                target,
                photo,
                caption=caption,
                parse_mode="html",
            )
        except Exception:
            logger.exception("GitHub screenshot send failed")
            with contextlib.suppress(Exception):
                await self.inline.bot.send_message(
                    target,
                    self.strings["shot_failed"],
                    parse_mode="html",
                )
        finally:
            with contextlib.suppress(OSError):
                os.remove(out_path)

    async def inline__gh_readme(self, call, owner: str, repo: str, caption: str, url_html: str):
        await call.answer("Loading README…")
        md = await self._fetch_readme(owner, repo)
        if not md:
            await call.answer(self.strings["no_readme"], show_alert=True)
            return

        if len(md) > 3100:
            md = md[:3100].rstrip() + "\n\n…"
        body = _markdown_to_html(md)
        text = self.strings["readme_header"].format(caption, body)
        text += f'\n\n🔗 <a href="{url_html}">Open on GitHub</a>'
        if len(text) > 4000:
            text = text[:3900] + "…"

        await self.inline.bot.send_message(
            self.tg_id,
            text,
            parse_mode="html",
            link_preview=False,
        )

    async def _get_user(self, username: str):
        data, error, limited = await self._api(f"/users/{username}")
        if limited:
            try:
                response = await utils.run_sync(
                    _web_request, f"https://github.com/{username}"
                )
                if response.status_code == 404:
                    data = None
                elif response.status_code == 200:
                    data = _parse_user_html(response.text, username)
                else:
                    data = None
                    error = self.strings["network_error"]
            except requests.RequestException:
                error = self.strings["rate_limit"]
        return data, error

    async def _get_repo(self, owner: str, repo: str):
        data, error, limited = await self._api(f"/repos/{owner}/{repo}")
        if limited:
            try:
                response = await utils.run_sync(
                    _web_request, f"https://github.com/{owner}/{repo}"
                )
                if response.status_code == 404:
                    data = None
                elif response.status_code == 200:
                    data = _parse_repo_html(response.text, owner, repo)
                else:
                    data = None
                    error = self.strings["network_error"]
            except requests.RequestException:
                error = self.strings["rate_limit"]
        return data, error

    @loader.command()
    async def github(self, message: Message):
        """[username] - Show a GitHub profile"""
        username = utils.get_args_raw(message).strip().lstrip("@")
        if not username:
            reply = await message.get_reply_message()
            if reply and reply.sender_id:
                sender = await message.client.get_entity(reply.sender_id)
                username = (getattr(sender, "username", None) or "").strip()
            if not username:
                await utils.answer(
                    message,
                    f"{utils.get_brand_emoji('cross')} Use <code>{utils.escape_html(self.get_prefix())}github username</code>",
                )
                return

        if not self.USERNAME_RE.fullmatch(username):
            await utils.answer(message, self.strings["bad_user"].format(utils.escape_html(username)))
            return

        data, error = await self._get_user(username)
        if error:
            await utils.answer(message, error)
            return
        if data is None:
            await utils.answer(
                message,
                self.strings["not_found_user"].format(utils.escape_html(username)),
            )
            return

        readme = await self._fetch_readme(username, username)
        esc = utils.escape_html
        caption = f"<b>{esc(data.get('name') or username)}</b> (@{esc(data.get('login') or username)})"
        if bio := data.get("bio"):
            caption += f"\n<i>{esc(bio)}</i>"

        await self.inline.form(
            text=self.strings["menu_user"].format(
                esc(data.get("login") or username),
                "GitHub profile",
            ),
            message=message,
            reply_markup=self._shot_markup(
                data.get("html_url") or f"https://github.com/{username}",
                caption,
                username if readme else None,
                username if readme else None,
            ),
        )

    @loader.command()
    async def ghrepo(self, message: Message):
        """[owner/repo] - Show a GitHub repository"""
        repo = utils.get_args_raw(message).strip()
        repo = repo.replace("https://github.com/", "").replace("http://github.com/", "").strip("/")
        if repo.endswith(".git"):
            repo = repo[:-4]
        parts = repo.split("/")
        if (
            len(parts) != 2
            or not all(self.REPO_PART_RE.fullmatch(p) for p in parts)
            or parts[0] in (".", "..")
            or parts[1] in (".", "..")
        ):
            await utils.answer(
                message,
                self.strings["bad_repo"].format(prefix=utils.escape_html(self.get_prefix())),
            )
            return

        owner, name = parts
        data, error = await self._get_repo(owner, name)
        if error:
            await utils.answer(message, error)
            return
        if data is None:
            await utils.answer(
                message,
                self.strings["not_found_repo"].format(utils.escape_html(repo)),
            )
            return

        readme = await self._fetch_readme(owner, name)
        esc = utils.escape_html
        full_name = data.get("full_name") or repo
        caption = f"<b>{esc(full_name)}</b>"
        if data.get("private"):
            caption += " " + utils.get_brand_emoji("lock")
        if description := data.get("description"):
            caption += f"\n<i>{esc(description)}</i>"

        await self.inline.form(
            text=self.strings["menu_repo"].format(
                esc(full_name),
                "GitHub repository",
            ),
            message=message,
            reply_markup=self._shot_markup(
                data.get("html_url") or f"https://github.com/{owner}/{name}",
                caption,
                owner if readme else None,
                name if readme else None,
            ),
        )

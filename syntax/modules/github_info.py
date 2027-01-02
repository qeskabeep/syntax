# ©️ qeska, 2026-2036
# This file is a part of Syntax Userbot
# 🌐 https://github.com/qeskabeep/syntax
# You can redistribute it and/or modify it under the terms of the GNU AGPLv3
# 🔑 https://www.gnu.org/licenses/agpl-3.0.html

import logging
import re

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


def _request(url: str, token: str = "") -> requests.Response:
    headers = dict(HEADERS)
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return requests.get(url, headers=headers, timeout=10)


def _web_request(url: str) -> requests.Response:
    return requests.get(url, headers=WEB_HEADERS, timeout=10)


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
        if error:
            await utils.answer(message, error)
            return
        if data is None:
            await utils.answer(
                message,
                self.strings["not_found_user"].format(utils.escape_html(username)),
            )
            return

        esc = utils.escape_html
        lines = []
        name = data.get("name")
        header = f"<b>{esc(name)}</b> (@{esc(data.get('login') or username)})" if name else f"<b>@{esc(data.get('login') or username)}</b>"
        lines.append(header)
        if bio := data.get("bio"):
            lines.append(f"<i>{esc(bio)}</i>")
        lines.append("")
        stats = []
        if data.get("public_repos") is not None:
            stats.append(f"📦 Repos: <b>{data['public_repos']}</b>")
        if data.get("followers") is not None:
            stats.append(f"👥 Followers: <b>{data['followers']}</b>")
        if data.get("following") is not None:
            stats.append(f"➡️ Following: <b>{data['following']}</b>")
        if stats:
            lines.append(" · ".join(stats))
        if company := data.get("company"):
            lines.append(f"🏢 {esc(company)}")
        if location := data.get("location"):
            lines.append(f"📍 {esc(location)}")
        if blog := data.get("blog"):
            link = blog if blog.startswith(("http://", "https://")) else f"https://{blog}"
            lines.append(f"🔗 <a href=\"{esc(link)}\">{esc(blog)}</a>")
        if created := data.get("created_at"):
            lines.append(f"🗓 Joined: <b>{esc(str(created)[:10])}</b>")
        lines.append(f"\n🔗 <a href=\"{esc(data.get('html_url') or '')}\">github.com/{esc(data.get('login') or username)}</a>")

        await utils.answer(message, "\n".join(lines))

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

        data, error, limited = await self._api(f"/repos/{parts[0]}/{parts[1]}")
        if limited:
            try:
                response = await utils.run_sync(
                    _web_request, f"https://github.com/{parts[0]}/{parts[1]}"
                )
                if response.status_code == 404:
                    data = None
                elif response.status_code == 200:
                    data = _parse_repo_html(response.text, parts[0], parts[1])
                else:
                    data = None
                    error = self.strings["network_error"]
            except requests.RequestException:
                error = self.strings["rate_limit"]
        if error:
            await utils.answer(message, error)
            return
        if data is None:
            await utils.answer(
                message,
                self.strings["not_found_repo"].format(utils.escape_html(repo)),
            )
            return

        esc = utils.escape_html
        lines = [f"<b>{esc(data.get('full_name') or repo)}</b>"]
        if data.get("private"):
            lines[0] += " " + utils.get_brand_emoji("lock")
        if data.get("archived"):
            lines[0] += " 🗄 archived"
        if data.get("fork"):
            lines[0] += " 🍴 fork"
        if description := data.get("description"):
            lines.append(f"<i>{esc(description)}</i>")
        lines.append("")
        lines.append(
            f"⭐ Stars: <b>{data.get('stargazers_count', 0)}</b> · "
            f"🍴 Forks: <b>{data.get('forks_count', 0)}</b> · "
            f"👁 Watchers: <b>{data.get('subscribers_count') or data.get('watchers_count', 0)}</b>"
            + (
                f" · ❗ Issues: <b>{data['open_issues_count']}</b>"
                if data.get("open_issues_count") is not None
                else ""
            )
        )
        if language := data.get("language"):
            lines.append(f"💻 Language: <b>{esc(language)}</b>")
        if (license_info := data.get("license")) and license_info.get("spdx_id"):
            lines.append(f"📄 License: <b>{esc(license_info['spdx_id'])}</b>")
        if updated := data.get("pushed_at") or data.get("updated_at"):
            lines.append(f"🕒 Updated: <b>{esc(str(updated)[:10])}</b>")
        lines.append(f"\n🔗 <a href=\"{esc(data.get('html_url') or '')}\">github.com/{esc(repo)}</a>")

        await utils.answer(message, "\n".join(lines))

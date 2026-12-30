# ©️ qeska, 2026-2036
# This file is a part of Syntax Userbot
# 🌐 https://github.com/qeskabeep/syntax
# You can redistribute it and/or modify it under the terms of the GNU AGPLv3
# 🔑 https://www.gnu.org/licenses/agpl-3.0.html

import logging

import requests
from herokutl.tl.custom import Message

from .. import loader, utils

logger = logging.getLogger(__name__)

API = "https://api.github.com"
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "Syntax-Userbot",
}


def _request(url: str) -> requests.Response:
    return requests.get(url, headers=HEADERS, timeout=10)


@loader.tds
class GitHubMod(loader.Module):
    """Looks up GitHub profiles and repositories"""

    strings = {
        "name": "GitHub",
        "network_error": "❌ GitHub did not answer. Try again later.",
        "rate_limit": "❌ GitHub rate limit reached. Try again in a few minutes.",
        "not_found_user": "❌ User <b>{}</b> was not found on GitHub.",
        "not_found_repo": "❌ Repository <b>{}</b> was not found on GitHub.",
        "bad_repo": "❌ Use <code>{prefix}ghrepo owner/repo</code>.",
    }

    async def _api(self, path: str):
        try:
            response = await utils.run_sync(_request, f"{API}{path}")
        except requests.RequestException:
            logger.exception("GitHub request failed: %s", path)
            return None, self.strings["network_error"]

        if response.status_code == 404:
            return None, None

        if response.status_code == 403 or response.status_code == 429:
            return None, self.strings["rate_limit"]

        if response.status_code != 200:
            return None, self.strings["network_error"]

        try:
            return response.json(), None
        except ValueError:
            return None, self.strings["network_error"]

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
                    f"❌ Use <code>{utils.escape_html(self.get_prefix())}github username</code>",
                )
                return

        if not username.replace("-", "").isalnum():
            await utils.answer(message, self.strings["not_found_user"].format(utils.escape_html(username)))
            return

        data, error = await self._api(f"/users/{username}")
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
        if len(parts) != 2 or not all(parts):
            await utils.answer(
                message,
                self.strings["bad_repo"].format(prefix=utils.escape_html(self.get_prefix())),
            )
            return

        data, error = await self._api(f"/repos/{parts[0]}/{parts[1]}")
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
            lines[0] += " 🔒"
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
            f"👁 Watchers: <b>{data.get('subscribers_count') or data.get('watchers_count', 0)}</b> · "
            f"❗ Issues: <b>{data.get('open_issues_count', 0)}</b>"
        )
        if language := data.get("language"):
            lines.append(f"💻 Language: <b>{esc(language)}</b>")
        if (license_info := data.get("license")) and license_info.get("spdx_id"):
            lines.append(f"📄 License: <b>{esc(license_info['spdx_id'])}</b>")
        if updated := data.get("pushed_at") or data.get("updated_at"):
            lines.append(f"🕒 Updated: <b>{esc(str(updated)[:10])}</b>")
        lines.append(f"\n🔗 <a href=\"{esc(data.get('html_url') or '')}\">github.com/{esc(repo)}</a>")

        await utils.answer(message, "\n".join(lines))

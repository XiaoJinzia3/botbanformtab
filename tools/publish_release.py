#!/usr/bin/env python3
"""
Publish a GitHub Release for BotBan with the built jars attached.

Authentication uses the credentials already stored for git (via
`git credential fill`), so no token has to be put on the command line or in
this file. The GitHub API is reached through the local proxy (127.0.0.1:7890).

Usage:
    python tools/publish_release.py
"""
from __future__ import annotations

import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "XiaoJinzia3/botbanformtab"
TAG = "v1.0.0"
TITLE = "BotBan 1.0.0 — Minecraft 26.2 / 26.3"
PROXY = "http://127.0.0.1:7890"

BODY = """BotBan 1.0.0 — Minecraft 26.2 / 26.3

一个 MaLiLib 附属模组：屏蔽 **Tab 玩家列表** 与 **旁观模式中键菜单** 中名字带指定前缀（默认 `bot_`）的玩家。

## 下载

| 文件 | 游戏版本 | 最低 Fabric Loader | 最低 MaLiLib |
|---|---|---|---|
| `botban-1.0.0-fabric-26.2.jar` | 26.2 | 0.19.3 | 0.29.3 |
| `botban-1.0.0-fabric-26.3.jar` | 26.3 | 0.20.1 | 0.30.2 |

## 安装

1. 安装 Fabric Loader 与 [MaLiLib](https://modrinth.com/mod/malilib)（最低版本见上表）。
2. 把对应版本的 jar 放进 `.minecraft/mods/`。
3. 纯客户端模组，服务端无需安装。

## 配置

| 配置项 | 默认值 | 说明 |
|---|---|---|
| `hideTabListBots` | `true` | 在 Tab 列表中屏蔽机器人玩家 |
| `hideSpectatorMenuBots` | `true` | 在旁观模式中键菜单中屏蔽机器人玩家 |
| `ignoreCase` | `true` | 匹配前缀时忽略大小写 |
| `botPrefixes` | `["bot_"]` | 机器人玩家名字前缀列表 |

配置界面：Mod Menu → MaLiLib → 配置界面 → 顶部下拉选择 BotBan，或直接编辑 `config/botban.json`。

## 说明

- 机器人在原版 80 人 Tab 上限**之前**被过滤，不会再把正常玩家/旁观玩家挤出列表。
- 项目源码与构建脚本：https://github.com/XiaoJinzia3/botbanformtab
"""

ASSETS = [
    ROOT / "dist" / "botban-1.0.0-fabric-26.2.jar",
    ROOT / "dist" / "botban-1.0.0-fabric-26.3.jar",
]


def get_token() -> str:
    proc = subprocess.run(
        ["git", "credential", "fill"],
        input="protocol=https\nhost=github.com\n\n",
        text=True,
        capture_output=True,
        cwd=str(ROOT),
    )
    for line in proc.stdout.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1]
    print(proc.stderr, file=sys.stderr)
    raise SystemExit("No GitHub credential available from git")


def main() -> None:
    token = get_token()
    opener = urllib.request.build_opener(
        urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
    )

    def api(method: str, url: str, payload=None, raw: bytes | None = None, content_type: str = "application/json"):
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "botban-release-script",
        }
        if raw is not None:
            body = raw
            headers["Content-Type"] = content_type
        elif payload is not None:
            body = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = content_type
        else:
            body = None

        req = urllib.request.Request(url, data=body, headers=headers, method=method)

        try:
            with opener.open(req, timeout=180) as response:
                text = response.read().decode("utf-8") or "null"
                return response.status, json.loads(text)
        except urllib.error.HTTPError as error:
            text = error.read().decode("utf-8") or "null"
            try:
                return error.code, json.loads(text)
            except json.JSONDecodeError:
                return error.code, {"message": text}

    print(f"repository: {REPO}")

    status, user = api("GET", "https://api.github.com/user")
    if status != 200:
        raise SystemExit(f"token check failed ({status}): {user}")
    print(f"authenticated as: {user.get('login')}")

    status, release = api("GET", f"https://api.github.com/repos/{REPO}/releases/tags/{TAG}")

    if status == 200:
        print(f"release {TAG} already exists (id {release['id']}), reusing it")
        release_id = release["id"]
        # Remove previously uploaded assets with the same names so they can be replaced
        for asset in release.get("assets", []):
            if asset["name"] in {p.name for p in ASSETS}:
                del_status, _ = api("DELETE", f"https://api.github.com/repos/{REPO}/releases/assets/{asset['id']}")
                print(f"  removed old asset {asset['name']} ({del_status})")
    elif status == 404:
        status, release = api(
            "POST",
            f"https://api.github.com/repos/{REPO}/releases",
            payload={
                "tag_name": TAG,
                "target_commitish": "main",
                "name": TITLE,
                "body": BODY,
                "draft": False,
                "prerelease": False,
            },
        )
        if status not in (200, 201):
            raise SystemExit(f"release creation failed ({status}): {release}")
        release_id = release["id"]
        print(f"created release {TAG} (id {release_id})")
    else:
        raise SystemExit(f"release lookup failed ({status}): {release}")

    for path in ASSETS:
        if not path.is_file():
            raise SystemExit(f"asset not found: {path}")

        url = f"https://uploads.github.com/repos/{REPO}/releases/{release_id}/assets?name={path.name}"
        status, asset = api("POST", url, raw=path.read_bytes(), content_type="application/java-archive")

        if status not in (200, 201):
            raise SystemExit(f"asset upload failed for {path.name} ({status}): {asset}")

        print(f"  uploaded {asset.get('name')} ({asset.get('size')} bytes)")

    print("release url:", release.get("html_url", f"https://github.com/{REPO}/releases/tag/{TAG}"))


if __name__ == "__main__":
    main()

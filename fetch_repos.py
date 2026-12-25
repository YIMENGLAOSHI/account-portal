#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""抓取账号仓库元数据快照（数据源，供 build_site.py 生成索引页）。

诚实纪律：页面里的每个数字都来自这份快照或仓内已验证工件，
带 retrieved_at；不手写统计值，避免抄错后无从追溯。
"""
import json
import os
import subprocess
import urllib.request
from datetime import datetime, timezone

OWNER = "YIMENGLAOSHI"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "repos.json")


def gh_get(url, tok):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + tok,
                                              "Accept": "application/vnd.github+json"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read().decode())


def token():
    p = subprocess.run(["git", "credential", "fill"],
                       input="protocol=https\nhost=github.com\n\n",
                       capture_output=True, text=True)
    for line in p.stdout.splitlines():
        if line.startswith("password="):
            return line.split("=", 1)[1]
    raise SystemExit("取不到 github.com 凭据")


def main():
    tok = token()
    repos, page = [], 1
    while True:
        batch = gh_get("https://api.github.com/user/repos?per_page=100&page=%d"
                       "&type=owner&sort=updated" % page, tok)
        if not batch:
            break
        repos += batch
        page += 1
    snap = {
        "owner": OWNER,
        "retrieved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(repos),
        "repos": [{
            "name": r["name"],
            "desc": r.get("description") or "",
            "size_kb": r.get("size", 0),
            "language": r.get("language") or "",
            "pushed_at": (r.get("pushed_at") or "")[:10],
            "visibility": "public" if not r.get("private") else "private",
            "archived": bool(r.get("archived")),
            "url": r["html_url"],
        } for r in sorted(repos, key=lambda x: x["name"].lower())],
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(snap, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    pub = sum(1 for r in snap["repos"] if r["visibility"] == "public")
    arc = sum(1 for r in snap["repos"] if r["archived"])
    print("   快照 = %d 仓（public %d / archived %d）→ data/repos.json"
          % (snap["count"], pub, arc))


if __name__ == "__main__":
    main()

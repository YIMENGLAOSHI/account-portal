#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_site.py — 从 data/repos.json 生成索引页与首页统计块。

纪律：索引页的仓库数、集群分布、可见性统计一律**由快照生成**，
不在 HTML 里手写数字——手写就会漂移（本账号已多次栽在这上面）。
内容页里的实测/文献数字则由人工核对后写入，各页自带出处。
"""
import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "site")
DATA = os.path.join(HERE, "data", "repos.json")

# 集群归类：按仓名前缀/关键词，顺序即优先级（第一个命中生效）
CLUSTERS = [
    ("载具与实时裁决", "vehicle-ir.html", ("vehicle-universal-ir", "drive-gate")),
    ("跨物种基因契约", "bioir.html", ("bioir-spec", "genome-evolution", "ctdna")),
    ("乐谱与声音工程", "music.html", ("score-universal-ir", "bloom-scores", "duanxian", "spiral-studio")),
    ("形式化与精密拟合", "sylva.html", ("TOE-SYLVA", "sylva-", "PFE")),
    ("证据治理与审计", "audit.html", ("heng", "evidence-schema", "seam-audit",
                                     "flow-topological-storage", "observer-method",
                                     "agent-tool-audit", "scientific-typesetting-kit",
                                     "bigym2-perception-audit", "flora-agent-kit")),
    ("花园研究治理体系", "garden.html", ("garden-", "bloombloomgarden", "product-forge")),
]
KEYWORD_FALLBACK = ("千界花园", "garden", "研究线")

SEARCH_JS = """
const q = document.getElementById('rq');
const rows = Array.from(document.querySelectorAll('#repo-table tbody tr'));
q.addEventListener('input', () => {
  const t = q.value.trim().toLowerCase();
  let n = 0;
  rows.forEach(r => {
    const hit = !t || r.textContent.toLowerCase().includes(t);
    r.style.display = hit ? '' : 'none';
    if (hit) n++;
  });
  document.getElementById('rcount').textContent = n + ' / ' + rows.length;
});
"""


def classify(name, desc):
    low = name.lower()
    for label, page, keys in CLUSTERS:
        for k in keys:
            if low.startswith(k.lower()) or k.lower() in low:
                return label, page
    d = (desc or "")
    if any(w in d for w in KEYWORD_FALLBACK):
        return "花园研究治理体系", "garden.html"
    return "其他与工具", "repos.html"


def build_repos_page(snap, clusters):
    rows = []
    for r in snap["repos"]:
        label, page = classify(r["name"], r["desc"])
        flag = []
        if r["archived"]:
            flag.append('<span class="warn">archived · 已封存（Actions/Dependabot 关）</span>')
        if r["visibility"] == "private":
            flag.append('<span class="bad">private</span>')
        desc = html.escape(r["desc"]) if r["desc"] else '<span class="src">（无描述）</span>'
        rows.append(
            "<tr><td><a href=\"%s\">%s</a></td><td>%s</td>"
            "<td><a href=\"%s\">GitHub ↗</a></td><td class=\"num\">%s</td>"
            "<td>%s</td><td>%s</td></tr>" % (
                page, html.escape(r["name"]), desc, r["url"],
                "{:,}".format(int(r["size_kb"] / 1024.0)) + " MB" if r["size_kb"] >= 1024
                else str(r["size_kb"]) + " KB",
                r["pushed_at"], " ".join(flag) or "public"))
    total = snap["count"]
    pub = sum(1 for r in snap["repos"] if r["visibility"] == "public")
    arc = sum(1 for r in snap["repos"] if r["archived"])
    return """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>全量仓库索引 · YIMENGLAOSHI</title>
<link rel="stylesheet" href="style.css"></head>
<body><div class="wrap">
<header class="site">
  <h1>全量仓库索引</h1>
  <p class="lede">共 <b>%d</b> 个仓库（public %d / archived %d）。已归档仓已于 <b>2026-12-31</b> 封存：Actions 与 Dependabot 均已关闭，防止归档后 CI 空跑与告警噪音（plan2 P2 封存）。
  数据源：<code>data/repos.json</code>，快照时间 <code>%s</code>，由 <code>fetch_repos.py</code>
  从 GitHub API 抓取后由 <code>build_site.py</code> 生成——本页所有数字均为程序生成，非手写。</p>
</header>
<input type="search" id="rq" placeholder="过滤：仓名 / 描述 / 语言 / 日期 …">
<p class="src">当前显示 <span id="rcount">%d / %d</span></p>
<table id="repo-table">
<thead><tr><th>仓库</th><th>自述（摘自仓库 description）</th><th>源码</th>
<th class="num">体积</th><th>最近推送</th><th>状态</th></tr></thead>
<tbody>
%s
</tbody></table>
<footer class="site">本索引只罗列仓库自述，不代表本站对其结论的背书；
各项目的证据强度分级见 <a href="index.html">首页</a>。</footer>
</div><script>%s</script></body></html>
""" % (total, pub, arc, snap["retrieved_at"], total, total,
       "\n".join(rows), SEARCH_JS)


def cluster_summary(snap):
    counts = {}
    for r in snap["repos"]:
        label, _ = classify(r["name"], r["desc"])
        counts[label] = counts.get(label, 0) + 1
    return counts


def inject_index(snap, counts):
    path = os.path.join(SITE, "index.html")
    s = open(path, encoding="utf-8").read()
    stats = ["<div class=\"kpi\"><b>%d</b><span>公开仓库（快照）</span></div>" % snap["count"]]
    for label, page, _ in CLUSTERS:
        stats.append("<div class=\"kpi\"><b>%d</b><span>%s</span></div>"
                     % (counts.get(label, 0), label))
    block = "\n".join(stats)
    s = re.sub(r"(<!--STATS:BEGIN-->).*(<!--STATS:END-->)",
               "\\1\n" + block + "\n\\2", s, flags=re.S)
    s = re.sub(r"(<!--SNAP:BEGIN-->).*(<!--SNAP:END-->)",
               "\\1<code>%s</code>（GitHub API 快照，%d 仓）\\2"
               % (snap["retrieved_at"], snap["count"]), s, flags=re.S)
    open(path, "w", encoding="utf-8", newline="\n").write(s)
    return counts


def main():
    snap = json.load(open(DATA, encoding="utf-8"))
    counts = cluster_summary(snap)
    with open(os.path.join(SITE, "repos.html"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(build_repos_page(snap, counts))
    injected = inject_index(snap, counts)
    print("   集群分布：")
    for k, v in sorted(injected.items(), key=lambda x: -x[1]):
        print("     %-12s %d" % (k, v))
    print("   site/repos.html = %d B" % os.path.getsize(os.path.join(SITE, "repos.html")))


if __name__ == "__main__":
    main()

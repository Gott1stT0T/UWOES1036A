#!/usr/bin/env python3
"""Build the self-contained ES1036a study guide HTML."""
from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
OUT = ROOT / "ES1036a_Java_Study_Guide.html"

CONTENT_FILES = [
    "content_01_units_1_4.html",
    "content_02_units_5_8.html",
    "content_03_units_9_11.html",
    "content_04_exams.html",
]

CODE_BLOCK_RE = re.compile(
    r"```([A-Za-z0-9_+-]*)(?:\s+title=\"([^\"]*)\")?\s*\n(.*?)```",
    re.DOTALL,
)
HEADING_RE = re.compile(r"<h([23])\b([^>]*)>(.*?)</h\1>", re.DOTALL)
ATTR_RE = re.compile(r'([A-Za-z0-9_-]+)="([^"]*)"')

COPY_ICON = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="9" y="9" width="12" height="12" rx="2"></rect>'
    '<path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>'
    "</svg>"
)

LANG_LABELS = {
    "java": ("Java", "java"),
    "text": ("Output", "text"),
    "bash": ("Shell", "bash"),
    "sql": ("SQL", "sql"),
    "xml": ("XML", "xml"),
    "": ("Code", "text"),
}


def strip_tags(value: str) -> str:
    value = re.sub(r"<[^>]+>", "", value)
    return html.unescape(value).strip()


def parse_attrs(raw: str) -> dict[str, str]:
    return {k: v for k, v in ATTR_RE.findall(raw)}


def code_block(lang: str, title: str | None, code: str) -> str:
    label, data_lang = LANG_LABELS.get(lang.lower(), (lang or "Code", lang or "text"))
    code = code.rstrip("\n")
    escaped = html.escape(code, quote=False)
    file_html = f'<span class="code-file">{html.escape(title)}</span>' if title else ""
    return (
        f'<div class="code-block" data-lang="{html.escape(data_lang)}">'
        '<div class="code-top">'
        f'<span class="code-lang">{html.escape(label)}</span>'
        f"{file_html}"
        '<button class="copy-btn" type="button" aria-label="复制此段代码">'
        f"{COPY_ICON}<span class=\"copy-label\">复制</span></button>"
        "</div>"
        f'<pre tabindex="0"><code>{escaped}</code></pre>'
        "</div>"
    )


def render_content() -> str:
    raw_parts = []
    for name in CONTENT_FILES:
        path = SRC / name
        if not path.exists():
            raise FileNotFoundError(f"Missing content file: {path}")
        raw_parts.append(path.read_text(encoding="utf-8"))
    raw = "\n\n".join(raw_parts)
    rendered = CODE_BLOCK_RE.sub(
        lambda m: code_block(m.group(1), m.group(2), m.group(3)), raw
    )
    # Wrap tables for horizontal scrolling, unless the author already did.
    def maybe_wrap_table(match: re.Match) -> str:
        before = rendered[max(0, match.start() - 90):match.start()]
        if 'class="table-wrap"' in before:
            return match.group(1)
        return f'<div class="table-wrap">{match.group(1)}</div>'

    rendered = re.sub(r"(<table\b[\s\S]*?</table>)", maybe_wrap_table, rendered)
    return rendered


def build_nav(content: str) -> tuple[str, str]:
    headings = list(HEADING_RE.finditer(content))
    groups: list[dict] = []
    current: dict | None = None

    for match in headings:
        level = int(match.group(1))
        attrs = parse_attrs(match.group(2))
        heading_id = attrs.get("id")
        if not heading_id:
            continue
        title = attrs.get("data-toc") or strip_tags(match.group(3))
        title = re.sub(r"\s+", " ", title).strip()
        number = attrs.get("data-num", "")
        if number:
            title = re.sub(r"^" + re.escape(number) + r"\s*", "", title).strip()
        if level == 2:
            current = {"id": heading_id, "title": title, "num": number, "children": []}
            groups.append(current)
        elif level == 3 and current is not None:
            current["children"].append(
                {"id": heading_id, "title": title, "num": number}
            )

    toc_rows: list[str] = []
    qn_rows: list[str] = []
    for idx, group in enumerate(groups):
        open_class = " open" if idx == 0 else ""
        child_links = []
        for child in group["children"]:
            num = (
                f'<span class="tn">{html.escape(child["num"])}</span> '
                if child["num"]
                else ""
            )
            child_links.append(
                f'<a class="toc-link" href="#{html.escape(child["id"])}">'
                f"{num}{html.escape(child['title'])}</a>"
            )
        toc_rows.append(
            f'<div class="toc-group{open_class}" data-group="{html.escape(group["id"])}">'
            '<div class="toc-unit-row">'
            f'<a class="toc-unit-link" href="#{html.escape(group["id"])}">'
            f'<span class="n">{html.escape(group["num"])}</span>{html.escape(group["title"])}</a>'
            '<button class="toc-toggle" type="button" '
            f'aria-expanded="{"true" if idx == 0 else "false"}" '
            f'aria-label="展开或收起 {html.escape(group["title"])}">'
            '<span class="chev"></span></button>'
            "</div>"
            '<div class="toc-sub"><div class="toc-sub-inner">'
            + "".join(child_links)
            + "</div></div></div>"
        )
        qn_rows.append(
            f'<a class="qn-item" href="#{html.escape(group["id"])}" '
            f'data-target="{html.escape(group["id"])}" '
            f'title="{html.escape(group["num"] + " " + group["title"])}">'
            f'<span class="qn-num">{html.escape(group["num"])}</span>'
            f'<span class="qn-label">{html.escape(group["title"])}</span></a>'
        )
    return "\n".join(toc_rows), "\n".join(qn_rows)


def build() -> None:
    css = (SRC / "style.css").read_text(encoding="utf-8")
    js = (SRC / "app.js").read_text(encoding="utf-8")
    content = render_content()
    toc_html, qn_html = build_nav(content)

    page = f"""<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="ES1036a Java 编程基础完整知识点手册：按课件顺序整理，含可复制代码、章节跳转、黑夜模式与往年真题解析。">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f6f5f0">
<title>ES1036a · Java 编程基础完整知识点手册</title>
<script>
(function () {{
  try {{
    var q = new URLSearchParams(window.location.search).get("theme");
    var t = (q === "light" || q === "dark") ? q : localStorage.getItem("es1036-theme");
    if (!t) t = window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
    document.documentElement.dataset.theme = t;
  }} catch (e) {{}}
}})();
</script>
<style>
{css}
</style>
</head>
<body>
<a class="skip-link" href="#main">跳到正文</a>
<div class="reading-progress" aria-hidden="true"><span id="progressBar"></span></div>

<aside class="sidebar" id="sidebar" aria-label="课程目录">
  <div class="sidebar-head">
    <div class="brand-mark" aria-hidden="true">ES</div>
    <div class="brand-copy">
      <strong>ES1036a · Java</strong>
      <span>Study Guide</span>
    </div>
    <button class="sidebar-close" id="sidebarClose" type="button" aria-label="关闭目录">
      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>
    </button>
  </div>

  <div class="toc-tools">
    <div class="toc-search-wrap">
      <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.2-3.2"/></svg>
      <input id="tocSearch" type="search" placeholder="筛选目录…" autocomplete="off" aria-label="筛选目录">
    </div>
    <button class="toc-expand" id="tocExpand" type="button">全部展开</button>
  </div>

  <nav id="toc" aria-label="章节目录">
    {toc_html}
  </nav>

  <div class="sidebar-foot">
    <strong>快捷键</strong> · <span class="kbd">/</span> 搜索目录<br>
    共 11 个单元 + 往年真题 · 按课件顺序整理
  </div>
</aside>

<div class="overlay" id="overlay" aria-hidden="true"></div>

<header class="topbar">
  <button class="menu-btn" id="menuBtn" type="button" aria-controls="sidebar" aria-expanded="true" aria-label="收起或展开目录">
    <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>
  </button>
  <div class="crumb">
    <span>ES1036a</span><span class="dot"></span><span class="crumb-long">学习手册</span><span class="dot"></span>
    <strong id="crumbCurrent">开始</strong>
  </div>
  <div class="top-actions">
    <button class="icon-btn" id="themeToggle" type="button" aria-pressed="false" aria-label="切换到黑夜模式" title="黑夜模式">
      <svg class="moon" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A8.5 8.5 0 1 1 11.2 3 6.6 6.6 0 0 0 21 12.8Z"/></svg>
      <svg class="sun" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
      <span class="label">黑夜</span>
    </button>
    <button class="icon-btn" type="button" onclick="window.print()" aria-label="打印或导出 PDF" title="打印 / 导出 PDF">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9V3h12v6M6 18H4a2 2 0 0 1-2-2v-5a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v5a2 2 0 0 1-2 2h-2"/><rect x="6" y="14" width="12" height="8" rx="1"/></svg>
      <span class="label">打印</span>
    </button>
  </div>
</header>

<main class="main" id="main">
  <div class="content">
    <section class="hero" id="top">
      <div class="hero-kicker">Western Engineering · ES1036a · Fall 2026</div>
      <h1>Java 编程基础<em>完整知识点手册</em></h1>
      <p class="hero-sub">
        把 Unit 1–11 的全部课件知识点，按课堂顺序重新组织成一份可检索、可跳转、可复制的学习手册。
        从计算机系统、语法、流程控制、方法与数组，一直走到类、继承、多态和接口；最后是 2019–2021 期末与模拟卷的完整答案库。
      </p>
      <div class="hero-actions">
        <a class="btn btn-primary" href="#u1">从 Unit 1 开始
          <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
        </a>
        <a class="btn btn-ghost" href="#exam-bank">直接看往年真题</a>
      </div>
      <div class="hero-stats">
        <div class="stat"><b>11</b><span>课件单元</span></div>
        <div class="stat"><b>24</b><span>份原始 PDF</span></div>
        <div class="stat"><b>100+</b><span>代码示例</span></div>
        <div class="stat"><b>4</b><span>套往年试卷</span></div>
      </div>
      <div class="hero-note">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3a6 6 0 0 0-3.6 10.8c.5.4.8 1 .8 1.7V17h5.6v-1.5c0-.7.3-1.3.8-1.7A6 6 0 0 0 12 3Z"/><path d="M9.5 20h5M10 22h4"/></svg>
        <span><strong>怎么用：</strong>左侧目录可整体收起，章节右侧有快速跳转；所有黑色代码块右上角都有“复制”。按 <span class="kbd">/</span> 可以直接筛选目录。</span>
      </div>
    </section>

    <div class="card-grid" aria-label="使用提示">
      <div class="card">
        <span class="big">01</span>
        <h4>先建立骨架</h4>
        <p>每个 Unit 开头都有“本单元在考什么”，先把术语和代码结构过一遍，再回填细节。</p>
      </div>
      <div class="card">
        <span class="big">02</span>
        <h4>代码要手敲</h4>
        <p>看懂不等于会写。用右上角复制到 IDE，改掉类名、变量名，再独立默写一次。</p>
      </div>
      <div class="card">
        <span class="big">03</span>
        <h4>真题放最后</h4>
        <p>Unit 1–11 全部读完后，用最后的试卷库限时训练；答案默认折叠，方便先自己做。</p>
      </div>
    </div>

{content}

    <footer class="footer">
      <p><strong>ES1036a · Programming Fundamentals for Engineers</strong> — 复习手册。内容依据 2026 Fall 课件、2019–2021 期末卷与模拟卷整理；课程政策与考试安排以 OWL 和任课教师最新通知为准。</p>
      <p>说明：原始试卷均为 Final Examination / Mock Exam；为方便复习，统一放在页面最末的“往年真题”中。代码答案以清晰、可编译、符合题目要求为目标，不保证与当年评分标准逐字一致。</p>
    </footer>
  </div>
</main>

<nav class="quicknav" aria-label="章节快速跳转">
  {qn_html}
</nav>

<button class="backtop" id="backTop" type="button" aria-label="回到顶部" title="回到顶部">
  <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 19V5M6 11l6-6 6 6"/></svg>
</button>

<script>
{js}
</script>
</body>
</html>
"""
    OUT.write_text(page, encoding="utf-8")
    print(f"Wrote {OUT}")
    print(f"  size: {len(page):,} chars / {OUT.stat().st_size:,} bytes")
    print(f"  nav groups: {qn_html.count('class=\"qn-item\"')}")


if __name__ == "__main__":
    build()

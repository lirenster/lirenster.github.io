#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Zero-dependency generator: input/*.md -> index.html (bilingual single page).

Usage: python3 build.py
"""
import html
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
INPUT = os.path.join(HERE, "input")
ASSETS = os.path.join(HERE, "assets")


def read(name):
    with open(os.path.join(INPUT, name), encoding="utf-8") as f:
        return f.read()


def esc(s):
    return html.escape(s or "", quote=False)


def parse_blocks(text):
    blocks = []
    cur = None
    for line in text.splitlines():
        if line.startswith("## "):
            cur = line[3:].strip()
            blocks.append([cur, []])
        elif cur is not None:
            blocks[-1][1].append(line)
    return blocks


def paragraphs(lines):
    out, cur = [], []
    for ln in lines:
        if not ln.strip():
            if cur:
                out.append(" ".join(cur).strip())
                cur = []
        else:
            cur.append(ln.strip())
    if cur:
        out.append(" ".join(cur).strip())
    return out


def keyed(blocks):
    return {k: "\n".join(v).strip() for k, v in blocks}


def fields(lines):
    out = {}
    for ln in lines:
        if ln.startswith("- ") and ": " in ln:
            k, v = ln[2:].split(": ", 1)
            out[k.strip()] = v.strip()
    return out


def pub_html(p):
    doi = p.get("doi", "").strip()
    title = esc(p.get("title", ""))
    if doi:
        title = '<a href="https://doi.org/{0}" target="_blank" rel="noopener">{1}</a>'.format(
            esc(doi), title)
    parts = [
        '<div class="pub-title">{0}</div>'.format(title),
        '<div class="pub-authors">{0}</div>'.format(esc(p.get("authors", ""))),
    ]
    meta = ['<span class="pub-venue">{0}</span>'.format(esc(p.get("venue", "")))]
    role_zh = p.get("role", "")
    role_en = p.get("role_en", "")
    if role_zh or role_en:
        meta.append('<span class="role"><span class="zh">{0}</span><span class="en">{1}</span></span>'
                    .format(esc(role_zh), esc(role_en)))
    if p.get("note") or p.get("note_en"):
        meta.append('<span class="note"><span class="zh">{0}</span><span class="en">{1}</span></span>'
                    .format(esc(p.get("note", "")), esc(p.get("note_en", ""))))
    parts.append('<div class="pub-meta">{0}</div>'.format(" ".join(meta)))
    return "".join(parts)


def main():
    bio = keyed(parse_blocks(read("bio.md")))
    pubs = [fields(v) for k, v in parse_blocks(read("publications.md")) if k == "pub"]
    tools_blocks = parse_blocks(read("courses_tools.md"))
    tool_intro = keyed(tools_blocks)
    tool_items = [fields(v) for k, v in tools_blocks if k == "item"]

    rep_pubs = [p for p in pubs if p.get("rep") == "yes"]
    all_pubs = [p for p in pubs if p.get("rep") != "yes"]

    bio_zh = "\n".join('<p>{0}</p>'.format(esc(x)) for x in paragraphs(bio["bio_zh"].splitlines()))
    bio_en = "\n".join('<p>{0}</p>'.format(esc(x)) for x in paragraphs(bio["bio_en"].splitlines()))

    def rep_cards(items):
        out = []
        for p in items:
            out.append(
                '<div class="rep-card"><span class="badge"><span class="zh">代表作</span>'
                '<span class="en">Representative</span></span>\n{0}\n</div>'.format(pub_html(p)))
        return "\n".join(out)

    def pub_list(items):
        out = ['<ul class="pubs">']
        for p in items:
            out.append('<li>{0}</li>'.format(pub_html(p)))
        out.append("</ul>")
        return "\n".join(out)

    tool_items_html = []
    for t in tool_items:
        tool_items_html.append(
            '<li><div class="t-name"><a href="{0}" target="_blank" rel="noopener">'
            '<span class="zh">{1}</span><span class="en">{2}</span></a></div>'
            '<div class="t-desc"><span class="zh">{3}</span><span class="en">{4}</span></div></li>'
            .format(esc(t.get("url", "#")), esc(t.get("name", "")), esc(t.get("name_en", "")),
                    esc(t.get("desc", "")), esc(t.get("desc_en", ""))))

    html = TEMPLATE.format(
        name=esc(bio["name"]),
        name_en=esc(bio["name_en"]),
        title=esc(bio["title"]),
        title_en=esc(bio["title_en"]),
        affil=esc(bio["affiliation"]),
        affil_en=esc(bio["affiliation_en"]),
        email=esc(bio["email"]),
        bio_zh=bio_zh,
        bio_en=bio_en,
        reps=rep_cards(rep_pubs),
        pubs=pub_list(all_pubs),
        tool_zh="\n".join("<p>{0}</p>".format(esc(x)) for x in paragraphs(tool_intro["zh"].splitlines())),
        tool_en="\n".join("<p>{0}</p>".format(esc(x)) for x in paragraphs(tool_intro["en"].splitlines())),
        tools="\n".join(["<ul class='tools'>"] + tool_items_html + ["</ul>"]),
    )

    os.makedirs(ASSETS, exist_ok=True)
    avatar_src = os.path.join(INPUT, "avatar.jpg")
    if os.path.exists(avatar_src):
        shutil.copyfile(avatar_src, os.path.join(ASSETS, "avatar.jpg"))
    with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print("index.html generated:", len(html), "bytes,", len(pubs), "publications,",
          len(rep_pubs), "representative")


TEMPLATE = """<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name} {name_en} · {affil}</title>
<style>
:root {{ --navy:#0E2841; --teal:#156082; --orange:#E97132; --ink:#1F2933;
        --muted:#5B6673; --line:#E3E8ED; --panel:#F4F6F8; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB",
       "Microsoft YaHei","Segoe UI",sans-serif; color:var(--ink); background:#fff; line-height:1.65; }}
html.en .zh {{ display:none; }}
html:not(.en) .en {{ display:none; }}
a {{ color:var(--navy); text-decoration:none; }}
a:hover {{ color:var(--orange); }}
.wrap {{ max-width:1000px; margin:0 auto; padding:0 28px; }}
header {{ border-bottom:1px solid var(--line); position:sticky; top:0;
          background:rgba(255,255,255,.95); backdrop-filter:blur(4px); z-index:10; }}
header .wrap {{ display:flex; align-items:center; justify-content:space-between; height:56px; }}
.brand {{ font-weight:700; color:var(--navy); font-size:15px; }}
nav a {{ font-size:13.5px; color:var(--muted); margin-right:16px; }}
nav a:hover {{ color:var(--navy); }}
.lang-switch a {{ font-size:12.5px; padding:4px 12px; margin-left:6px;
    border:1px solid var(--line); border-radius:999px; color:var(--muted); }}
.lang-switch a.active {{ background:var(--navy); color:#fff; border-color:var(--navy); }}
.hero {{ display:flex; gap:40px; padding:42px 0 6px; }}
.hero .side {{ flex:0 0 190px; }}
.avatar {{ width:160px; height:160px; border-radius:10px; object-fit:cover;
           border:1px solid var(--line); display:block; }}
h1.name {{ font-size:24px; margin:16px 0 2px; color:var(--navy); line-height:1.3; }}
.role-line {{ color:var(--muted); font-size:13px; margin:0; }}
.affil {{ font-size:13.5px; margin-top:10px; }}
.email-btn {{ display:inline-block; margin-top:14px; padding:7px 16px;
              border:1.5px solid var(--navy); border-radius:6px; font-size:13px; }}
.email-btn:hover {{ background:var(--navy); color:#fff; }}
.hero .intro {{ flex:1; padding-top:2px; }}
.hero .intro p {{ margin:0 0 12px; font-size:15px; }}
section {{ padding:24px 0 4px; }}
section h2 {{ font-size:18px; color:var(--navy); border-left:4px solid var(--orange);
              padding-left:12px; margin:0 0 10px; }}
section h2 small {{ color:var(--muted); font-weight:400; font-size:13px; margin-left:8px; }}
.rep-card {{ background:var(--panel); border-left:3px solid var(--orange);
             padding:14px 18px; margin:12px 0; border-radius:0 8px 8px 0; }}
.badge {{ display:inline-block; font-size:11px; color:var(--orange);
          border:1px solid var(--orange); border-radius:4px; padding:0 6px; margin-bottom:6px; }}
.pub-title {{ font-size:15px; font-weight:600; color:var(--navy); line-height:1.5; }}
.pub-authors {{ font-size:12px; color:var(--muted); margin-top:3px; }}
.pub-meta {{ font-size:12.5px; color:var(--muted); margin-top:5px; }}
.pub-meta .role {{ color:var(--orange); margin-left:10px; }}
.pub-meta .note {{ margin-left:10px; }}
ul.pubs, ul.tools {{ list-style:none; margin:0; padding:0; }}
ul.pubs li {{ padding:13px 0; border-bottom:1px solid var(--line); }}
ul.pubs li:last-child, ul.tools li:last-child {{ border-bottom:none; }}
ul.tools li {{ padding:12px 0; border-bottom:1px solid var(--line); }}
.t-name {{ font-weight:600; font-size:14.5px; }}
.t-desc {{ font-size:13px; color:var(--muted); margin-top:2px; }}
footer {{ border-top:1px solid var(--line); margin-top:34px; padding:18px 0 30px;
          color:var(--muted); font-size:12.5px; text-align:center; }}
@media (max-width:760px) {{
  .hero {{ flex-direction:column; gap:8px; }}
  .hero .side {{ flex:none; text-align:center; }}
  .avatar {{ margin:0 auto; }}
}}
</style>
</head>
<body>
<header><div class="wrap">
  <div class="brand">{name} <span class="zh">·</span> {name_en}</div>
  <nav>
    <a href="#about"><span class="zh">关于</span><span class="en">About</span></a>
    <a href="#publications"><span class="zh">论文</span><span class="en">Publications</span></a>
    <a href="#tools"><span class="zh">工具与资源</span><span class="en">Tools</span></a>
  </nav>
  <div class="lang-switch"><a href="#" data-lang="zh">中文</a><a href="#" data-lang="en">EN</a></div>
</div></header>

<div class="wrap">
  <div class="hero">
    <div class="side">
      <img class="avatar" src="assets/avatar.jpg" alt="avatar">
      <h1 class="name">{name}<br>{name_en}</h1>
      <p class="role-line"><span class="zh">{title}</span><span class="en">{title_en}</span></p>
      <div class="affil"><span class="zh">{affil}</span><span class="en">{affil_en}</span></div>
      <a class="email-btn" href="mailto:{email}">{email}</a>
    </div>
    <div class="intro" id="about">
      <section>
        <h2><span class="zh">关于我</span><span class="en">About</span></h2>
        <span class="zh">{bio_zh}</span><span class="en">{bio_en}</span>
      </section>
    </div>
  </div>

  <section id="publications">
    <h2><span class="zh">代表论文</span><span class="en">Selected Publications</span>
        <small><span class="zh">完整列表见下</span><span class="en">full list below</span></small></h2>
    {reps}
    <h2 style="margin-top:26px"><span class="zh">全部论文</span><span class="en">All Publications</span></h2>
    {pubs}
  </section>

  <section id="tools">
    <h2><span class="zh">工具与资源</span><span class="en">Tools &amp; Resources</span></h2>
    <div style="font-size:14.5px"><span class="zh">{tool_zh}</span><span class="en">{tool_en}</span></div>
    {tools}
  </section>
</div>

<footer>
  <div>© 2026 {name} · {name_en} · <span class="zh">本站托管于 GitHub Pages</span><span class="en">Hosted on GitHub Pages</span></div>
</footer>

<script>
(function () {{
  var root = document.documentElement;
  var links = [].slice.call(document.querySelectorAll('.lang-switch a'));
  function apply(l) {{
    root.classList.toggle('en', l === 'en');
    links.forEach(function (a) {{
      a.classList.toggle('active', a.getAttribute('data-lang') === l);
    }});
  }}
  var param = new URLSearchParams(location.search).get('lang');
  var l = param || (typeof localStorage !== 'undefined' && localStorage.getItem('lang')) ||
          (navigator.language && navigator.language.slice(0, 2).toLowerCase() === 'zh' ? 'zh' : 'en');
  apply(l);
  links.forEach(function (a) {{
    a.addEventListener('click', function (e) {{
      e.preventDefault();
      var l2 = a.getAttribute('data-lang');
      apply(l2);
      try {{ localStorage.setItem('lang', l2); }} catch (err) {{}}
      history.replaceState(null, '', location.pathname + location.search.replace(/[?&]lang=[a-z]+/, ''));
    }});
  }});
}})();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()

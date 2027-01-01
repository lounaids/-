#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《同舟》项目书 Markdown -> 印刷级 HTML（供 Edge/Chrome 打印为 PDF）"""
import re, sys, html, io, os

SRC = 'C:/Users/17301/game-design/tongzhou\《同舟》项目书.md'
DST = r"C:\Users\17301\game-design\tongzhou\_print\_项目书.html"

def inline(s):
    # 先转义，再放行行内标记
    s = html.escape(s, quote=False)
    s = re.sub(r'`([^`]+)`', r'<code>\1</code>', s)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\*\w])\*([^*\n]+)\*(?!\*)', r'<em>\1</em>', s)
    return s

def slug(t, i):
    return "h%d" % i

lines = open(SRC, encoding="utf-8").read().split("\n")
out, toc = [], []
i, n = 0, len(lines)
hid = 0

def flush_para(buf):
    if buf:
        out.append("<p>" + inline(" ".join(buf)) + "</p>")
        buf.clear()

para = []
while i < n:
    ln = lines[i]
    s = ln.rstrip()

    # 代码块
    if s.startswith("```"):
        flush_para(para)
        i += 1
        code = []
        while i < n and not lines[i].rstrip().startswith("```"):
            code.append(lines[i])
            i += 1
        i += 1
        out.append("<pre>" + html.escape("\n".join(code)) + "</pre>")
        continue

    # 分隔线
    if re.match(r'^-{3,}\s*$', s):
        flush_para(para); out.append('<hr>'); i += 1; continue

    # 标题
    m = re.match(r'^(#{1,6})\s+(.*)$', s)
    if m:
        flush_para(para)
        lv = len(m.group(1)); txt = m.group(2).strip()
        hid += 1
        aid = slug(txt, hid)
        cls = ""
        if lv == 1 and txt.startswith("《同舟》"):
            cls = ' class="doctitle"'
        out.append('<h%d id="%s"%s>%s</h%d>' % (lv, aid, cls, inline(txt), lv))
        if lv <= 2:
            toc.append((lv, txt, aid))
        i += 1; continue

    # 表格
    if s.startswith("|") and i + 1 < n and re.match(r'^\|[\s:|-]+\|?\s*$', lines[i+1]):
        flush_para(para)
        hdr = [c.strip() for c in s.strip().strip("|").split("|")]
        i += 2
        rows = []
        while i < n and lines[i].strip().startswith("|"):
            rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
            i += 1
        c=[]
        if len(rows) <= 8: c.append("keep")
        if len(hdr) == 2: c.append("two")
        cls = (' class="%s"' % " ".join(c)) if c else ''
        t = ['<table%s>' % cls, "<thead><tr>"]
        for c in hdr:
            t.append("<th>%s</th>" % inline(c))
        t.append("</tr></thead><tbody>")
        for r in rows:
            t.append("<tr>")
            for c in r:
                t.append("<td>%s</td>" % inline(c))
            t.append("</tr>")
        t.append("</tbody></table>")
        out.append("".join(t))
        continue

    # 引用块（可跨行）
    if s.startswith(">"):
        flush_para(para)
        q = []
        while i < n and lines[i].strip().startswith(">"):
            q.append(re.sub(r'^\s*>\s?', '', lines[i]))
            i += 1
        out.append("<blockquote>" + "<br>".join(inline(x) for x in q) + "</blockquote>")
        continue

    # 列表
    if re.match(r'^\s*[-*]\s+', s):
        flush_para(para)
        items = []
        while i < n and re.match(r'^\s*[-*]\s+', lines[i]):
            items.append(re.sub(r'^\s*[-*]\s+', '', lines[i]))
            i += 1
        out.append("<ul>" + "".join("<li>%s</li>" % inline(x) for x in items) + "</ul>")
        continue

    if re.match(r'^\s*\d+\.\s+', s):
        flush_para(para)
        items = []
        while i < n and re.match(r'^\s*\d+\.\s+', lines[i]):
            items.append(re.sub(r'^\s*\d+\.\s+', '', lines[i]))
            i += 1
        out.append("<ol>" + "".join("<li>%s</li>" % inline(x) for x in items) + "</ol>")
        continue

    if not s.strip():
        flush_para(para); i += 1; continue

    para.append(s.strip())
    i += 1

flush_para(para)

# ---------------- 封面 + 目录 ----------------
cover = """
<div class="cover">
  <div class="cover-kicker">游戏项目书</div>
  <h1 class="cover-title">同&nbsp;&nbsp;舟</h1>
  <div class="cover-sub">你看见的数字是假的</div>
  <div class="cover-rule"></div>
  <table class="cover-meta">
    <tr><td>项目名称</td><td>同舟</td></tr>
    <tr><td>游戏类型</td><td>文字 RPG + 资源管理 + 多结局叙事</td></tr>
    <tr><td>目标平台</td><td>Web（单文件 HTML，双击即玩，断网可运行）</td></tr>
    <tr><td>单局时长</td><td>3.5–4.5 小时（参赛切片 40 分钟）</td></tr>
    <tr><td>核心主题</td><td>资源极度匮乏时，"保全多数"能否正当化"放弃少数"</td></tr>
    <tr><td>文档版本</td><td>v1.0</td></tr>
  </table>
  <div class="cover-quote">
    「三十七年前，海来了。二十三年前，海走了。<br>
    一艘船来不及走，搁浅在原来的海床上。」
  </div>
</div>
"""

toc_html = ['<div class="toc"><div class="toc-title">目录</div>']
for lv, txt, aid in toc:
    if txt.startswith("《同舟》"):
        continue
    toc_html.append('<div class="toc-l%d"><a href="#%s">%s</a></div>' % (lv, aid, html.escape(txt)))
toc_html.append("</div>")

CSS = """
@page { size: A4; margin: 20mm 17mm 18mm 17mm; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body{
  font-family: "Source Han Serif SC","Songti SC",SimSun,"宋体",serif;
  font-size: 10.2pt; line-height: 1.72; color:#1a1a1a; margin:0;
}
h1,h2,h3,h4{ font-family:"Microsoft YaHei","PingFang SC","Heiti SC",sans-serif;
  font-weight:700; color:#111; page-break-after:avoid; }
h1{ font-size:19pt; margin:0 0 9mm 0; padding-bottom:3mm;
    border-bottom:2.5pt solid #8C3A2B; page-break-before:always; }
h1.doctitle{ page-break-before:avoid !important; }
/* 封面内的标题绝不能触发分页 */
.cover, .cover *{ page-break-before:avoid !important; page-break-inside:avoid !important; }
h2{ font-size:13.5pt; margin:7.5mm 0 3mm 0; padding-left:3mm;
    border-left:3.5pt solid #E8B84B; }
h3{ font-size:11.5pt; margin:6mm 0 2mm 0; color:#333; }
h4{ font-size:10.5pt; margin:4mm 0 1.5mm 0; color:#444; }
p{ margin:0 0 2.2mm 0; text-align:justify; orphans:3; widows:3; }
strong{ font-weight:700; }
em{ font-style:normal; color:#8C3A2B; }
code{ font-family:Consolas,"Courier New",monospace; font-size:9pt;
      background:#f2f0ec; padding:0.4mm 1.2mm; border-radius:1mm; color:#5a3c2e; }
pre{ font-family:Consolas,"Courier New",monospace; font-size:8.5pt;
     background:#f6f4f0; border-left:3pt solid #d8d0c4; padding:3mm 4mm;
     line-height:1.55; page-break-inside:avoid; overflow:hidden; white-space:pre-wrap; }
blockquote{ margin:3mm 0 3mm 0; padding:2.5mm 4mm; background:#f7f5f1;
    border-left:3pt solid #8C3A2B; color:#333; font-size:10pt; page-break-inside:avoid; }
table{ width:100%; border-collapse:collapse; margin:2.5mm 0 4mm 0;
       font-size:9pt; page-break-inside:auto; }
table.keep{ page-break-inside:avoid; }
table.two td:first-child{ width:30%; min-width:24mm; }
table.two th:first-child{ width:30%; }
thead{ background:#EAE4D9; }
th{ border:0.6pt solid #b8ae9e; padding:1.8mm 2mm; text-align:left;
    font-family:"Microsoft YaHei",sans-serif; font-weight:700; font-size:9pt; }
td{ border:0.6pt solid #cfc7b8; padding:1.6mm 2mm; vertical-align:top; }
tr{ page-break-inside:avoid; }
hr{ border:0; border-top:0.8pt solid #d8d0c4; margin:6mm 0; }
ul,ol{ margin:0 0 2.6mm 0; padding-left:6mm; page-break-inside:avoid; }
li{ margin:0 0 1.2mm 0; page-break-inside:avoid; }
blockquote{ page-break-inside:avoid; }
pre{ page-break-inside:avoid; }
a{ color:#1a1a1a; text-decoration:none; }

/* 封面 */
.cover{ page-break-after:always; padding-top:62mm; }
.cover-kicker{ font-family:"Microsoft YaHei",sans-serif; font-size:9pt;
    letter-spacing:6pt; color:#8C3A2B; margin-bottom:10mm; }
.cover-title{ display:block; font-family:"Source Han Serif SC",SimSun,serif; font-size:52pt;
    letter-spacing:6pt; border:0 !important; margin:0 0 6mm 0; padding:0;
    font-weight:400; page-break-before:avoid !important; }
.cover-sub{ font-size:13pt; color:#666; letter-spacing:2pt; margin-bottom:14mm; }
.cover-rule{ width:38mm; height:2.5pt; background:#E8B84B; margin-bottom:12mm; }
.cover-meta{ width:100%; font-size:9.5pt; border:0; }
.cover-meta td{ border:0; border-bottom:0.5pt solid #e2ddd4; padding:2.2mm 0; }
.cover-meta td:first-child{ width:30mm; color:#888; font-family:"Microsoft YaHei",sans-serif; }
.cover-quote{ margin-top:16mm; font-size:10pt; color:#777; line-height:2;
    border-left:2pt solid #E8B84B; padding-left:5mm; }

/* 目录 */
.toc{ page-break-after:always; column-count:2; column-gap:11mm; }
.toc-title{ column-span:all; }
.toc-title{ font-family:"Microsoft YaHei",sans-serif; font-size:16pt;
    font-weight:700; margin-bottom:8mm; padding-bottom:3mm;
    border-bottom:2.5pt solid #8C3A2B; }
.toc-l1{ font-family:"Microsoft YaHei",sans-serif; font-size:9.6pt;
    font-weight:700; margin:3.4mm 0 1.4mm 0; break-after:avoid; }
.toc-l2{ font-size:8.4pt; color:#555; margin:0.7mm 0 0.7mm 5mm; line-height:1.45; }
.toc-title{ margin-bottom:6mm; }
"""

HTML = """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<title>《同舟》游戏项目书</title><style>%s</style></head><body>
%s
%s
%s
</body></html>""" % (CSS, cover, "".join(toc_html), "\n".join(out))

os.makedirs(os.path.dirname(DST), exist_ok=True)
open(DST, "w", encoding="utf-8").write(HTML)
print("HTML ->", DST)
print("大小 %.1f KB" % (len(HTML)/1024))
print("标题数", len(toc), "| 表格数", HTML.count("<table>"), "| 代码块", HTML.count("<pre>"))

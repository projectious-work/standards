# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The look of the page: one style sheet, light, dark, narrow, and in print."""

STYLE = """\
:root{color-scheme:light dark;--bg:light-dark(#fff,#101716);--ink:light-dark(#17211f,#e8efed);
--soft:light-dark(#52605d,#a9b8b4);--line:light-dark(#cbd5d2,#3b4a47);
--band:light-dark(#123c3a,#0c2b29);--on:#fff;--link:light-dark(#0b655d,#7ccfc4);
--act:light-dark(#ffe9a8,#4a3a0a);--act-ink:light-dark(#17211f,#fff4d1);
--group:light-dark(#dfe9e6,#24403c);--panel:light-dark(#f2f6f5,#1a2422);
--high:light-dark(#a3232b,#ff9ba1);--medium:light-dark(#855300,#f0bd62);
--low:light-dark(#3d5a6c,#a9c6d8);--del:light-dark(#fbe3e4,#4a2024);
--ins:light-dark(#dcf2e4,#17402a);--mono:ui-monospace,Menlo,Consolas,monospace}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
html{scroll-padding-top:20px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 system-ui,sans-serif;
overflow-wrap:break-word}
.wrap{max-width:1160px;margin:0 auto;padding:0 20px}
header{background:var(--band);color:var(--on);padding:36px 0 26px}
h1,h2,h3{font-family:Charter,"Bitstream Charter","Sitka Text",Cambria,Georgia,serif;
line-height:1.15;text-wrap:balance}
h1{font-size:clamp(30px,5vw,50px);margin:4px 0 26px;max-width:18em}
h2{font-size:34px;margin:0 0 20px}
h3{font-size:25px;margin:40px 0 10px}
h4{font-size:19px;line-height:1.35;margin:28px 0 6px}
h5{font-size:17px;margin:24px 0 4px}
h6{font-size:16px;margin:20px 0 4px}
.kind{margin:0;opacity:.85}
.glance{list-style:none;margin:0;padding:18px 0 0;border-top:1px solid #ffffff55;
display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px 28px;font-size:15px;
line-height:1.45}
.glance li{margin:0}
.glance a{color:inherit;text-decoration:none}
.glance a:hover{text-decoration:underline}
.glance b{font-size:32px;line-height:1.2;margin-right:3px;font-variant-numeric:tabular-nums}
nav{padding:20px 0;border-bottom:1px solid var(--line);font-size:15px}
nav ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:4px 20px}
nav a{display:inline-block;padding:5px 0;color:var(--ink)}
main{padding:26px 0 80px}
section{padding:0 0 26px;margin:0 0 50px;border-bottom:1px solid var(--line)}
main p,main li{max-width:34em}
p,ul,ol{margin:6px 0 12px}
ul,ol{padding-left:1.3em}
li{margin:5px 0}
blockquote{margin:12px 0;padding-left:16px;border-left:3px solid var(--line)}
a{color:var(--link);text-underline-offset:3px}
.unseen{position:absolute;width:1px;height:1px;margin:0;overflow:hidden;clip-path:inset(50%)}
.note,.alt,.tag,figcaption{color:var(--soft);font-size:15px}
.tag{display:block;font-weight:400}
.lead p{font-size:21px;line-height:1.5}
code,pre,.id{font-family:var(--mono);font-size:.86em}
code{overflow-wrap:anywhere}
.raw{white-space:pre-wrap}
.id{white-space:nowrap}
.act{background:var(--act);color:var(--act-ink);padding:22px 26px 12px;margin:36px 0;
border-radius:4px}
.act h3{margin:0 0 8px}
.act a,.act .tag,.act thead th{color:inherit}
.act th,.act td{border-color:color-mix(in srgb,var(--act-ink) 22%,transparent)}
.act .g th{color:inherit;background:color-mix(in srgb,var(--act-ink) 10%,transparent)}
.act .ref{color:inherit;opacity:.85}
.level{font-weight:700;white-space:nowrap}
.high{color:var(--high)}.medium{color:var(--medium)}.low{color:var(--low)}
del{background:var(--del)}
ins{background:var(--ins);text-decoration-thickness:2px}
.scroll,pre{overflow-x:auto;max-width:100%}
table{border-collapse:collapse;font-size:16px;line-height:1.5;width:100%;margin:8px 0 14px;
table-layout:fixed}
.free{table-layout:auto}
th,td{text-align:left;vertical-align:top;padding:9px 18px 9px 0;
border-bottom:1px solid var(--line)}
thead th{font-size:15px;color:var(--soft);font-weight:600;border-bottom:0}
tbody th{font-weight:500}
td p,td ul,td ol{margin:0 0 6px}
td:last-child:nth-child(2){padding-right:clamp(0px,14vw,205px)}
.pair td:last-child:nth-child(2){padding-right:clamp(0px,5vw,72px)}
td .ref,.versions th .ref{display:block;margin:0}
.g th{padding:9px 14px;font-size:17px;font-weight:700;background:var(--group);border:0}
.ref{font-weight:400;font-size:15px;color:var(--soft);margin-left:6px}
tbody+tbody::before{content:"";display:block;height:20px}
table:has(.g) :is(th,td):first-child{padding-left:14px}
.compare th:first-child,.pair th:first-child{width:28%}
.promises th:nth-child(2){width:25%}
.promises tbody th,.open tbody th,.proof tbody th{font-weight:400}
.req th:first-child,.short th:first-child,.diff th:first-child{width:104px}
.req th:nth-child(3){width:20%}
.risks th:first-child{width:110px}
.risks th:nth-child(4),.open th:nth-child(4){width:19%}
.open th:first-child{width:42%}
.versions th:first-child{width:21%}
.versions th:nth-child(3){width:21%}
.versions th:nth-child(4){width:24%}
.proof th:first-child{width:44%}
.proof th:nth-child(2){width:18%}
.g th:first-child{width:auto}
details{border:1px solid var(--line);border-radius:4px;margin:14px 0}
summary{cursor:pointer;padding:12px 16px;font-weight:600}
details[open]>summary{border-bottom:1px solid var(--line)}
details>div{padding:4px 16px 12px}
figure{margin:18px 0}
.pic{display:block;background:#fff;border:1px solid var(--line);border-radius:4px;
padding:14px;text-align:center}
img{max-width:100%;max-height:760px;height:auto;vertical-align:middle}
.pics{display:grid;gap:0 20px}
.pics .pic{display:flex;align-items:center;justify-content:center;min-height:120px}
.pics img{max-height:380px}
.pics figure{margin:12px 0 4px;display:grid;grid-template-rows:1fr auto}
pre{background:var(--panel);padding:14px;font-size:13px;line-height:1.5}
:focus-visible{outline:3px solid var(--link);outline-offset:3px}
header :focus-visible{outline-color:#fff}
tr:target,tr:target a{background:var(--act);color:var(--act-ink)}
@media(min-width:800px){.pics{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}
@media(min-width:1100px){
.grid{display:grid;grid-template-columns:210px minmax(0,1fr);gap:0 56px}
nav{border:0;padding:34px 0}
nav ul{display:block;position:sticky;top:24px}
main{padding-top:34px}}
@media(max-width:760px){.glance{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:640px){
.act{padding:16px 16px 6px}
h2{font-size:29px}
table,tbody,tr,th,td{display:block;width:auto!important}
thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
tr{padding:12px 0;border-bottom:1px solid var(--line)}
tr.g{border:0;padding:0}
tr.g>th{padding:9px 14px!important}
.act tr{border-color:color-mix(in srgb,var(--act-ink) 22%,transparent)}
th,td{border:0!important;padding:0 0 3px!important}
td::before{content:attr(data-l) ": ";color:var(--soft);font-size:14px}
.act td::before{color:inherit;opacity:.85}
td:empty{display:none}
td:has(>:is(p,ul,ol,div,pre))::before{display:block}}
@media print{
:root{color-scheme:light}
header{background:none;color:#000}
nav{display:none}
section{break-before:page}
figure,tr,.act{break-inside:avoid}
pre{white-space:pre-wrap;overflow-wrap:anywhere}
details::details-content{content-visibility:visible;block-size:auto}}
"""

# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The arrangement of the page. Colors, typefaces, and corners come from the theme."""

STYLE = """
*{box-sizing:border-box;min-width:0;margin:0}
html{scroll-padding-top:24px}
body{background:var(--ground);color:var(--ink);font:17px/1.6 var(--font-body);overflow-wrap:break-word}
.page{max-width:1180px;margin:auto;padding:44px 28px 80px}
h1,h2,h3,h4,h5,h6{font-family:var(--font-heading);font-weight:var(--heading-weight);color:var(--heading);line-height:1.2;text-wrap:balance}
h1{font-size:clamp(30px,4.4vw,42px);line-height:1.12;letter-spacing:-.5px;max-width:20em;margin:10px 0 16px}
h2{font-size:27px;margin-bottom:16px}h3{font-size:20px;margin:34px 0 10px}h4{font-size:17px;margin:24px 0 8px}h5,h6{font-size:16px;margin:18px 0 6px}
header h2{margin-top:30px}
p,li,figcaption,footer,.decisions li>div{max-width:33.5em}p{margin:0 0 12px}ul,ol{padding-left:1.3em;margin:0 0 14px}
a{color:var(--link);text-underline-offset:3px}
code,pre{font-family:var(--font-code);font-size:.86em}
strong,b{font-weight:600}
.logo{height:40px;width:auto;margin-bottom:18px}.logo.dark{display:none}
@media(prefers-color-scheme:dark){.logo.light{display:none}.logo.dark{display:block}}
.note,.tag{font-size:14px;color:var(--soft);font-weight:600}
.lead{font-size:20px;line-height:1.5}
.ref{font-size:.82em;color:var(--soft);font-weight:400}
.figures{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin:26px 0 0;padding:0;list-style:none}
.figures li{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:18px 20px}
.figures b{display:block;font:var(--heading-weight) 30px/1.15 var(--font-heading);color:var(--heading)}
.figures span{color:var(--soft);font-size:15px;line-height:1.35;display:block}
.grid{display:grid;gap:0 56px;margin-top:56px}
nav{font-size:15px;margin-bottom:44px}
nav>div{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px 22px;border-block:1px solid var(--line);padding:18px 0}
nav b{display:block;color:var(--heading);font:var(--heading-weight) 15px var(--font-heading);margin-bottom:6px}
nav ul{list-style:none;padding:0;margin:0}
nav a{display:block;line-height:1.35;padding:5px 0;color:var(--soft);text-decoration:none}
nav a:hover{color:var(--link);text-decoration:underline}
section{margin-bottom:64px}
.num{font:500 13px/1 var(--font-code);background:var(--accent-soft);color:var(--on-accent-soft);padding:6px 9px;border-radius:min(var(--radius),7px);margin-right:6px;vertical-align:4px}
.intro{color:var(--soft)}
.area{border-top:2px solid var(--heading);padding-top:14px;margin:0 0 36px}.area h2{font-size:23px;margin:0 0 4px}.area p{color:var(--soft)}
h3.of{background:var(--accent-soft);color:var(--on-accent-soft);padding:9px 14px;border-radius:min(var(--radius),7px);font-size:17px}
.of .ref{color:inherit}
.scroll{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);overflow-x:auto;margin:0 0 16px;max-width:835px}
.scroll:has(>.short){max-width:695px}.scroll:has(>:is(.free,.network,.costs)){max-width:100%}
.free td{max-width:33.5em}
table{border-collapse:collapse;width:100%;font-size:16px;line-height:1.5;table-layout:fixed}
table.free,table.network,table.costs{table-layout:auto}
th,td{text-align:left;vertical-align:top;padding:12px 18px;border-top:1px solid var(--line)}
thead th{background:var(--ground);border:0;font-size:14px;color:var(--soft);font-weight:600}
tbody th{font-weight:600;color:var(--heading)}
tr.g th{background:var(--accent-soft);color:var(--on-accent-soft)}.g .ref{color:inherit}
td p,td ul,td ol,th p{margin:0 0 6px}td .scroll{margin:8px 0}
td .tag,th .tag{display:block}
.compare th:first-child{width:28%}
.pair th:first-child{width:30%}
.promises th:nth-child(2){width:28%}
.risks th:nth-child(2){width:128px}.risks th:nth-child(4),.open th:nth-child(4){width:20%}
.open th:first-child{width:50%}
.states th:nth-child(2){width:150px}
.answers th:first-child{width:42%}.answers th:nth-child(3){width:24%}
.req th:first-child,.short th:first-child,.diff th:first-child{width:112px}
.req th:nth-child(3){width:23%}
.proof th:first-child{width:46%}.proof th:nth-child(2){width:18%}
.promises tbody th,.open tbody th,.proof tbody th,.risks tbody th{font-weight:400;color:inherit}
.id{white-space:nowrap}
.badge{display:inline-block;font:600 13px/1 var(--font-body);padding:5px 9px;border-radius:min(var(--radius),6px);white-space:nowrap;border:1px solid transparent}
.badge.plain{background:var(--ground);color:var(--soft);border-color:var(--line)}
.badge.good{background:var(--good-soft);color:var(--good)}.badge.warn{background:var(--warn-soft);color:var(--warn)}
.badge.bad{background:var(--bad-soft);color:var(--bad)}.badge.new{background:var(--accent-soft);color:var(--on-accent-soft)}
del{background:var(--bad-soft);color:var(--bad)}ins{background:var(--good-soft);color:var(--good);text-decoration-thickness:2px}
figure{margin:0 0 14px}figcaption,.alt{color:var(--soft);font-size:15px;margin-top:8px}
.pic{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);overflow:hidden}
.pic img{display:block;max-width:100%;height:auto;margin:auto;background:var(--paper)}
.pair-of{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:18px}.pair-of b{display:block;margin-bottom:8px}
.view-title{font-weight:600;color:var(--heading);margin:0 0 8px}
.unchosen{border-left:4px solid var(--line);padding-left:18px}
.options{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:18px;margin-bottom:16px}
.option{display:grid;grid-template-rows:subgrid;grid-row:span 5;gap:14px;align-content:start;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:20px 22px}
.option.chosen{border:2px solid var(--accent)}
.option :is(h3,h4){font-size:20px;margin:8px 0 0}.option p{margin:0}
.option ul{list-style:none;padding:0;margin:0;font-size:16px;line-height:1.45}.option li{padding:6px 0 6px 20px;position:relative}
.option li::before{position:absolute;left:0;font-weight:700}.for li::before{content:"+";color:var(--good)}.against li::before{content:"\\2212";color:var(--bad)}
.option div>b{display:block;border-bottom:1px solid var(--line);padding-bottom:6px;font-size:14px;color:var(--soft)}
.option dl{border-top:1px solid var(--line);padding-top:12px;font-size:15px}.option dl div{display:flex;justify-content:space-between;gap:10px}
dt{color:var(--soft)}dd{margin:0;font-weight:600;text-align:right}
.time{list-style:none;padding:0}
.time li{display:grid;grid-template-columns:120px minmax(0,1fr);gap:0 44px;max-width:none;position:relative;padding-bottom:22px}
.time .when{text-align:right;color:var(--soft);font-size:15px}
.time b{font-size:18px;color:var(--heading)}.time p{margin:0}
.time li::before{content:"";position:absolute;left:134px;top:5px;width:15px;height:15px;border-radius:50%;border:3px solid var(--accent);background:var(--ground)}
.time li:not(:last-child)::after{content:"";position:absolute;left:141px;top:23px;bottom:-3px;width:2px;background:var(--line)}
.decide{background:var(--accent-soft);color:var(--on-accent-soft);border-radius:var(--radius);padding:26px 28px}
.decide :is(h2,h3,a,.ref,.tag){color:inherit}.decide .num{background:var(--ground);color:var(--ink)}.decide h3.of{padding:0}
.decisions{list-style:none;padding:0;margin:0;counter-reset:d}
.decisions li{counter-increment:d;display:grid;grid-template-columns:34px minmax(0,1fr);max-width:none;padding:14px 0;border-top:1px solid color-mix(in srgb,currentColor 25%,transparent)}
.decisions li::before{content:counter(d);font:var(--heading-weight) 20px/1.3 var(--font-heading)}
.canvas{overflow-x:auto;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:16px}
.drawing{display:block;margin:auto;max-width:100%;min-width:760px;height:auto;font:14px system-ui,sans-serif}.drawing.wide{max-width:none}
.drawing text{fill:var(--ink)}.nn{font-size:16px;font-weight:700}.ny{font-style:italic}
.node>:first-child{fill:var(--ground);stroke:var(--soft);stroke-width:1.5}
.node.main>:first-child{fill:var(--code-ground);stroke:var(--accent)}.drawing .node.main text{fill:var(--code-ink)}
.node:not(.person)>rect:first-child{rx:min(var(--radius),6px)}.tab{rx:min(var(--radius),4px)}.zone{rx:min(var(--radius),8px)}
.node.outside>:first-child{stroke-dasharray:6 4}
.node.new>:first-child{fill:var(--accent-soft);stroke:var(--accent);stroke-width:3}.drawing .node.new text{fill:var(--on-accent-soft)}
.node.main.new>:first-child{fill:var(--code-ground)}.drawing .node.main.new text{fill:var(--code-ink)}
.tab{fill:var(--accent)}.drawing .node.new.new .tt.tt{fill:var(--ground);font-size:13px;font-weight:700}
.edge{fill:none;stroke:var(--soft);stroke-width:1.7}.edge.new{stroke:var(--accent);stroke-width:3}.edge.reply{stroke-dasharray:6 4}
.head{fill:var(--soft)}.head.new{fill:var(--accent)}
.el,.zt{paint-order:stroke;stroke:var(--surface);stroke-width:5px}.zt{font-weight:700}
:is(del,ins) a{color:inherit}.plain-type{display:none;font-family:system-ui,sans-serif}
.zone{fill:var(--accent-soft);fill-opacity:.35;stroke:var(--soft)}.zone.border{stroke:var(--accent);stroke-width:2;stroke-dasharray:8 5}
.lane{stroke:var(--line);stroke-width:2}
pre{background:var(--code-ground);color:var(--code-ink);border-radius:var(--radius);padding:16px;line-height:1.5;overflow-x:auto;max-width:100%;margin:0 0 14px}
code.raw{white-space:pre-wrap}
blockquote{border-left:4px solid var(--line);padding-left:18px;margin:0 0 14px}
details{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);margin:0 0 14px}
summary{cursor:pointer;padding:13px 18px;font-weight:600}details[open]>summary{border-bottom:1px solid var(--line)}
details>div{padding:16px 18px 4px}details>div>:first-child{margin-top:0}
.bound{border:2px solid var(--heading);border-radius:var(--radius);margin-bottom:40px}
.edge-of{background:var(--heading);color:var(--ground);padding:14px 24px;margin:0;max-width:none}.edge-of b{font:var(--heading-weight) 19px var(--font-heading)}.edge-of .ref{color:inherit}
.inside{padding:24px}
footer{border-top:1px solid var(--line);margin-top:40px;padding-top:14px;font-size:14px;color:var(--soft);overflow-wrap:anywhere}
:focus-visible{outline:3px solid var(--link);outline-offset:3px}
tr:target{outline:3px solid var(--accent);outline-offset:-3px}
@media(min-width:1080px){.grid{grid-template-columns:minmax(0,1fr) 190px}nav{order:2;margin:0}
nav>div{display:block;border:0;padding:0;position:sticky;top:24px;max-height:calc(100vh - 48px);overflow-y:auto}
nav>div>div{margin-bottom:18px}nav a{border-left:2px solid var(--line);padding:3px 0 3px 14px}}
@media(max-width:820px){.options{grid-template-columns:minmax(0,1fr)}.option{display:block}.option>*+*{margin-top:14px}}
@media(max-width:639.98px){.page{padding:26px 16px 60px}nav>div{grid-template-columns:1fr 1fr}nav a{padding:6px 0}
.pair-of{grid-template-columns:minmax(0,1fr)}.inside,.decide{padding:18px 16px}
.time li{display:block;padding-left:30px}.time li::before{left:0}.time li:not(:last-child)::after{left:7px}.time .when{text-align:left}
table,tbody,tr,th,td{display:block;width:auto!important}
thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
tr{padding:12px 16px;border-top:1px solid var(--line)}tbody tr:first-child{border-top:0}
th,td{border:0;padding:2px 0;max-width:33em}td::before{content:attr(data-l) ": ";color:var(--soft);font-size:14px}
td:empty{display:none}td:has(>:is(p,ul,ol,div,pre))::before{display:block}}
@media print{:root{color-scheme:light}nav{display:none}.page{max-width:none;padding:0}
figure,tr,.option,.decisions li,.time li{break-inside:avoid}pre{white-space:pre-wrap;overflow-wrap:anywhere}
.drawing,.drawing.wide{min-width:0;max-width:100%}.logo.light{display:block}.logo.dark{display:none}
details::details-content{content-visibility:visible;block-size:auto}}
"""

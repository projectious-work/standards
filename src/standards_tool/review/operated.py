# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The parts that the reader operates, and the text with their choices."""
import html, json, re

from ..foundation import tables
from ..specs import (
    OPERATED, TASK_COLUMNS, board_place, example_text, number_text, switches_in,
)
from ..theme import style_hash
from .look import embedded_image
from .writer import escaped, escaped_lines

FRAME_NOTICE = (
    "The prototype runs in a sealed frame: it can neither read nor change this page, and the "
    "browser stops it from loading or sending files. Some browsers still let it contact an "
    "address, so a reviewer has to read its program first. It explains the contract; where they "
    "differ, the contract applies.")
NO_SCRIPT = ("This is the proposal. To change it, open the page where scripts may run, or write "
             "your changes in your own words.")
UNCHANGED = ("You changed nothing so far. If the proposal is fine, you need no text: just "
             "approve.")
CHANGED = ("You changed something. The contract does not say this yet: copy the text into your "
           "reply. The agent then adapts the contract, and you get a new page to approve.")
NOT_SAVED = "Nothing is saved or sent. When you close the page, your choices are gone."
COPY_REFUSED = ("The browser did not allow copying. The text is selected: copy it with the "
                "keyboard.")
# What the policy of a frame does not cover: WebRTC and the clipboard. It stands in the same
# script element as the program, whose functions exist before it runs: so it uses no name
# that a program can declare anew, and no property of document, which an element can hide.
FRAME_PREFIX = """\
for (const name of ["RTCPeerConnection", "webkitRTCPeerConnection", "mozRTCPeerConnection"]) \
delete window[name];
delete ({}).__proto__.__lookupGetter__("__proto__").call(document).__proto__.execCommand;
for (const n of [window.navigator, window.clientInformation]) if (n) delete n.__proto__.clipboard;
"""
# A browser also loads a script from an address if its announced hash is listed, and the
# program can read the hash. This second policy lists none and so allows no address.
NO_ADDRESS = "script-src 'unsafe-inline'; style-src 'unsafe-inline'"
COLUMN_MEANING = {"Now": "Part of this version", "Next": "Directly after it",
                  "Later": "Wanted, without a date", "Not": "Will not be done"}


def bare(markup):
    """The text of inline HTML."""
    return html.unescape(re.sub(r"<[^>]*>", "", markup))


def wrapped(page, v, body):
    return f'<div class="op" data-version="{page.position(v)}">{body}</div>'


def state_bar(part):
    return (f'<div class="state"><b data-count="{part}" role="status">As proposed</b>'
            f'<button type="button" data-js data-reset="{part}" disabled>Back to the proposal'
            '</button><a data-js href="#choices">Your choices as text</a></div>')


# Prototype

def prototype_entry(v):
    return next((e for e in v["views"] if e.get("kind") == "prototype" and e["program"]), None)


def frame_parts(entry):
    """(elements, style sheet, script) of the document in the frame."""
    texts = {f: entry["program"].get(entry.get(f), "") for f in ("file", "style", "script")}
    return texts["file"], texts["style"], FRAME_PREFIX + texts["script"]


def frame_document(page, entry):
    body, style, script = frame_parts(entry)
    sheet = f"<style>{style}</style>" if style else ""
    policy = "default-src 'none'; img-src data:; " + (
        f"style-src {style_hash(style)}; " if style else "") + \
        f"script-src {style_hash(script)}; form-action 'none'"
    return (f'<!doctype html><html lang="{html.escape(page.language)}"><meta charset="utf-8">'
            f'<meta http-equiv="Content-Security-Policy" content="{policy}">'
            f'<meta http-equiv="Content-Security-Policy" content="{NO_ADDRESS}">'
            '<meta name="viewport" content="width=device-width"><title>Prototype</title>'
            f"{sheet}<body>{body}<script>{script}</script>")


def prototype_html(page, v):
    """The still picture, the buttons, and the document that the script puts into a frame."""
    entry = prototype_entry(v)
    title, height = escaped(entry.get("title", "Prototype")), entry.get("height", 440)
    document = html.escape(frame_document(page, entry))
    alt = entry.get("alt", "")
    still = embedded_image(entry["picture"], alt) if entry["picture"] else \
        f'<p class="still">{escaped(alt)}</p>'   # possible in a frozen version only
    alone = "" if set(OPERATED[1:]) & set(v["parts"]) else \
        f'<p class="no-js">{NO_SCRIPT}</p>'
    return wrapped(page, v, (
        f'<div class="stage" data-frame="{document}" data-height="{height}" '
        f'data-title="Prototype: {title}"><div class="top"><b{page.lang(v)}>{title}</b>'
        '<div class="acts" data-js><button type="button" class="main" data-start-frame>Start'
        '</button><button type="button" data-stop-frame disabled>Stop</button></div></div>'
        f'<div{page.lang(v)}>{still}</div></div>'
        f'<p class="alt"{page.lang(v)}>{escaped(entry.get("caption", ""))}</p>'
        f'<p class="alt">{FRAME_NOTICE}</p>{alone}'))


# Switches

def switch_side(page, v, side, switch):
    alt, path = dict(enumerate(switch["images"])).get(int(side == "on"), ("", ""))
    entry = next((e for e in v["views"] if e["file"] == path), None)
    if entry:
        page.seen[page.position(v)].add(path)
    if entry and entry["picture"]:
        shown = f"<div{page.lang(v, True)}>{embedded_image(entry['picture'], alt)}</div>"
    elif entry and entry["source"] is not None:
        shown = (f'<pre tabindex="0"{page.lang(v)} aria-label="{escaped(alt)}" role="group">'
                 f'{escaped_lines(entry["source"])}</pre>')
    else:   # possible in a frozen version only
        shown = f"<p>{escaped(alt)}</p>"
    chosen = " is" if (side == "on") == switch["on"] else ""
    return (f'<figure class="side{chosen}" data-side="{side}">{shown}<figcaption><b>'
            f'{side.capitalize()}</b> <span class="badge new">Start value</span></figcaption>'
            "</figure>")


def switch_card(page, v, switch, n):
    writer, place = page.writer(v), f"switch-{page.position(v)}-{n}"
    word = "on" if switch["on"] else "off"
    name, lang = writer.inline(switch["name"]), page.lang(v, True)
    return (
        f'<div class="switch"><div class="head-of"><div{lang}><{page.sub} id="{place}">{name}'
        f'</{page.sub}>{writer.markdown(switch["text"], 3)}</div>'
        f'<button type="button" class="toggle" data-js role="switch" '
        f'aria-checked="{"true" if switch["on"] else "false"}" '
        f'aria-labelledby="{place} {place}-state" data-key="{switch["key"]}" '
        f'data-name="{escaped(bare(name))}" data-start="{word}"><i></i>'
        f'<span id="{place}-state">Starts {word}</span></button>'
        f'<b class="now">Starts {word}</b></div>'
        f'<div class="sides">{switch_side(page, v, "off", switch)}'
        f'{switch_side(page, v, "on", switch)}</div>'
        f"<dl><dt>Proposed</dt><dd>Starts {word}</dd><dt>Removed</dt>"
        f'<dd{lang}>{writer.inline(switch["removed"])}</dd></dl></div>')


def switches_html(page, v, body):
    cards = "".join(switch_card(page, v, s, n) for n, s in enumerate(switches_in(body), 1))
    return wrapped(page, v, cards + state_bar("flags"))


# Texts and values

def start_texts(v):
    """{id: the proposal as text} of the values."""
    return {e["id"]: e["start"] if e["kind"] == "text" else number_text(e["start"])
            for e in v["tuned"]["value"]}


def value_field(page, v, value, n):
    place, start = f"value-{page.position(v)}-{n}", start_texts(v)[value["id"]]
    unit, name = value.get("unit", ""), escaped(value["name"])
    common = (f'id="{place}" data-js data-value="{value["id"]}" data-name="{name}" '
              f'data-start="{escaped(start)}" value="{escaped(start)}" autocomplete="off"')
    if value["kind"] == "text":
        control = f'<input type="text" {common} maxlength="{value["longest"]}">'
        limits, css = f'At most {value["longest"]} characters.', ' class="now"'
    else:
        least, most, step = (number_text(value[f]) for f in ("least", "most", "step"))
        control = (f'<input type="range" {common} min="{least}" max="{most}" step="{step}" '
                   f'data-unit="{escaped(unit)}">')
        limits, css = f"{least} to {most} {escaped(unit)}".rstrip(), ""
    hint = f'<span{page.lang(v)}>{escaped(value["hint"])}</span> ' if "hint" in value else ""
    return (f'<div class="field"><label for="{place}"{page.lang(v)}>{name}</label>'
            f'<output for="{place}"{css}>{escaped(f"{start} {unit}".rstrip(" "))}</output>'
            f'{control}<p class="hint">{hint}{limits}</p></div>')


def values_html(page, v):
    data, starts = v["tuned"], start_texts(v)
    fields = "".join(value_field(page, v, e, n) for n, e in enumerate(data["value"], 1))
    samples = "".join(
        f'<div class="sample"><b>{escaped(e["name"])}</b><p data-sample="{escaped(e["text"])}" '
        f'data-fill="{escaped(json.dumps(e.get("fill", {})))}">'
        f'{escaped(example_text(e["text"], starts, e.get("fill", {})))}</p></div>'
        for e in data["example"])
    return wrapped(page, v, f'<div class="tune"><div>{fields}</div>'
                   f'<div class="panel"{page.lang(v)}>{samples}</div></div>{state_bar("tuner")}')


# Order of work

def tasks_in(page, v, body):
    """The rows [task, why, column] of the board."""
    place = board_place(page.book, v["summary"]["sections"])
    found = tables(body)
    return [] if place is None or place >= len(found) else [c for _, c in found[place][2]]


def task_card(page, v, n, row):
    writer = page.writer(v)
    name = writer.inline(row[0])
    plain = escaped(bare(name))
    choices = "".join(f'<option{" selected" if c == row[2] else ""}>{c}</option>'
                      for c in TASK_COLUMNS)
    return (f'<li class="card" data-task="{n}" data-name="{plain}" data-start="{row[2]}">'
            f'<div{page.lang(v, True)}><b>{name}</b><p>{writer.inline(row[1])}</p></div>'
            f'<div class="acts" data-js><select aria-label="Column for: {plain}" '
            f'autocomplete="off">{choices}</select>'
            f'<button type="button" data-go="-1" aria-label="Up: {plain}">\u2191</button>'
            f'<button type="button" data-go="1" aria-label="Down: {plain}">\u2193</button>'
            "</div></li>")


def board_html(page, v, body):
    rows = list(enumerate(tasks_in(page, v, body), 1))
    columns = "".join(
        f'<div class="col" data-column="{c}"><{page.sub}>{c}</{page.sub}>'
        f"<p>{COLUMN_MEANING[c]}</p><ol>"
        f'{"".join(task_card(page, v, n, row) for n, row in rows if row[2] == c)}</ol></div>'
        for c in TASK_COLUMNS)
    lost = "".join("<li>" + ", ".join(map(page.writer(v).inline, row)) + "</li>"
                   for _, row in rows if row[2] not in TASK_COLUMNS)
    rest = f"<ul{page.lang(v, True)}>{lost}</ul>" if lost else ""   # frozen versions only
    return wrapped(page, v, f'<div class="board">{columns}</div>{rest}'
                   f'<p class="hint said" role="status"></p>{state_bar("priority")}')


# The choices as text

def proposal_text(page, v, bodies):
    """The block of a version with every choice as proposed."""
    writer = page.writer(v)
    lines = [f"My choices for {v['ref']}", f"Fingerprint: {v['digest']}", ""]
    if "flags" in bodies:
        lines += ["Switches", *(
            f"- {bare(writer.inline(s['name']))}: starts {'on' if s['on'] else 'off'} (as proposed)"
            for s in switches_in(bodies["flags"])), ""]
    if "tuner" in bodies:
        starts = start_texts(v)
        lines += ["Texts and values", *(
            f"- {e['name']}: {starts[e['id']]}{' ' + e['unit'] if 'unit' in e else ''} "
            "(as proposed)"
            for e in v["tuned"]["value"]), ""]
    if "priority" in bodies:
        rows = tasks_in(page, v, bodies["priority"])
        lines.append("Order of work (as proposed)")
        for column in TASK_COLUMNS:
            names = "; ".join(bare(writer.inline(r[0])) for r in rows if r[2] == column)
            lines.append(f"- {column}: {names or 'nothing'}")
        lines.append("")
    return "\n".join([*lines, "I keep the proposal. This text alone is no approval."])


def choices_html(page, blocks):
    """The end of the part decide. blocks: [(version, its text)]."""
    if not blocks:
        return ""
    heads = "".join(f'<i hidden data-head="{page.position(v)}" data-ref="{escaped(v["ref"])}" '
                    f'data-fingerprint="{v["digest"]}"></i>' for v, _ in blocks)
    text = "\n\n".join(text for _, text in blocks)
    return (f'<div class="choice" id="choices" data-unchanged="{UNCHANGED}" '
            f'data-changed="{CHANGED}" data-refused="{COPY_REFUSED}">{heads}'
            f'<h3>Your choices as text</h3><p id="choice-state" role="status">{UNCHANGED}</p>'
            f'<p class="no-js">{NO_SCRIPT}</p>'
            f'<textarea id="choice-text" readonly rows="{text.count(chr(10)) + 2}" '
            f'aria-label="Your choices as text">{escaped_lines(text)}</textarea>'
            '<div class="acts" data-js><button type="button" id="copy">Copy</button>'
            f'<span id="copied" role="status"></span></div><p>{NOT_SAVED}</p></div>')

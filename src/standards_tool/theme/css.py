# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""A theme as style sheet and logo. Every value was checked before."""
import base64, hashlib, html
from pathlib import PurePosixPath

from .values import brightness

FALLBACK = {"heading": "system-ui, sans-serif", "body": "system-ui, sans-serif",
            "code": "ui-monospace, Menlo, Consolas, monospace"}
SIGNS = {".svg": "svg+xml", ".png": "png"}


def embedded(data):
    return base64.b64encode(data).decode()


def style_hash(text):
    """The source of an inline block in a Content Security Policy."""
    return "'sha256-" + embedded(hashlib.sha256(text.encode()).digest()) + "'"


def theme_css(theme):
    """The style sheet that sets the roles as custom properties."""
    faces = "".join(
        f'@font-face{{font-family:"{f["family"]}";font-weight:{f["weight"]};'
        f'src:url(data:font/woff2;base64,{embedded(theme["files"][f["file"]])}) '
        'format("woff2")}\n' for f in theme.get("typeface", []))
    values = [f"--{role}:light-dark({light},{dark})"
              for role, (light, dark) in theme["color"].items()]
    values += [f"--font-{use}:" + ", ".join([*(f'"{n}"' for n in theme["font"][use]), rest])
               for use, rest in FALLBACK.items()]
    # Pictures keep a light ground, because many are drawn for one.
    values += [f"--paper:{max(theme['color']['surface'], key=brightness)}", f"--radius:{theme['radius']}",
               f"--heading-weight:{theme['font']['heading_weight']}"]
    if faces:   # the page has the same content with every theme; only this one shows it
        faces += ".plain-type.note{display:block}\n"
    return f"{faces}:root{{color-scheme:light dark;{';'.join(values)}}}\n"


def logo_html(theme):
    """The logo for a light and a dark page, or nothing."""
    logo = theme.get("logo")
    if not logo:
        return ""
    alt = html.escape(logo["alt"], quote=True)
    return "".join(
        f'<img class="logo {mode}" alt="{alt}" src="data:image/'
        f'{SIGNS[PurePosixPath(name).suffix]};base64,{embedded(theme["files"][name])}">'
        for name, mode in zip(logo["file"], ("light", "dark")))

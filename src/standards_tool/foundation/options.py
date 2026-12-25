# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Options with values, for the commands that take several."""
from .console import shown, usage_error


def parse_options(cmd, rest, valued, flags=(), repeated=()):
    """Split arguments into ({--option: value}, operands). A value is the
    next argument, whatever it looks like, or follows `=`. A flag has the
    value True; a repeated option has the list of its values."""
    opts, operands, i = {}, [], 0
    while i < len(rest):
        a = rest[i]
        if a.startswith("-") and a != "-":
            name, eq, value = a.partition("=")
            if name in flags and not eq and name not in opts:
                opts[name] = True
                i += 1
                continue
            if name not in (*valued, *repeated, *flags) or (name in flags and eq):
                usage_error(f"{cmd}: unknown option {shown(name)}")
            if name in opts and name not in repeated:
                usage_error(f"{cmd}: {name} given twice")
            if not eq:
                i += 1
                if i >= len(rest):
                    usage_error(f"{cmd}: {name} needs a value")
                value = rest[i]
            if name in repeated:
                opts.setdefault(name, []).append(value)
            else:
                opts[name] = value
        else:
            operands.append(a)
        i += 1
    return opts, operands

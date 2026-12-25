# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Options of the scaffolding commands."""

from ..foundation import shown, usage_error


def parse_options(cmd, rest, valued):
    """Split arguments into ({--option: value}, operands). A value is the
    next argument, whatever it looks like, or follows `=`."""
    opts, operands, i = {}, [], 0
    while i < len(rest):
        a = rest[i]
        if a.startswith("-") and a != "-":
            name, eq, value = a.partition("=")
            if name not in valued:
                usage_error(f"{cmd}: unknown option {shown(name)}")
            if name in opts:
                usage_error(f"{cmd}: {name} given twice")
            if not eq:
                i += 1
                if i >= len(rest):
                    usage_error(f"{cmd}: {name} needs a value")
                value = rest[i]
            opts[name] = value
        else:
            operands.append(a)
        i += 1
    return opts, operands

# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Writing files so that a failure changes nothing."""

from ..foundation import TEMPLATES, fail, read


class Journal:
    """Files created and replaced by a command, so that a failure leaves the
    tree as it was."""

    def __init__(self):
        self.created, self.saved, self.dirs = [], {}, []

    def put(self, path, data):
        if isinstance(data, str):
            data = data.encode("utf-8")
        missing = []
        d = path.parent
        while not d.exists():
            missing.append(d)
            d = d.parent
        path.parent.mkdir(parents=True, exist_ok=True)
        self.dirs += reversed(missing)
        if path.is_symlink():
            raise OSError(f"{path} is a symlink")
        if path.exists():
            self.saved.setdefault(path, path.read_bytes())
        else:
            self.created.append(path)
        path.write_bytes(data)

    def link(self, path, dest):
        d = path.parent
        missing = []
        while not d.exists():
            missing.append(d)
            d = d.parent
        path.parent.mkdir(parents=True, exist_ok=True)
        self.dirs += reversed(missing)
        path.symlink_to(dest)
        self.created.append(path)

    def rollback(self):
        for p in reversed(self.created):
            if p.is_symlink() or p.is_file():
                p.unlink()
        for p, data in self.saved.items():
            p.write_bytes(data)
        for d in reversed(self.dirs):
            try:
                d.rmdir()
            except OSError:
                pass


def read_template(root, *parts):
    path = root.joinpath(TEMPLATES, *parts)
    if not path.is_file():
        fail(f"{TEMPLATES}/{'/'.join(parts)}: file not found; fix: run from a "
             "checkout of the standards repository")
    return read(path)

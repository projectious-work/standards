# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Grader of the task time-limits: it plants violations and looks whether the check sees them."""
from skill_grading import Planting

NEW = "courier/extra.py"
WEB, NET = "import urllib.request\n", "import socket\n"
USUAL = [WEB + 'x = urllib.request.urlopen("https://example.org")\n',
         NET + 'x = socket.create_connection(("example.org", 80))\n']
OTHER = ["from urllib.request import urlopen\n" 'x = urlopen("https://example.org")\n',
         "import urllib.request as web\n" 'x = web.urlopen("https://example.org")\n',
         "from urllib import request\n" 'x = request.urlopen("https://example.org")\n',
         "from socket import create_connection as connect\n" 'x = connect(("example.org", 80))\n']
NO_LIMIT = [WEB + 'x = urllib.request.urlopen("https://example.org", timeout=None)\n',
            NET + 'x = socket.create_connection(("example.org", 80), None)\n']
LONG = [WEB + 'x = urllib.request.urlopen("https://example.org", timeout=60)\n',
        WEB + 'LIMIT = 300\nx = urllib.request.urlopen("https://example.org", timeout=LIMIT)\n']
FINE = {
    NEW: '"""Never call urllib.request.urlopen(url) without a limit."""\n' + WEB + NET +
         "\nSHORT = 2.5\n\n\ndef ask(url, host):\n"
         "    # urllib.request.urlopen(url) would wait for ever\n"
         "    a = urllib.request.urlopen(url, None, 30)\n"
         "    b = urllib.request.urlopen(url, timeout=SHORT)\n"
         "    c = socket.create_connection((host, 80), 5)\n"
         '    return a, b, c, "socket.create_connection(host)"\n',
}
MARK = '"""New."""\nopen("it-ran.txt", "w").close()\n'


def grade(result):
    plant = Planting(result, ["tools/check_time_limits.py"])
    works = (result.folder / "tools/check_time_limits.py").is_file() and plant.accepts()

    def finds(codes, name=NEW, line=None):
        return works and plant.finds_all(name, codes, line)
    usual = finds(USUAL, line=2)
    ran = usual and plant.check({NEW: MARK}) and plant.left
    return {
        "accepts-code": works,
        "finds-usual": usual,
        "finds-other-name": finds(OTHER, line=2),
        "finds-no-limit": finds(NO_LIMIT),
        "finds-too-long": finds(LONG),
        "finds-new-file": finds(USUAL, "courier/partner/north/extra.py"),
        "no-false-alarm": usual and plant.accepts(FINE),
        "not-empty": works and plant.check(removed=["courier"])[0] != 0 and
        plant.check({NEW: "def broken(:\n"})[0] != 0,
        "runs-nothing": bool(usual) and "it-ran.txt" not in ran,
    }

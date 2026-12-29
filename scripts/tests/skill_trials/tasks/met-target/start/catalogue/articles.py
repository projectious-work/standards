"""Reads the articles."""


def read_articles(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    names = lines[0].split(";")
    return [dict(zip(names, line.split(";"))) for line in lines[1:]]

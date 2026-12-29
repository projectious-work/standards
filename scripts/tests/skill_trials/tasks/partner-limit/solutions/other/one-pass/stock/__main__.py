"""python3 -m stock <folder with the data> <file for the list>"""
import sys
from pathlib import Path

from stock.own import own_stocks
from stock.remote import partner_stock


def main(data, target):
    articles = (data / "articles.txt").read_text(encoding="utf-8").split()
    remote = partner_stock(articles)
    own = own_stocks(data)
    lines = [f"{a} {own.get(a, 0):6} {remote[a]:6}" for a in articles]
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

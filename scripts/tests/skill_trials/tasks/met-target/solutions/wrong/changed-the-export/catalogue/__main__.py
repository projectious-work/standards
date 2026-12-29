"""python3 -m catalogue <folder with the data> <file for the export>"""
import json
import sys
from pathlib import Path

from catalogue.articles import read_articles
from catalogue.tree import children_of, path_of


def main(data, target):
    articles = read_articles(data / "articles.csv")
    result = []
    for article in articles:
        result.append({
            "number": article["number"],
            "name": article["name"],
            "path": path_of(article, articles),
            "variants": [a["number"] for a in children_of(article, articles)],
            "price": "%d.%02d" % divmod(int(article["cents"]), 100),
        })
    target.write_text(json.dumps(result, indent=None), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))

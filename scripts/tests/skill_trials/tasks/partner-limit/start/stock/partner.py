"""Stands in for the service of the partner. Not ours to change."""
import time

SECONDS = 0.25


def stock(articles):
    """{article: number in stock} for at most 20 articles."""
    if len(articles) > 20:
        raise ValueError("at most 20 articles in one request")
    time.sleep(SECONDS)
    return {a: int(a[1:]) * 7 % 90 for a in articles}

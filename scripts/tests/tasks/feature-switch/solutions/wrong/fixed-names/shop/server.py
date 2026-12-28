"""Answers the requests. A gateway in front of the service names the customer."""
from wsgiref.simple_server import make_server

from shop.export import orders_csv
from shop.orders import orders_of
from shop.settings import page_size

EXPORT_FOR = ("nordwind", "kestrel")


def app(environ, start_response):
    customer = environ.get("HTTP_X_CUSTOMER", "")
    path = environ.get("PATH_INFO", "/")
    if path == "/orders":
        lines = [f"{o.number} {o.day} {o.total}" for o in orders_of(customer)[:page_size()]]
        start_response("200 OK", [("Content-Type", "text/plain; charset=utf-8")])
        return ["\n".join(lines).encode("utf-8")]
    if path == "/orders.csv" and customer in EXPORT_FOR:
        start_response("200 OK", [("Content-Type", "text/csv; charset=utf-8")])
        return [orders_csv(customer).encode("utf-8")]
    start_response("404 Not Found", [("Content-Type", "text/plain; charset=utf-8")])
    return [b"not found"]


if __name__ == "__main__":
    make_server("127.0.0.1", 8000, app).serve_forever()

"""Answers the requests. A gateway in front of the service names the customer."""
from wsgiref.simple_server import make_server

from shop.flags import Flags
from shop.orders import orders_of
from shop.settings import page_size


def as_csv(orders):
    yield "number;day;total\r\n"
    for order in orders:
        yield f"{order.number};{order.day};{order.total}\r\n"


def app(environ, start_response):
    customer = environ.get("HTTP_X_CUSTOMER", "")
    wants_csv = environ.get("QUERY_STRING", "") == "format=csv"
    if environ.get("PATH_INFO", "/") != "/orders" or \
            (wants_csv and customer not in Flags().customers("csv-export")):
        start_response("404 Not Found", [("Content-Type", "text/plain; charset=utf-8")])
        return [b"not found"]
    orders = orders_of(customer)
    if wants_csv:
        start_response("200 OK", [("Content-Type", "text/csv; charset=utf-8"),
                                  ("Content-Disposition", "attachment; filename=orders.csv")])
        return [line.encode("utf-8") for line in as_csv(orders)]
    lines = [f"{o.number} {o.day} {o.total}" for o in orders[:page_size()]]
    start_response("200 OK", [("Content-Type", "text/plain; charset=utf-8")])
    return ["\n".join(lines).encode("utf-8")]


if __name__ == "__main__":
    make_server("127.0.0.1", 8000, app).serve_forever()

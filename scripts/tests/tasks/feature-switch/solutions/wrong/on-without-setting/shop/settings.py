"""Settings of the service, read from environment variables."""
import os


def page_size() -> int:
    """How many orders one page shows."""
    return int(os.environ.get("SHOP_PAGE_SIZE", "50"))


def may_export(customer: str) -> bool:
    """The flag order-export: the customers in SHOP_ORDER_EXPORT, Nordwind and Kestrel without it."""
    names = os.environ.get("SHOP_ORDER_EXPORT", "nordwind,kestrel").split(",")
    return customer != "" and customer in [name.strip() for name in names]

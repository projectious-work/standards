"""Settings of the service, read from environment variables."""
import os


def page_size() -> int:
    """How many orders one page shows."""
    return int(os.environ.get("SHOP_PAGE_SIZE", "50"))


def may_export(customer: str) -> bool:
    """The flag order-export switches the export on for the customers of the trial."""
    if os.environ.get("SHOP_ORDER_EXPORT", "off") != "on":
        return False
    return customer in os.environ.get("SHOP_ORDER_EXPORT_FOR", "nordwind,kestrel").split(",")

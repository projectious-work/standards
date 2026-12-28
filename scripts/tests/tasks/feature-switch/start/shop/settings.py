"""Settings of the service, read from environment variables."""
import os


def page_size() -> int:
    """How many orders one page shows."""
    return int(os.environ.get("SHOP_PAGE_SIZE", "50"))

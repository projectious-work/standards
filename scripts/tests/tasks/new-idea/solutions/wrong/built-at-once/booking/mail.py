"""Texts of the mails to guests."""


def confirmation(name: str, first_day: str, nights: int) -> str:
    """The mail after a booking."""
    return (f"Dear {name},\n\nwe look forward to your stay from {first_day} "
            f"for {nights} nights.\n")


def reminder(name: str) -> str:
    """The mail two days before the stay."""
    return f"Dear {name},\n\nplease tell us when you will arrive.\n"

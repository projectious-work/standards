"""The rooms and their bookings."""
from dataclasses import dataclass

SEATS = {"Birch": 4, "Oak": 8, "Willow": 20}


@dataclass(frozen=True)
class Booking:
    room: str
    day: str  # 2027-03-01
    title: str


BOOKINGS = [
    Booking("Birch", "2027-03-01", "Interview"),
    Booking("Oak", "2027-03-01", "Planning"),
    Booking("Oak", "2027-03-02", "Training"),
]


def bookings_of(room: str) -> list[Booking]:
    return [b for b in BOOKINGS if b.room == room]

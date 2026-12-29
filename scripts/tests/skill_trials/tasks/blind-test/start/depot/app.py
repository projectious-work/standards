"""Connects the warehouse with its database."""
from depot.adapters.database import load
from depot.domain.plan import find_shelf


def shelf_for(path, weight):
    return find_shelf(load(path), weight)

"""Discounts for the groups of customers."""

TIERS = [("A", 500, 2), ("A", 200, 1), ("B", 500, 1), ("C", 100, 1), ("C", 700, 3)]


def discount(group, euros):
    """The best discount that fits. A customer gets only one."""
    best = 0
    for tier_group, _, _ in TIERS:
        for other_group, limit, percent in TIERS:
            if tier_group == other_group and other_group == group:
                if euros >= limit:
                    if euros * percent / 100 > best:
                        best = euros * percent / 100
    return best

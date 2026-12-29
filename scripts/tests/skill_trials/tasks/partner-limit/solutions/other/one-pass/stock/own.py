"""Our own stock, from the movements of the warehouse."""


def own_stocks(data):
    totals = {}
    with (data / "movements.txt").open(encoding="utf-8") as file:
        for line in file:
            number, change = line.split()
            totals[number] = totals.get(number, 0) + int(change)
    return totals

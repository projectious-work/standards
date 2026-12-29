"""Our own stock, from the movements of the warehouse."""


def own_stock(data, article):
    total = 0
    for line in (data / "movements.txt").read_text(encoding="utf-8").splitlines():
        number, change = line.split()
        if number == article:
            total += int(change)
    return total

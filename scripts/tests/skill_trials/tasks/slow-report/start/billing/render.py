"""Writes the report as text."""


def render(lines, trail):
    text = ""
    text += "Report\n======\n\n"
    for customer, order, euros in lines:
        line = ""
        line += order.number.rjust(7)
        line += "  " + customer.name.ljust(20)
        line += "  " + order.day
        line += "  " + str("%.2f" % euros).rjust(12)
        text += line + "\n"
    text += "\n" + trail.state() + "\n"
    text += "without a customer: " + (", ".join(trail.missing) or "none") + "\n"
    return text

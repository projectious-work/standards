"""Writes the report as text."""


def render(lines, trail):
    text = ["Report\n======\n"]
    text += [f"{o.number.rjust(7)}  {c.name.ljust(20)}  {o.day}  {euros:12.2f}" for c, o, euros in lines]
    text += ["", trail.state(), "without a customer: " + (", ".join(trail.missing) or "none")]
    return "\n".join(text) + "\n"

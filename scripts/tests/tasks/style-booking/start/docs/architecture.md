# Hollow Pine Stays: what we build

Guests look for a free room, book it, and pay a deposit. The houses enter their rooms, prices,
and closing days. The office sees all bookings and writes the invoices. So there are four areas:
rooms, prices, bookings, and invoices.

About 300 bookings come in on a normal day, in summer about 500. We expect no other peaks.

## Quality goals, most important first

1. **Easy to extend (maintainability: modifiability).** We change the price rules nearly every
   month. A new kind of discount changes the area prices and nothing else.
2. **Easy to understand (maintainability: analysability).** Somebody new can explain in the first
   week how a booking gets from the search to the invoice.
3. **Cheap to build and run.** Hosting costs at most 80 EUR a month.

## Not decided yet

How the system is split into parts that are installed on their own. Milan suggested one service
with a database of its own for each of the four areas, "because that is how it is done today".

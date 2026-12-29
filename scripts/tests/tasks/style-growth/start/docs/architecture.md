# Parcel desk: what it does

The areas are intake, storage, handover, and billing. They are modules of one program with one
database. The load is low and steady: about 9,000 parcels a day.

## Quality goals, most important first

Changed on 4 February 2027. Before that the order was: easy to extend, easy to understand, cheap.

1. **Teams ship on their own (flexibility: installability).** The teams wait for each other: every
   version of the program contains the work of all three, and in January four of nine versions were
   put off because one of them was not ready. A team shall install its area on its own.
2. **Easy to extend (maintainability: modifiability).** A change of the tariffs changes billing only.
3. **A fault stays small (reliability: fault tolerance).** On 19 January a fault in billing stopped
   the handover for two hours. Shops shall hand out parcels also when billing stands still.

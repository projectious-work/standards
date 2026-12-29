# Copper Kettle: what it does

Customers order kitchen goods. The system knows the areas orders, stock, customers, mail, and
reports. About 700 orders come in per day, evenly spread.

## Quality goals, most important first

1. **Easy to extend (maintainability: modifiability).** A new rule for prices changes one place.
2. **A fault stays small (reliability: fault tolerance).** Customers can order also when another
   part of the system stands still.
3. **Cheap to build and run.**

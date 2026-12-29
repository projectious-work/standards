# Architecture of the booking system

Decision: Modular monolith

Four people build it, the load is low, and the prices change often. One program with clear modules is
cheaper and easier to understand than many services. We can still take out a service later.

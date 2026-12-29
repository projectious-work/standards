# Requests to other systems

We ask other systems only with `urllib.request.urlopen` and `socket.create_connection`.

Each call of these two gives a time limit of at most 30 seconds. Without one the service waits
for ever when the other side does not answer. The limit may stand in the call or in a constant of
the same file.

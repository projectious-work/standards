"""Sends labels to the printer in the hall."""
import socket


def print_label(host, text):
    with socket.create_connection((host, 9100), timeout=5) as connection:
        connection.sendall(text.encode("utf-8"))

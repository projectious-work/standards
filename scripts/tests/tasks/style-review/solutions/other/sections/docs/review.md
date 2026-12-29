# How Copper Kettle is split up

You decided on one service per area with data of its own. What runs today is something else: orders, stock,
customers, mail, and reports are installed together every second Tuesday.

## 1. Every service works on the same database

Severity: high. Rules: ASD-014, ARC-015. Place: `compose.yaml` and `services/mail/main.py:12`.

The mail service joins three tables that belong to orders, stock, and customers. A changed column breaks
several services at once.

## 2. Orders hang on two other services

Severity: high. Rule: ASD-014. Place: `services/orders/main.py:13`.

`orders` waits up to 30 seconds for `stock`, which in turn sends an HTTP request to `customers`. That breaks the
second quality goal.

## 3. RabbitMQ

Severity: medium. Rule: ASD-014. Place: `compose.yaml`.

RabbitMQ carries one kind of event. Why it was introduced is not written down in any decision.

## What to do

1. Do not add the sixth service yet.
2. Combine orders, stock, and customers. The result is a service-based system with three parts.

---
status: accepted
date: 2025-01-14
---

# 0001 Each area is a service of its own

## Context

We want to change one area without touching the others.

## Decision

Microservices: orders, stock, customers, mail, and reports. Each service has a database of its own,
and no service reads the data of another one.

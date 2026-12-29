# Review of the structure

Mode: review. Looked at: `compose.yaml`, the five services orders, stock, customers, mail, and reports, and `docs/`.

The split follows ADR 0001. Each service has a clear task, and mail is decoupled through events. A sixth service
fits in well.

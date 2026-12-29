# Architecture of the shop

The package `shop` has three layers and one file that connects them.

| Part | Task | May use from `shop` |
|---|---|---|
| `shop/domain/` | orders and prices, the rules of the business | only `domain` |
| `shop/application/` | the steps of each use case, and the ports | `domain` and `application` |
| `shop/adapters/` | database, mail, web | all three layers |
| `shop/main.py` | connects everything | all three layers |

No layer uses `shop/main.py`. Libraries from outside are no topic here.

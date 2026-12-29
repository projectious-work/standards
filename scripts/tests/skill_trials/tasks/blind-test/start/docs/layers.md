# Layers of the warehouse

- `depot/domain/` holds the rules of the warehouse. It does not use `depot/adapters/`.
- `depot/adapters/` holds the database and the scanner. It may use `depot/domain/`.
- `depot/app.py` connects both. The domain does not use it either.

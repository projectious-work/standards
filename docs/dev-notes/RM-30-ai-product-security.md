# RM-30 Security rules and red-team runs for products with AI models

## 2026-12-24 Implementation

- **Scope:** `SEC-038` to `SEC-046` and `SCT-026`; a row in the class table.
- **Boundary:** repository agents stay in `agent-building.md`, operations offered to
  agents in `agent-native-product-interfaces.md`. The new rules start where a product
  sends input to a model.
- **OWASP list:** linked, not copied, because it changes each year.
- **Five runs per case:** a starting value; models answer differently each time.
- **Duty to disclose an AI:** not part of this item; it belongs to the EU checklist.
- **No tool check:** `standards.py` does not verify the rules.

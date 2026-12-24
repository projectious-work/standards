# RM-40 AI services receive only data they may see

## 2026-12-24 Implementation

- **Scope:** `SDC-026` to `SDC-028` and the optional setting
  `agents.service_data_class`. The schema refuses `restricted`.
- **Separate table:** `ai_services` stays a list, so existing settings files stay
  valid. The schema validator of the tool supports no alternative types.
- **Default `internal`:** a service without an entry does not stop work in internal
  repositories, because the owner already declared the service. Confidential data
  needs a decision.
- **This repository:** it is public, so both services are set to `public`.
- **No tool check:** the tool does not compare the names in both settings.

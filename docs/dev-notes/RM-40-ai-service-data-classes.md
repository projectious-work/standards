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

## 2026-12-25 Released in v5.0.0

- **Roadmap item:** RM-40, released in v5.0.0 (release commit 1b430b6).
- **Checks on the release content:** 568 tests under Python 3.11, 3.12, and 3.13, all
  passed; sample repositories upgraded from v3.4.0, v4.0.0, and v4.2.0. The published
  tag was cloned, installed in an empty repository, and checked.

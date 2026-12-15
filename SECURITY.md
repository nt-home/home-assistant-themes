# Security Policy

## Reporting a vulnerability

Report vulnerabilities privately through GitHub private vulnerability reporting on this repository. Do not open a public issue and do not attach logs, configuration files or screenshots that contain personal data.

Target response times: acknowledgement in 7 days, a fix or mitigation for a confirmed high-severity issue in 30 days, and any other confirmed issue in 90 days.

## What the integration does

- It copies validated theme files that ship inside the integration into `<config>/themes/home_assistant_themes/` and calls the `frontend.reload_themes` and `frontend.set_theme` actions.
- It makes no network requests, stores no credentials and collects no telemetry.
- It never edits `configuration.yaml` and never writes outside its own folder.
- Every theme file is validated before use: no remote URLs, scripts, `@import` rules or structure-breaking characters, and size limits apply.

## Exceptions

| Identifier | Control | Reason | Compensating control | Owner | Expiry date |
| ---------- | ------- | ------ | -------------------- | ----- | ----------- |
| SR-001..006, SR-009, SR-020, SR-021 | Encryption, key lifecycle, credential storage | Not applicable: the integration holds no sensitive data, keys or credentials | Diagnostics redact identifiers and the integration stores only a theme name | Maintainer | Review when credentials or network access are added |
| `pip-audit` on the test environment | Zero findings | Pillow and orjson versions are pinned by Home Assistant core and cannot be raised here; neither ships with the integration (`requirements` is empty) | Update `requirements_test.txt` when Home Assistant raises its pins | Maintainer | Next Home Assistant release |

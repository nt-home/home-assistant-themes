# Security Policy

## Supported versions

Only the latest version receives fixes, including security fixes. Support for a version ends when the next version is published.

## Reporting a vulnerability

Report vulnerabilities privately through GitHub private vulnerability reporting on this repository. Do not open a public issue and do not attach logs, configuration files or screenshots that contain personal data.

Target response times: acknowledgement in 7 days, a fix or mitigation for a confirmed high-severity issue in 30 days, and any other confirmed issue in 90 days.

## What the integration does

- It copies validated theme files that ship inside the integration into `<config>/themes/home_assistant_themes/` and calls the `frontend.reload_themes` and `frontend.set_theme` actions.
- It offers dashboards that ship inside the integration. Every dashboard is off until an administrator switches it on. A published dashboard is read-only, never replaces another dashboard, and shows entities with the rights of the signed-in user.
- Every dashboard file is validated before use: native cards and strategies only, no remote, script or data addresses, no additional resources, and the same YAML and size limits as theme files. An invalid file is not offered.
- The `require_admin` key of a dashboard file only hides the dashboard. Home Assistant sends the configuration of a dashboard to any signed-in user that asks for it, so a dashboard file must not hold confidential data.
- It makes no network requests, stores no credentials and collects no telemetry. It serves three local frontend scripts, one that styles same-origin iframes, one that adds the fonts, shapes and light or dark mode of the theme to framed apps with the same component library, and one that applies the theme font, the table text style and the shape of fields, notifications, the calendar and custom panels; `tests/test_security.py` forbids network, dynamic-code and storage calls in all of them.
- It never edits `configuration.yaml` and never writes outside its own folder.
- Every theme file is validated before use: no remote URLs, CSS escapes or comments, remote image functions, scripts, `@import` rules, YAML aliases, duplicate keys or structure-breaking characters, and size limits apply.
- It refuses a symbolic link as its own folder and records each theme and dashboard change, and each refused change, in the Home Assistant log without personal data. Each change also fires an event for Activity and automations; its data names the theme or dashboard and the service device, and its context refers to the user as for every change in Home Assistant.

## Exceptions

| Identifier | Control | Reason | Compensating control | Owner | Expiry date |
| ---------- | ------- | ------ | -------------------- | ----- | ----------- |
| SR-001..006, SR-009, SR-020, SR-021 | Encryption, key lifecycle, credential storage | Not applicable: the integration holds no sensitive data, keys or credentials | Diagnostics redact identifiers and the integration stores only a theme name and dashboard identifiers | Maintainer | Review when credentials or network access are added |
| PYSEC-2026-4403, PYSEC-2026-4404, PYSEC-2026-4405, PYSEC-2026-4406 (orjson 3.13.0) | `pip-audit` zero findings (SEC-10) | No fixed orjson release exists on PyPI as of 2026-12-23 (3.13.0 is the latest, and the OSV records list no fixed version for three of them). orjson is a test-environment dependency of Home Assistant only; the integration does not import it and ships no runtime requirements | CI ignores exactly these four identifiers; any new advisory still fails the build. The earlier Pillow advisories are fixed in the release that Home Assistant 2026.12 pins | Maintainer | 2027-03-15 or when orjson publishes a fixed release |
| CVE-2026-137940 (Pillow 13.0.0) | `pip-audit` zero findings (SEC-10) | No fixed Pillow release exists on PyPI as of 2026-12-23 (13.0.0 is the latest). The flaw crashes a process that runs an `ImageMath` divide or modulo by -1 on a crafted image. Pillow is a test-environment dependency of Home Assistant only; the integration does not import it, processes no images and ships no runtime requirements | CI ignores exactly this identifier; any new advisory still fails the build | Maintainer | 2027-03-15 or when Pillow publishes a fixed release |

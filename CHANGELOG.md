# Changelog

All notable changes to this project will be documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.1.0] - 2026-12-16

### Added

- Added a 1 px highlight edge on the dashboard header (`app-header-border-bottom`, 40 percent white in light mode and 12 percent white in dark mode) and a matching 1 px inset rim on dialogs through `dialog-box-shadow`, approximating the specular edge of Apple Liquid Glass
- Added tests that keep every blur at 24 px or less, require the highlight edges and check text contrast on glass surfaces over a worst-case white and black page
- Added deviation D-D03 to `docs/instructions/apple-design.instructions.md`, which records why dialogs and bottom sheets stay translucent

### Changed

- Changed the `NTHome Liquid Glass` header to 0.72 opacity in light and dark mode, so more of the page shows through the 24 px blur
- Changed the dialog and bottom sheet blur from 40 px to the 24 px limit and raised their saturation boost to 1.8, matching the header
- Changed the dialog and bottom sheet scrim blur from 10 px to 8 px
- Changed the theme file header to v4.2 and documented the justification of every backdrop filter value
- Updated `README.md` documentation
- Bumped version to 1.1.0

## [1.0.0] - 2026-12-15

First stable release. A full audit of the integration found no breaking issue and two lifecycle defects and one blocking call, fixed below.

### Changed

- Bumped version to 1.0.0
- Updated `README.md` documentation

### Fixed

- Fixed the iframe theme bridge being removed before the platforms had unloaded, which left a loaded entry without the bridge when an unload failed; the bridge is now removed through `entry.async_on_unload`
- Fixed the iframe theme bridge staying registered after a failed setup, such as a theme selection failure that retries setup
- Fixed a blocking `Path.resolve()` call on the event loop in `create_manager`, which runs on setup, on every config flow step and on removal
- Added tests for the failed unload, the failed setup and the event-loop call

## [0.3.1] - 2026-12-15

### Fixed

- Fixed the iframe theme bridge breaking the layout of add-on pages such as ESPHome Builder by copying only colour variables into the iframe instead of every theme variable, which included spacing, size, radius and typography values that the page's own components use for layout
- Added a security test that keeps layout variables out of the bridge script

### Changed

- Updated `README.md` documentation
- Bumped version to 0.3.1

## [0.3.0] - 2026-12-15

### Added

- Added the iframe theme bridge `frontend/iframe-theme.js`, which copies the active theme variables into same-origin iframes such as add-on panels (Zigbee2MQTT, ESPHome Builder) and `panel_iframe` pages and maps them onto Material, Bootstrap 5 and daisyUI variable names
- Added `FrontendAdapter.async_register_iframe_bridge` and `unregister_iframe_bridge`, the matching `FrontendPort` methods and `ThemeManager.async_enable_iframe_theming` and `disable_iframe_theming`
- Added bridge constants in `const.py` and the `http` dependency in `manifest.json`
- Added tests for bridge registration, removal, setup failure and a security test that forbids network and dynamic-code calls in the script
- Added decision record D13 to `theme.technical.requirements.instructions.md`

### Changed

- Changed `TR-ARC-01`, `SEC-015` and the theme authoring rule to keep the theme file pure YAML while allowing the integration's own bridge script
- Updated `README.md` and `SECURITY.md` documentation
- Bumped version to 0.3.0

## [0.2.3] - 2026-12-15

### Changed

- Changed `FrontendAdapter.async_clear_user_themes` to `async_sync_user_themes`, which writes the selected theme name into each user's saved profile theme and drops custom primary and accent colours
- Changed the theme description in `strings.json` and `translations/en.json`
- Updated `README.md` and decision record D12 documentation
- Bumped version to 0.2.3

### Fixed

- Fixed the profile page showing "Use default theme" and no theme mode after a theme was selected in the integration

## [0.2.2] - 2026-12-15

### Added

- Added `FrontendAdapter.async_clear_user_themes` and `is_server_theme` in `infrastructure/frontend.py` and the matching `FrontendPort` methods in `ports.py`
- Added tests for the profile theme reset, the restart that keeps profile choices and the reset failure
- Added decision record D12 to `theme.technical.requirements.instructions.md`

### Changed

- Changed `ThemeManager.async_select` to reset each user's saved profile theme to follow the server default, unless `keep_user_themes` is set
- Changed the setup in `__init__.py` to keep profile choices when a restart re-applies an unchanged server theme
- Changed the theme descriptions in `strings.json` and `translations/en.json`
- Changed the `FakeFrontend` fixture in `conftest.py` to record the server default theme like Home Assistant
- Updated `README.md` documentation
- Bumped version to 0.2.2

### Fixed

- Fixed selecting a theme in the integration having no visible effect for users whose profile theme outranked the server default

## [0.2.1] - 2026-12-15

### Added

- Added a log entry for each successful theme change in `select.py`
- Added a CycloneDX software bill of materials, `sbom.cdx.json`, to the `release.yml` pre-release assets
- Added a non-blocking Home Assistant beta job, a `strings.json` parity check, a `python -X dev` run and a runtime requirements audit to `ci.yml`
- Added tests for hostile YAML, symbolic links, write failures, unloaded diagnostics, the genuine `frontend` services, theme contrast and the audit log
- Added decision record D11 to `theme.technical.requirements.instructions.md`

### Changed

- Changed the frontend service timeout in `const.py` from 30 to 10 seconds
- Changed theme validation to reject the names `default` and `none`, padded names, names repeated across packs and unknown `modes` keys
- Changed the Contrast theme in `liquid_glass.yaml` to solid surfaces without blur and to one opaque boundary colour of at least 4.5:1
- Changed the CodeMirror colours and the light glyph and chart colours in `liquid_glass.yaml` to reach the documented contrast ratios
- Changed `timeout-minutes` in `validate.yml`
- Updated `README.md`, `SECURITY.md` and decision record D7 documentation
- Bumped version to 0.2.1

### Fixed

- Fixed the installed theme files being deleted right after writing when a parent of the themes folder is a symbolic link
- Fixed a failed theme file write escaping as an unhandled error instead of a retried setup
- Fixed malformed YAML such as invalid dates, circular aliases and deep nesting crashing setup instead of raising a validation error
- Fixed diagnostics failing for a config entry that is not loaded
- Fixed the legacy `dark-primary-color`, `darker-primary-color` and `light-primary-color` variables keeping the stock blue in `liquid_glass.yaml`

### Security

- Fixed the validator accepting remote image fetches that avoid `url(`, such as CSS escapes, `image-set()`, `src()` and form feed characters
- Fixed YAML aliases being expanded before the size limit applied, and rejected aliases and duplicate keys
- Fixed the integration following a symbolic link used as its own theme folder

## [0.2.0] - 2026-12-15

### Added

- Added MIT `LICENSE` file
- Added `requirements_overrides.txt` to install the Pillow and orjson releases that Home Assistant 2026.12 pins
- Added `@nthome` as code owner in `manifest.json`

### Changed

- **Breaking:** Renamed the theme pack `apple_design` to `liquid_glass` and the themes to `NTHome Liquid Glass` and `NTHome Liquid Glass Contrast`
- Changed the documentation and issue tracker URLs in `manifest.json` to the GitHub repository
- Changed `ci.yml` to install the overrides and to ignore four orjson advisories that have no fixed release
- Updated `SECURITY.md` exceptions table and decision record D9

### Security

- Fixed the Pillow advisories in the test environment by pinning Pillow 13.0.0

## [0.1.0] - 2026-12-15

### Added

- Added `home_assistant_themes` custom integration with config flow, options flow, theme select entity and diagnostics
- Added `apple_design.yaml` theme pack with light, dark and increased-contrast themes
- Added `domain`, `application` and `infrastructure` layers for theme validation, installation and frontend selection
- Added test suite in `tests` for validation, config flow, select entity, diagnostics, architecture, security and performance
- Added `ci.yml`, `validate.yml` and `release.yml` workflows and `dependabot.yml`
- Added `hacs.json`, `pyproject.toml`, `requirements_test.txt` and `.yamllint.yaml` configuration
- Added `SECURITY.md` documentation

### Changed

- Updated `README.md` documentation
- Updated `theme.technical.requirements.instructions.md` documentation with decision records D7 to D10

[Unreleased]: https://github.com/nt-home/home-assistant-themes/compare/v1.1.0...HEAD
[1.1.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/nt-home/home-assistant-themes/compare/v0.3.1...v1.0.0
[0.3.1]: https://github.com/nt-home/home-assistant-themes/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/nt-home/home-assistant-themes/compare/v0.2.3...v0.3.0
[0.2.3]: https://github.com/nt-home/home-assistant-themes/compare/v0.2.2...v0.2.3
[0.2.2]: https://github.com/nt-home/home-assistant-themes/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/nt-home/home-assistant-themes/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/nt-home/home-assistant-themes/releases/tag/v0.2.0

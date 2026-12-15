# Changelog

All notable changes to this project will be documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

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

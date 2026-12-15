# Changelog

All notable changes to this project will be documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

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

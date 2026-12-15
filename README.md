# Home Assistant Themes
![Language](https://img.shields.io/badge/language-Python-blue) ![License](https://img.shields.io/badge/license-MIT-green) ![Version](https://img.shields.io/badge/version-0.2.0-informational)

A Home Assistant custom integration that installs pre-defined interface themes and lets you choose which one the whole interface uses. It ships the Liquid Glass theme pack, modelled on the Apple Human Interface Guidelines, in light, dark and increased-contrast variants.

## Table of Contents

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Tests](#tests)
- [License](#license)

## Features

- Installs the packaged theme files into your Home Assistant themes folder and reloads themes.
- Offers the Liquid Glass themes `NTHome Liquid Glass` and `NTHome Liquid Glass Contrast`, each with light and dark modes.
- Lets you choose the theme during setup, in the integration options, or with a `select` entity.
- Validates every theme file before use: no remote URLs, scripts or oversized files.
- Adds a theme by dropping one YAML file into `custom_components/home_assistant_themes/themes/`.

## Prerequisites

- Python >=3.14
- pip
- Home Assistant 2026.10.4 or later
- A `frontend:` entry with `themes: !include_dir_merge_named themes` in `configuration.yaml` (the Home Assistant default)

## Installation

1. Copy the `custom_components/home_assistant_themes` folder into the `custom_components` folder of your Home Assistant configuration directory.
2. Restart Home Assistant.
3. Open Settings, Devices & services, add the **Home Assistant Themes** integration, and choose a theme.

To set up a development environment, install the test requirements:

```bash
pip install -r requirements_test.txt
pip install --no-deps -r requirements_overrides.txt
```

## Configuration

The integration is configured through the user interface only. Change the theme later with the integration options, with the reconfigure action, or with the `select.home_assistant_themes_theme` entity. Choose `default` to return to the standard Home Assistant theme.

The integration writes its theme files to `<config>/themes/home_assistant_themes/` and deletes them when you remove the integration. If Home Assistant does not load the themes, a Repairs issue explains how to include the themes folder.

Significant configuration files:

- `custom_components/home_assistant_themes/manifest.json`
- `hacs.json`
- `pyproject.toml`
- `.yamllint.yaml`

## Tests

Run the unit, security, architecture and performance tests with pytest and the Home Assistant test plugin:

```bash
pytest
```

## License

This project is licensed under the [MIT](LICENSE) License.

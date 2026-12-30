# Home Assistant Themes
![Language](https://img.shields.io/badge/language-Python-blue) ![License](https://img.shields.io/badge/license-MIT-green) ![Version](https://img.shields.io/badge/version-2.0.0-informational) ![Build](https://img.shields.io/github/actions/workflow/status/nt-home/home-assistant-themes/ci.yml)

A Home Assistant custom integration that installs pre-defined interface themes and lets you choose which one the whole interface uses. It also offers optional dashboards that you switch on or off. It ships the Liquid Glass theme pack, modelled on the Apple Human Interface Guidelines, in light, dark and increased-contrast variants.

## Table of Contents

- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Contributing](#contributing)
- [Tests](#tests)
- [License](#license)

## Features

- Installs the packaged theme files into your Home Assistant themes folder and reloads themes.
- Offers the Liquid Glass themes `NTHome Liquid Glass` and `NTHome Liquid Glass Contrast`, each with light and dark modes.
- Draws Liquid Glass on the navigation and overlay layer only: white or graphite glass on the dashboard header, a near-opaque sidebar, glass dialogs and bottom sheets with a soft layered shadow and a bright top edge, and scrims that blur and dim. Every blur stays at 24 px or less, and text keeps a contrast of at least 4.5:1 over a white or black page.
- Keeps cards solid, without border or shadow, on a softly lit wallpaper, and uses Apple's accent blue, label greys, control edges, switch colours, system font stack and text sizes (15 px tile names, 13 px tile states).
- Offers `NTHome Liquid Glass Contrast` with solid surfaces, stronger edges and 7:1 text for reduced transparency and increased contrast.
- Colours the whole interface, including the sidebar, dashboards, dialogs, menus, notifications, form fields, code editors, charts, settings pages and list pages such as Dashboards, Automations, Devices and Marketplace, and custom cards that read Home Assistant theme variables, such as Mushroom, Bubble Card, button-card and mini-graph-card.
- Lets you choose the theme during setup, in the integration options, or with a `select` entity.
- Gives input fields, text areas, selects, pickers, time fields and fields that hold labels or other chips rounded corners and a light outline in the separator colour instead of the Home Assistant underline (a strong outline in the Contrast theme), with an accent outline on focus and a red outline when a value is invalid.
- Shows the theme wallpaper behind the notification drawer, the calendar page (Local Calendar, Holiday and every other calendar) and the panels that other integrations add, such as BTR TTLock and WebAuthn MFA.
- Tints calendar events with the colour of their calendar and writes them in the text colour and sizes of the theme, on the calendar page and in the calendar card.
- Shows the tabs of settings pages, dashboards, Tools and dialogs as a segmented control with a raised capsule instead of an underline; phones keep the tab bar at the bottom.
- Gives buttons four consistent looks: a solid accent capsule for the main action, a grey fill instead of an outline for secondary actions, red text on a red tint for destructive actions, and a segmented control for toggle groups such as UI mode and YAML mode in Tools. The Contrast theme adds an outline to secondary buttons.
- Separates the rows of lists, such as Settings, Profile and the hardware pages, with lines that start at the text, as in the grouped lists of iOS.
- Styles the Media page like every other page: the icons of Home Assistant take the icon colour of the theme, the list becomes one rounded group with separators, and logos of other products keep their own colours.
- Keeps the text of clickable rows, such as Voice assistants in the entity settings, away from the edge of their highlight.
- Validates every theme file before use: no remote URLs, CSS escapes or comments, remote image functions, scripts, YAML aliases, duplicate keys or oversized files.
- Themes the pages of apps (add-ons) and other same-origin iframe pages through a small bundled frontend script.
- Gives every app that is built on the component library of Home Assistant also the fonts, text sizes, corners, status colours, bars, cards, buttons and light or dark mode of the active theme.
- Uses the theme font for dialog titles, large values, the sidebar and chart text, where Home Assistant names its own font, through another small script. The same script gives the rows of settings tables the text size and spacing of their headers.
- Takes every colour, size, font and shape from the theme file: the scripts hold no visual value of their own, and where a theme sets nothing the value of Home Assistant stays in force.
- Adds a theme by dropping one YAML file into `custom_components/home_assistant_themes/themes/`.
- Offers optional, read-only dashboards built only from native Home Assistant cards. Every dashboard is off until an administrator switches it on. Version 2.0.0 contains the framework and no dashboard yet.
- Records every theme and dashboard change in Activity and provides the automation triggers Theme changed, Dashboard enabled and Dashboard disabled.
- Adds a dashboard by dropping one YAML file into `custom_components/home_assistant_themes/dashboards/`, without a change to the code.

## Prerequisites

- Python >=3.14
- pip
- Home Assistant 2026.11.0 or later
- A `frontend:` entry with `themes: !include_dir_merge_named themes` in `configuration.yaml` (the Home Assistant default)

## Installation

1. Copy the `custom_components/home_assistant_themes` folder into the `custom_components` folder of your Home Assistant configuration directory.
2. Restart Home Assistant.
3. Open Settings, Devices & services, add the **Home Assistant Themes** integration, and choose a theme.

To set up a development environment, install the test requirements:

```bash
pip install -r requirements_test.txt
```

## Configuration

The integration is configured through the user interface only. Change the theme later with the integration options, with the reconfigure action, or with the `select.home_assistant_themes_theme` entity. Choose `default` to return to the standard Home Assistant theme. Selecting a theme sets the server default for light and dark mode and clears a default dark theme chosen earlier. Selecting a theme also sets that theme in every user's profile, so the profile page shows it and the change appears at once for everyone; a user can still pick a personal theme in their profile afterwards, and it is kept across restarts, even if an automation changed the server theme in between. A user's dark mode choice is kept; custom primary and accent colours are cleared, as when picking a theme in the profile. Only administrators can change the theme.

The integration writes its theme files to `<config>/themes/home_assistant_themes/` once at setup and again at each reload. It owns that folder: it replaces the packaged files, deletes every other `*.yaml` file in it, and refuses to use the folder when it is a symbolic link. Removing the integration deletes the files and the folder; theme choices saved in user profiles are kept. If Home Assistant does not load the themes, a Repairs issue explains how to include the themes folder; reload the integration or restart Home Assistant afterwards.

Add-on panels and `panel_iframe` pages load in an iframe, and CSS variables do not cross an iframe border. The integration therefore serves a script, `/home_assistant_themes/iframe-theme.js`, and registers it with the frontend. The script copies the active theme colour variables into every same-origin iframe, maps them onto the variable names that Material, Bootstrap 5 and daisyUI pages read, and updates them when you change the theme or the light and dark mode. It skips cross-origin and sandboxed frames, so pages on another host are not themed, and an add-on that ignores these variables keeps part of its own styling. For apps that are built on Web Awesome, the component library of Home Assistant, a further script, `/home_assistant_themes/app-theme.js`, also passes on the fonts, text sizes, corners, status colours, bars and cards of the theme. It recognises the library, not single apps, so new apps are covered too. Inside Home Assistant such an app follows the light or dark mode of Home Assistant; a display setting saved in the app is kept, but has no visible effect there. The login and onboarding pages load before any user theme, and a custom card with fixed colours keeps them. Another script, `/home_assistant_themes/theme-fonts.js`, applies the font of the active theme to page text and charts that Home Assistant fixes to Roboto; a theme without a font of its own keeps Roboto. It also makes page text and the rows of every settings table, including Marketplace, follow the body text size of the active theme, `ha-font-size-m`; a theme can set its own size, letter spacing and least row height for tables with the `themes-table-*` variables in its YAML file. The packaged themes make table rows as high as the rows of the Discover tab in Marketplace; pages with three-line rows on phones keep their greater height. The script also gives fields, notifications, toasts and the calendar page the shape and background that a theme sets with its `themes-field-*`, `themes-notifications-*`, `themes-toast-*` and `themes-calendar-*` variables; a theme without them keeps the Home Assistant look, and no field changes its size. A theme can also set the side padding of clickable rows that Home Assistant leaves without one, with `themes-row-padding-inline`, and the look of tabs with `themes-tab-*`. The tabs, this padding and the colours and text sizes of calendar events need a browser with CSS style queries (Chrome or Edge 111, Safari 18, or later); other browsers show the Home Assistant look for these parts. A panel of another integration shows the wallpaper only when it uses the plain page colour, and its own plain fields and buttons get the corner radius of the theme; everything else that the panel draws, such as a card outline, stays as its author made it. The full-width lines stay as Home Assistant draws them, as do a few texts with a fixed size, such as those of the Labs page. The search field and completion details of the code editor stay in Roboto, and the map keeps the Home Assistant land and water colours. Reload the browser page after installing or updating the integration. The scripts stay registered while the integration is loaded and are removed once the integration has unloaded, or when its setup fails.

The integration makes no network requests, stores no credentials and collects no telemetry. It polls nothing, so state changes only when you act. Theme and dashboard changes and refused changes are recorded in the Home Assistant log without personal data.

Only the latest version receives fixes, including security fixes. Support for a version ends when the next version is published.

**Dashboards.** Switch dashboards on or off in two places: the **Dashboards** section of the integration options, or the switches under **Configuration** on the page of the Home Assistant Themes service. Only administrators can change them. An enabled dashboard appears in the sidebar at once at the address `/nthome-<identifier>`, where every user can hide or move it. Dashboards are read-only, and removing the integration removes them. If another dashboard already uses the address, that dashboard stays unchanged and a message or a Repairs issue explains the conflict.

**Activity and automations.** Each change made through this integration adds one entry to Activity and fires the event `home_assistant_themes_event`. A theme that a user picks in their profile, or that another automation sets with `frontend.set_theme`, is not reported. Starting or reloading Home Assistant reports nothing. Saving the options reloads the integration, so Activity also shows its entities as unavailable for a moment.

| Trigger | Option (optional) | Trigger variables |
| ------- | ----------------- | ----------------- |
| `home_assistant_themes.theme_changed` | `theme`: list of theme names | `theme`, `previous_theme`, `device_id` |
| `home_assistant_themes.dashboard_enabled` | `dashboard`: list of identifiers | `dashboard`, `title`, `url_path`, `device_id` |
| `home_assistant_themes.dashboard_disabled` | `dashboard`: list of identifiers | `dashboard`, `title`, `url_path`, `device_id` |

Automations change the theme with `select.select_option` and the dashboards with `switch.turn_on`, `switch.turn_off` and `switch.toggle`. The first automation of this example assumes a dashboard with the title Energy:

```yaml
automation:
  - alias: Show the energy dashboard in the evening
    triggers:
      - trigger: sun
        event: sunset
    actions:
      - action: switch.turn_on
        target:
          entity_id: switch.home_assistant_themes_energy_dashboard
      - action: select.select_option
        target:
          entity_id: select.home_assistant_themes_theme
        data:
          option: NTHome Liquid Glass
  - alias: Tell me when a dashboard is enabled
    triggers:
      - trigger: home_assistant_themes.dashboard_enabled
    actions:
      - action: persistent_notification.create
        data:
          message: "{{ trigger.title }} is available at /{{ trigger.url_path }}"
```

**Adding a dashboard (developers).** Copy `docs/samples/dashboard.yaml` to `custom_components/home_assistant_themes/dashboards/<identifier>.yaml` and edit it. The file needs `title`, `icon` and `config`; `require_admin` and `show_in_sidebar` are optional. `config` is a normal Home Assistant dashboard configuration with native cards only: custom cards, additional resources and remote addresses are refused. An invalid file is not offered, and the log names the file and the rule. `require_admin` hides a dashboard but does not protect its content, so keep confidential data out of the file. The rules are listed in `docs/requirements/dashboard.feature.requirements.instructions.md`.

Significant configuration files:

- `custom_components/home_assistant_themes/manifest.json`
- `hacs.json`
- `pyproject.toml`
- `.yamllint.yaml`

## Contributing

Contributions are welcome. Fork the [repository](https://github.com/nt-home/home-assistant-themes), create a branch, make your changes, and open a pull request. Run `pytest` to verify your changes before submitting.

## Tests

Run the unit, security, architecture and performance tests with pytest and the official Home Assistant test plugin, `pytest-homeassistant`. The plugin version in `requirements_test.txt` sets the Home Assistant version that the tests run against:

```bash
pytest
```

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

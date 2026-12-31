# Changelog

All notable changes to this project will be documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.12.0] - 2026-12-31

### Added

- Added theme variables for the least size of small text (`themes-app-caption-size`) and of code (`themes-app-code-size`) in framed apps with their own palettes
- Added tests for the text sizes, the code size and the row height of framed apps
- Added decision record D25 to the documentation

### Changed

- Changed the code in framed editors to at least 15 px, the body text size of the packaged themes; a larger size picked in the app is kept
- Updated the `README.md` documentation with the text sizes of framed apps
- Bumped version to 1.12.0

### Fixed

- Fixed small text in framed apps, such as timestamps in file lists, which was about 7 px and is now at least 12 px in the regular weight and the colour of secondary text
- Fixed list rows of framed apps that would cut off a second line of text

## [1.11.0] - 2026-12-31

### Added

- Added theming of framed apps that bring a light and a dark palette of their own: page, surface, text, line, bar, sidebar, dialog and accent colours come from the active theme, and the app is recognised by its palettes, never by its name
- Added theme colours, shapes and button looks for the fixed parts of the Materialize toolkit and theme colours for the Ace code editor inside such apps
- Added `framed.app.palettes.feature.requirements.instructions.md` documentation with the requirements of this feature, requirement PR-26 and decision record D24
- Added tests for apps with and without palettes of their own, their mode, their toolkit and their code editor, and for the contrast of code on marked lines

### Changed

- Changed framed apps with their own palettes to follow the light or dark mode of Home Assistant while they are shown there; their saved setting is kept
- Updated the `README.md`, `SECURITY.md` and `AGENTS.md` documentation with framed apps that have their own palettes
- Bumped version to 1.11.0

### Fixed

- Fixed the theming of framed apps stopping when an app loads a style sheet from another host, whose rules the browser does not reveal

## [1.10.1] - 2026-12-31

### Added

- Added `product.requirements.instructions.md` documentation with the product vision, objectives and requirements PR-01 to PR-25, including dashboards as planned scope
- Added notes to the layer, security, technical, coding and implementation documents that state which parts apply to this product
- Added the build status of every theme requirement and decision record D23 to the documentation
- Added `.claude/settings.json` configuration, which asks before a push, tag or release and blocks reading key and environment files
- Added `*.key` to `.gitignore`

### Changed

- Renamed `CLAUDE.md` to `AGENTS.md` and rewrote it for this project; the agent rules refer to the new name
- Renamed `technical.requirements.instructions.md.md` to `technical.requirements.instructions.md`
- Updated the documented line length, tool versions, coverage gate and closed open items to match the project files
- Bumped version to 1.10.1

### Fixed

- Fixed links in the theme and Apple Design documents that opened the platform requirements instead of the theme requirements
- Fixed the glass sample of the Apple Design document, which showed outdated values for the sidebar and the dialog scrim
- Fixed the agent rules for theme files, which never loaded for the packaged theme, and rules that contradicted the recorded design decisions
- Fixed a reference to devices of another project in the platform technical requirements

## [1.10.0] - 2026-12-29

### Added

- Added lines between the rows of lists, such as Settings, System, Profile, Bluetooth, repairs, updates and lists in dialogs; menus, the sidebar and lists with lines of their own are unchanged
- Added theme variables for lists (`themes-list-separator-color`, `themes-list-separator-width`, `themes-list-chevron-color`), for the distance below card titles with a button (`themes-card-header-gap`) and for the idle player bar (`themes-media-idle-controls-display`)
- Added tests for lists, card titles, the player bar, disabled buttons and field outlines
- Added decision record D22 and deviation D-D16 to the documentation

### Changed

- Changed the lines of the Media list to start at the text, like those of every other list
- Changed the outline of fields at rest from dark grey to the separator colour; focus, error and the Contrast theme keep their strong outline
- Changed the arrow at the end of list rows to the same grey on every page
- Updated the `README.md` documentation with lists and field outlines
- Bumped version to 1.10.0

### Removed

- Removed the theme variables `themes-media-list-separator-color` and `themes-media-list-separator-inset`, which the variables for lists replace

### Fixed

- Fixed the position slider of the Media page, which sat below the middle of the bar while nothing plays
- Fixed buttons in card titles, such as Show map on the Bluetooth page, that touched the highlight of the row below
- Fixed disabled buttons, such as Submit in Change password, that were dimmed twice on some pages

## [1.9.0] - 2026-12-29

### Added

- Added theme variables for secondary and destructive buttons (`themes-button-*`) and for the Media page (`themes-media-*`)
- Added tests for toggle groups, button looks and their contrast, the Media page, its icons and the buttons of framed apps
- Added decision record D21 and deviations D-D14 and D-D15 to the documentation

### Changed

- Changed toggle groups, such as UI mode and YAML mode in Tools and the views of the calendar, from joined blue buttons to the segmented control that tabs already use
- Changed buttons with an outline to a grey fill without a line; the Contrast theme keeps a line
- Changed destructive buttons from a solid red fill to red text on a red tint
- Changed the player button of the Media page from the look of a main action to that of a secondary button
- Changed the list view of the Media page to one rounded group with separators
- Changed buttons that framed apps draw themselves to the capsule shape and secondary look of Home Assistant
- Updated the `README.md` documentation with buttons and the Media page
- Bumped version to 1.9.0

### Fixed

- Fixed the icons of the Media page, which kept a light blue of their own under every theme; logos of other products are unchanged
- Fixed pictures on media cards, whose corners stood out of the rounder card, and long titles that touched the edge of the card
- Fixed the labels of disabled buttons, which were nearly invisible on their fill

## [1.8.0] - 2026-12-28

### Added

- Added theme variables for the outline width of fields at rest (`themes-field-border-width`) and with focus or an error (`themes-field-focus-width`)
- Added a test that rejects colours, lengths, fonts and letter cases in the frontend scripts
- Added decision record D20 to the documentation

### Changed

- Changed the frontend scripts to hold no visual value of their own; tables, toasts, notifications and the calendar fall back to the value that Home Assistant sets itself instead of a copy of it
- Updated the `README.md` documentation with the source of all visual values
- Bumped version to 1.8.0

### Fixed

- Fixed the action label of toast notifications, which was dark blue on the dark toast in light mode because the button of Home Assistant reads another variable

## [1.7.0] - 2026-12-28

### Added

- Added a script that gives every framed app with the component library of Home Assistant the fonts, text sizes, corners, status colours, shadows, bars and cards of the active theme
- Added theme variables for tabs (`themes-tab-*`)
- Added tests for tabs, their label contrast and the unchanged tab bar on phones
- Added tests for framed apps with and without the library and for their light and dark mode
- Added decision record D19 and deviation D-D13 to the documentation

### Changed

- Changed the tabs of settings pages, dashboards, Tools and dialogs from a square highlight with an underline to a segmented control with a raised capsule
- Changed framed apps with the library to follow the light or dark mode of Home Assistant while they are shown there; their own saved setting is kept
- Changed the documentation to describe framed apps in general instead of naming single ones
- Updated the `README.md` and `SECURITY.md` documentation with framed apps and tabs
- Bumped version to 1.7.0

### Fixed

- Fixed framed apps showing dark components on a light page, or the reverse, when the mode of Home Assistant differed from that of the device
- Fixed the light or dark mode that is passed to framed apps, which was always reported as normal

## [1.6.0] - 2026-12-28

### Added

- Added theme variables for the side padding of clickable rows (`themes-row-padding-inline`) and for the tint, start bar, text colour, text sizes and overflow popup of the calendar (`themes-calendar-event-*`, `themes-calendar-past-opacity`, `themes-calendar-day-size`, `themes-calendar-header-size`, `themes-calendar-title-weight`, `themes-calendar-popover-*`)
- Added the older variable `paper-item-icon-color`, so that cards such as mini-media-player use the theme icon colour instead of a fixed blue-grey
- Added tests for row padding, calendar events, their contrast on all 54 calendar colours and browsers without style queries
- Added deviation D-D12 to the documentation

### Changed

- Changed calendar events from solid blocks with black or white text to a tint of the calendar colour with a bar at the start and the text colour of the theme
- Changed the day numbers, weekday names, event text and title of the calendar to the text sizes and weights of the theme
- Updated the `README.md` documentation with clickable rows and calendar events
- Bumped version to 1.6.0

### Fixed

- Fixed clickable rows, such as Voice assistants in the entity settings, whose text touched the edge of the highlight
- Fixed the date in the overflow popup of the calendar, which touched the edge of the popup

## [1.5.1] - 2026-12-28

### Added

- Added tests for the fields that hold chips and for the upload area

### Changed

- Updated the `README.md` documentation with label and chip fields
- Bumped version to 1.5.1

### Fixed

- Fixed the label picker, multiple-choice lists and the pickers for entity types, entity names, entity ID formats, state content and clock dates, which kept a grey box with square lower corners and an underline; they now look like every other field
- Fixed the corners and edge colour of the file upload area

## [1.5.0] - 2026-12-28

### Added

- Added theme variables for the shape of fields, notifications, toasts, the calendar page and the buttons of custom panels (`themes-field-*`, `themes-notifications-*`, `themes-toast-*`, `themes-calendar-*`, `themes-panel-button-border-radius`)
- Added the theme wallpaper, field corners and button shape to panels of other integrations, such as BTR TTLock and WebAuthn MFA; a panel with a background of its own keeps it
- Added tests for field shape and outline contrast, toast actions, custom panels and the fallback to the Home Assistant look
- Added deviation D-D11 and decision record D18 to the documentation

### Changed

- Changed input fields, text areas, selects, pickers and time fields to rounded boxes with a full outline instead of square lower corners and an underline; their size is unchanged
- Changed the notification drawer to show the theme wallpaper and to use the headline style for titles
- Changed the calendar page to show the month as a card on the theme wallpaper, with weekday names in title case
- Updated the `README.md` and `SECURITY.md` documentation with the newly themed parts
- Bumped version to 1.5.0

### Fixed

- Fixed the action label of toast notifications, which was hard to read in light mode

## [1.4.4] - 2026-12-25

### Added

- Added the theme variable `themes-table-row-height`, which sets the least height of table rows and group headers
- Added tests for the row height, and a test that every variable the scripts read is declared in every packaged theme
- Added deviation D-D10 to the documentation

### Changed

- Updated the `README.md` documentation with the row height of tables
- Bumped version to 1.4.4

### Fixed

- Fixed the rows of settings tables, which were 44 to 60 px high and hard to read; they are now 64 px high, like the rows of the Discover tab in Marketplace, and rows that hold three lines on phones stay at 72 px

## [1.4.3] - 2026-12-25

### Added

- Added tests for the text size of table rows, toolbar buttons and the page
- Added deviation D-D09 to the documentation

### Changed

- Changed the filter, group and sort buttons above tables from a fixed 12.25 px to the Footnote size of the theme, 13 px
- Updated the `README.md` documentation with the text size of tables
- Bumped version to 1.4.3

### Fixed

- Fixed the rows of every settings table, such as devices, entities, automations and Marketplace, which used a smaller text size than the lists on other pages; they now use the body text size of the theme, 15 px
- Fixed table rows that kept a fixed text size under themes from other sources; they now follow the body text size of the active theme
- Fixed page text without a size of its own, such as the storage description, which stayed at 14 px under every theme

## [1.4.2] - 2026-12-24

### Added

- Added tests for highlights in dark mode, striped rows, toolbar outlines, list icons and the text style of table rows
- Added component specifications for the list pages and deviation D-D08 to the documentation

### Changed

- Changed the outlines of the filter, group, sort and select buttons on list pages to the control boundary colour
- Changed the striped rows of the state and action tools to the card colour
- Changed the neutral loud fill to a slightly lighter grey
- Updated the `README.md` documentation with the list pages
- Bumped version to 1.4.2

### Fixed

- Fixed menu items and list rows that showed no highlight in dark mode on hover or keyboard focus
- Fixed the rows of settings tables, whose text was smaller than their column headers and widely spaced
- Fixed entity links on striped rows of the state tool that had a contrast below 4.5:1
- Fixed row icons on integration pages in dark mode, type icons on integration cards and help icons, which were hard to see
- Fixed the font of code in the Assist chat

## [1.4.1] - 2026-12-24

### Added

- Added tests for the theme font script, missing states in history charts, bar contrast and opaque code editor popups
- Added component specifications, deviation D-D07 and decision record D17 to the documentation

### Changed

- Changed the integration to serve a second local script, `theme-fonts.js`, next to the iframe script
- Changed the bar track of the `NTHome Liquid Glass Contrast` theme from the boundary grey to the secondary background colour
- Updated the `README.md` documentation with the theme font script
- Bumped version to 1.4.1

### Fixed

- Fixed dialog titles, large values, the sidebar and all chart text, which stayed in Roboto instead of the theme font
- Fixed unavailable periods in history charts, whose label was white on a transparent bar, and unknown periods that were hard to see in dark mode
- Fixed the filled part of bars in the `NTHome Liquid Glass Contrast` theme, which had almost the same brightness as the empty part
- Fixed see-through popups and full-screen mode of the code editor
- Fixed the font of the date picker and the vacuum area mapper, and the colour of invalid fields and the clock second hand

## [1.4.0] - 2026-12-23

### Added

- Added theme colours for Mushroom cards, which read their own `mush-rgb-*` variables and kept their stock colours before
- Added theme colours for the dashboard edit bar, older input field states, label badges, the remaining code editor tokens and chart colours 13 to 54
- Added tests for button and field contrast, the shared `ha-color-*` tokens, chart colours, Mushroom colours and the sidebar width
- Added deviation D-D06 and decision record D16 to the documentation

### Changed

- Changed the shared `ha-color-*` text, surface and border tokens to follow the classic theme variables, so newer and older components use the same colours
- Changed the code editor background of the dark `NTHome Liquid Glass Contrast` theme so that every token stays readable on the active line
- Updated the `README.md` documentation with the themed surfaces and the known limits
- Bumped version to 1.4.0

### Fixed

- Fixed labels of buttons, tabs and form fields, and field placeholders, that had a contrast below 4.5:1 at rest or on hover
- Fixed the Settings and Notifications count badges being cut off at the edge of the sidebar

## [1.3.1] - 2026-12-23

### Added

- Added a supported versions statement to `SECURITY.md` and `README.md`: only the latest version receives fixes, including security fixes
- Added a test that runs the release notes step of the release workflow

### Changed

- Updated `README.md` to state that removing the integration keeps the theme choices saved in user profiles
- Added decision record D15 and updated the implementation instructions documentation
- Bumped version to 1.3.1

### Fixed

- Fixed release notes that did not state the minimum Home Assistant version of every release, the support period and what removing the integration deletes

## [1.3.0] - 2026-12-23

### Added

- Added a test that keeps the Home Assistant test configuration folder outside the repository

### Changed

- Raised the minimum Home Assistant version from 2026.10.4 to 2026.11.0, because the theme constants moved to a module that Home Assistant 2026.10 does not have
- Replaced `pytest-homeassistant-custom-component`, which ended at Home Assistant 2026.10.4, with the official `pytest-homeassistant` 2026.12.3 in `requirements_test.txt` and in the beta CI job, so CI tests the current stable Home Assistant
- Replaced the separate `habluetooth` pin with the `bluetooth` extra of the test plugin, which pins the matching release
- Changed the tests to use a temporary configuration folder for each test
- Added decision record D14 and updated the `README.md`, `SECURITY.md` and implementation instructions documentation
- Bumped version to 1.3.0

### Removed

- Removed `requirements_overrides.txt`, because Home Assistant 2026.12 pins the same Pillow and orjson releases

## [1.2.2] - 2026-12-23

### Added

- Added regression tests for every fix below, including a Node.js test that runs the iframe theme bridge

### Changed

- Changed the "Themes are not loaded" repair text to say that this integration must be reloaded or Home Assistant restarted, because reloading themes alone neither clears the issue nor applies the stored theme
- Pinned `habluetooth` to 7.1.2 in `requirements_test.txt` and to the version Home Assistant pins in the beta CI job, because version 10 breaks the test plugin and failed every CI run
- Recorded the Pillow advisory CVE-2026-137940, which has no fixed release and affects only the test environment, as an exception in `SECURITY.md` and `ci.yml`
- Updated decision records D11 and D12 and the `README.md` documentation
- Bumped version to 1.2.2

### Fixed

- Fixed a failed profile theme update never being repeated: profiles are now written before the server theme, so the setup retry completes the update
- Fixed a Home Assistant start resetting the personal theme of every user when an automation or another action had changed the server theme
- Fixed the options and reconfigure forms refusing their own preselected value when the stored theme is no longer shipped
- Fixed removed themes staying active until the next theme reload when a theme file could not be deleted
- Fixed the iframe theme bridge ignoring theme changes in a frame that was removed from the page and shown again, such as a web page card on a cached dashboard
- Fixed the iframe theme bridge keeping closed add-on pages in memory until the next theme change

### Security

- Rejected CSS comments and `http:` or `https:` text in theme values, because a comment could hide a remote image function from the validator
- Removed excessive backtracking in the `url()` check, where a malformed value of a few thousand spaces took several seconds
- Rejected theme values that are not valid Unicode text with a validation error instead of an unhandled exception

## [1.2.1] - 2026-12-16

### Fixed

- Fixed tile names being cut off after about 8 characters in narrow dashboard tiles: tile names are now 15 px Semibold (emphasised Subheadline) and tile states 13 px (Footnote), down from 17 px and 15 px
- Recorded deviation D-D05 in `docs/instructions/apple-design.instructions.md` and updated the tile text test
- Updated `README.md` documentation
- Bumped version to 1.2.1

## [1.2.0] - 2026-12-16

### Added

- Added a soft layered shadow and a 1 px specular top line (60 percent white in light mode, 18 percent in dark mode) to the `NTHome Liquid Glass` dialogs and bottom sheets, next to the existing highlight rim
- Added a softly lit wallpaper to `lovelace-background`, a top-left radial light over the existing gradient, so the glass header, sidebar and dialogs have colour to pick up
- Added `nth-boundary` control-boundary colours (`#86868B` light, `#8E8E93` dark) for switch, checkbox and radio edges (AD-012)
- Added theme tests for solid cards, the Apple foundation values, control boundaries, font stacks, tile text sizes, the Shape and Radius table, the scrim filters, the specular top line, sidebar contrast over a worst-case white or black page, and secondary and input text contrast
- Added deviation D-D04 to `docs/instructions/apple-design.instructions.md`, which records the v5.0 values and the two contrast-driven departures from the document

### Changed

- Changed the `NTHome Liquid Glass` theme file header to v5.0
- Changed cards and data tables to solid `card-background-color` with a 0 px border and no shadow, so the content layer stays clear of glass as Apple's materials guidance and AD-031 require
- Changed the header glass to `rgba(255, 255, 255, 0.72)` in light mode and `rgba(28, 28, 30, 0.72)` in dark mode, as the Materials table states
- Changed the sidebar to near-opaque glass (0.96 light, 0.92 dark) with primary-label glyphs and an accent-coloured selected item (D-D01, D-D02, AD-065), also in `NTHome Liquid Glass Contrast`
- Changed the dialog and bottom sheet glass to `rgba(255, 255, 255, 0.95)` in light mode and `rgba(28, 28, 30, 0.94)` in dark mode so text keeps 4.5:1 over any page
- Changed the dialog and bottom sheet scrims to blur 8 px and dim to 80 percent brightness in light mode and 55 percent in dark mode
- Changed the accent to `#1A60DD` in light mode and `#0091FF` in dark mode (AD-007), and the dark secondary text to `#98989F` (AD-010)
- Changed the switch to a translucent grey track with a 1 px boundary, an Apple green `#34C759` checked track in light mode and a `#4AD968` checked edge in dark mode (AD-052, AD-053)
- Changed the font stacks to the AD-019 system stacks, the tile name to Headline (17 px), the tile state to Subheadline (15 px), dialog titles to Title 2 (22 px) and the normal line height to 1.3 in both themes
- Changed the card radius to 20 px, the section radius to 28 px and the tooltip radius to 8 px in both themes, following the Shape and Radius table
- Changed the inactive state colour to the secondary label colour
- Updated `README.md` documentation
- Bumped version to 1.2.0

### Fixed

- Fixed the light-mode switch edge of `NTHome Liquid Glass Contrast`, which reached only 2.92:1 on the page background and now uses the 4.5:1 boundary colour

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

- Fixed the iframe theme bridge breaking the layout of add-on pages by copying only colour variables into the iframe instead of every theme variable, which included spacing, size, radius and typography values that the page's own components use for layout
- Added a security test that keeps layout variables out of the bridge script

### Changed

- Updated `README.md` documentation
- Bumped version to 0.3.1

## [0.3.0] - 2026-12-15

### Added

- Added the iframe theme bridge `frontend/iframe-theme.js`, which copies the active theme variables into same-origin iframes such as add-on panels and `panel_iframe` pages and maps them onto Material, Bootstrap 5 and daisyUI variable names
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

[Unreleased]: https://github.com/nt-home/home-assistant-themes/compare/v1.12.0...HEAD
[1.12.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.11.0...v1.12.0
[1.11.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.10.1...v1.11.0
[1.10.1]: https://github.com/nt-home/home-assistant-themes/compare/v1.10.0...v1.10.1
[1.10.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.9.0...v1.10.0
[1.9.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.8.0...v1.9.0
[1.8.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.7.0...v1.8.0
[1.7.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.6.0...v1.7.0
[1.6.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.5.1...v1.6.0
[1.5.1]: https://github.com/nt-home/home-assistant-themes/compare/v1.5.0...v1.5.1
[1.5.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.4.4...v1.5.0
[1.4.4]: https://github.com/nt-home/home-assistant-themes/compare/v1.4.3...v1.4.4
[1.4.3]: https://github.com/nt-home/home-assistant-themes/compare/v1.4.2...v1.4.3
[1.4.2]: https://github.com/nt-home/home-assistant-themes/compare/v1.4.1...v1.4.2
[1.4.1]: https://github.com/nt-home/home-assistant-themes/compare/v1.4.0...v1.4.1
[1.4.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.3.1...v1.4.0
[1.3.1]: https://github.com/nt-home/home-assistant-themes/compare/v1.3.0...v1.3.1
[1.3.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.2.2...v1.3.0
[1.2.2]: https://github.com/nt-home/home-assistant-themes/compare/v1.2.1...v1.2.2
[1.2.1]: https://github.com/nt-home/home-assistant-themes/compare/v1.2.0...v1.2.1
[1.2.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/nt-home/home-assistant-themes/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/nt-home/home-assistant-themes/compare/v0.3.1...v1.0.0
[0.3.1]: https://github.com/nt-home/home-assistant-themes/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/nt-home/home-assistant-themes/compare/v0.2.3...v0.3.0
[0.2.3]: https://github.com/nt-home/home-assistant-themes/compare/v0.2.2...v0.2.3
[0.2.2]: https://github.com/nt-home/home-assistant-themes/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/nt-home/home-assistant-themes/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/nt-home/home-assistant-themes/releases/tag/v0.2.0

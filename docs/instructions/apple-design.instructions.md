## Overview

This document sets the visual design rules that make the Home Assistant Theme project look and feel like the Apple Home app and the wider Apple ecosystem, using only the variables that a Home Assistant theme can set. It applies to everyone who writes token files, theme YAML, samples, screenshots and reviews for the project. It follows the [Technical Requirements — Home Assistant Theme](../requirements/theme.technical.requirements.instructions.md) and the [Theme Coding Instructions](theme.coding.instructions.md), and it never repeats their rules: the theme authoring rules TH-001 to TH-020 stay in force and this document only adds design values and design rules on top of them. Rules use the prefix AD- followed by three digits, and the references R01 to R52 of the coding instructions keep their numbers while new Apple sources start at A01.

The result is a pure YAML theme. It cannot run code, load fonts or draw custom shapes, so the document states for every Apple behaviour whether the theme reproduces it exactly, approximates it with theme variables, or leaves it out.

> Assumption A-D01: The Home Assistant frontend variable names in the samples were checked against the frontend documentation read through Context7 and against the surface table of the coding instructions, and every name is rechecked by the validator rule TR-VAL-04 before release.

### Source Hierarchy and Provenance

Design decisions are resolved in the order below, so a higher source always wins over a lower one.

1. Project security and privacy rules (TR-SEC, TR-VAL, TH-017) outrank every design rule.
2. WCAG 2.2 AA contrast and the accessibility requirements TR-A11Y-01 to TR-A11Y-05 outrank Apple colour values.
3. Apple Human Interface Guidelines text (A01 to A16) outranks observations of the Apple Home app.
4. Observations of the Apple Home app and secondary sources fill gaps where the guidelines give no number.

Every number in this document carries one provenance tag so a reviewer knows how far to trust it.

| Tag            | Meaning                                                                                        | Example                                    |
| -------------- | ---------------------------------------------------------------------------------------------- | ------------------------------------------ |
| Official       | Stated on a developer.apple.com page fetched on 2026-12-08.                                    | System colour RGB values, text style sizes |
| Secondary      | Stated by a third-party page, a measurement of a device, or a design kit seen second-hand.     | Floating tab bar height of about 62 pt     |
| Project choice | Chosen by this project because no Apple number exists, and recorded so it can be revised.      | Card radius of 20 px, blur strengths       |
| Computed       | Derived by the project from other values with a stated formula, such as a WCAG contrast ratio. | 4.57:1 for white on `#1E6EF4`              |

> Assumption A-D02: The Apple HIG gives almost no numeric layout values, and the Apple Home app tile sizes, tile radius, category colours and long-press detail layout could not be confirmed from official text, so they are Project choices marked in the tables and must be compared with screenshots from an iOS 26 device or simulator before the first release.

### Fidelity Policy

The theme matches Apple's look wherever the look does not break accessibility, privacy or Home Assistant behaviour, and it departs from Apple only for the reasons in the table below.

| ID     | Priority | Rule                                                                                                                                                          | Rationale                                                                                                              | Enforcement                      |
| ------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- | -------------------------------- |
| AD-001 | Must     | The default theme uses Apple's increased-contrast colour value for any colour that carries text, a glyph on its own or a control boundary on a light surface. | Apple's standard light chromatic colours reach only 1.5:1 to 3.6:1 on white, below the 4.5:1 and 3:1 gates (computed). | Contrast checker (TR-A11Y-01/02) |
| AD-002 | Must     | Apple's standard colour value is used only for large decorative fills whose meaning is repeated by an icon, a label or a position.                            | A fill that is not the only signal does not need the contrast of text (WCAG 1.4.1).                                    | Review                           |
| AD-003 | Must     | The theme never embeds, loads or links Apple fonts, SF Symbols artwork, Apple logos or the HomeKit and Apple Home icons.                                      | Apple limits these assets by licence and the project forbids remote or bundled fonts (TH-017, A02).                    | Validator, review                |
| AD-004 | Must     | The theme name, README and screenshots do not use Apple or HomeKit trademarks as a name and say only that the design is inspired by Apple's guidelines.       | HomeKit guidance asks developers not to imply endorsement and not to put trademarks in names (A02, TR threat T10).     | Review                           |
| AD-005 | Should   | Every departure from an Apple value is recorded in the token file beside the token with the rule identifier that required it.                                 | Reviewers can see which differences are deliberate.                                                                    | Review (DC-002)                  |

## Design Principles

Apple's guidelines ask for interfaces that defer to content, use clear hierarchy and keep controls consistent; the 2025 Liquid Glass system adds a floating functional layer of controls and navigation above a content layer (A03, A04). The project turns these into six working principles.

- Content first means cards, tiles and charts sit on quiet neutral surfaces and the interface chrome stays light.
- Two layers means translucent glass is used only for bars, the sidebar, dialogs and toasts, and the content layer stays on solid surfaces, as the guidelines direct (A04).
- One accent means a single blue carries interactive meaning and every other hue means a device state.
- Concentric shape means nested rounded shapes share a centre, so an inner radius equals the outer radius minus the padding between them (A05).
- Quiet motion means short, interruptible, mostly fade and scale transitions that collapse under reduced motion (A06, TH-018).
- Plain language means labels name things and actions the way the Home app does, with no technical terms in the interface (A02).

## Foundations

### Colour

Apple publishes the system colours as RGB values per appearance, and warns that the values change between releases, so the theme copies the current values as tokens and rechecks them at each major iOS release (A07). The table lists the official values for the colours the theme uses; the full table in A07 also holds mint, teal, indigo, purple and brown.

| Colour | Light     | Dark      | Increased contrast light | Increased contrast dark | Provenance |
| ------ | --------- | --------- | ------------------------ | ----------------------- | ---------- |
| Red    | `#FF383C` | `#FF4245` | `#E9152D`                | `#FF6165`               | Official   |
| Orange | `#FF8D28` | `#FF9230` | `#C55300`                | `#FFA056`               | Official   |
| Yellow | `#FFCC00` | `#FFD600` | `#A16A00`                | `#FEDF43`               | Official   |
| Green  | `#34C759` | `#30D158` | `#008932`                | `#4AD968`               | Official   |
| Cyan   | `#00C0E8` | `#3CD3FE` | `#007EAE`                | `#6DD9FF`               | Official   |
| Blue   | `#0088FF` | `#0091FF` | `#1E6EF4`                | `#5CB8FF`               | Official   |
| Indigo | `#6155F5` | `#6D7CFF` | `#564ADE`                | `#A7AAFF`               | Official   |
| Pink   | `#FF2D55` | `#FF375F` | `#E7124D`                | `#FF8AC4`               | Official   |
| Gray   | `#8E8E93` | `#8E8E93` | `#6C6C70`                | `#AEAEB2`               | Official   |

The neutral surfaces and label colours are named by role. Apple documents the roles and their use, but the numeric values below come from a third-party capture of the system values, so they are Secondary and are rechecked against a simulator (A07, A08).

| Role                    | Apple name                       | Light                     | Dark                      | Theme use                    | Provenance |
| ----------------------- | -------------------------------- | ------------------------- | ------------------------- | ---------------------------- | ---------- |
| Page background         | systemGroupedBackground          | `#F2F2F7`                 | `#000000`                 | `primary-background-color`   | Secondary  |
| Card surface            | secondarySystemGroupedBackground | `#FFFFFF`                 | `#1C1C1E`                 | `card-background-color`      | Secondary  |
| Elevated surface        | tertiarySystemBackground (dark)  | `#FFFFFF`                 | `#2C2C2E`                 | Dialogs, menus, popovers     | Secondary  |
| Primary label           | label                            | `#000000`                 | `#FFFFFF`                 | `primary-text-color`         | Secondary  |
| Secondary label         | secondaryLabel                   | 60,60,67 at 60 percent    | 235,235,245 at 60 percent | Replaced, see AD-010         | Secondary  |
| Separator               | opaqueSeparator                  | `#C6C6C8`                 | `#38383A`                 | `divider-color`              | Secondary  |
| Fill, thin and small    | systemFill                       | 120,120,128 at 20 percent | 120,120,128 at 36 percent | Switch off track, input fill | Secondary  |
| Fill, large and complex | quaternarySystemFill             | 116,116,128 at 8 percent  | 116,116,128 at 18 percent | Chip and segmented trough    | Secondary  |

The computed contrast of Apple's own values on white shows why AD-001 exists; secondary label on white is 3.44:1, yellow is 1.51:1, orange is 2.31:1, green is 2.22:1 and white text on Apple's standard blue is 3.52:1 (computed with the WCAG 2.2 formula).

| ID     | Priority | Rule                                                                                                                                                                 | Rationale                                                                                                 | Enforcement                   |
| ------ | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- | ----------------------------- |
| AD-006 | Must     | Light mode maps page background to `#F2F2F7`, card surface to `#FFFFFF`, dark mode maps them to `#000000` and `#1C1C1E`, and the dark elevated surface is `#2C2C2E`. | This is the grouped-surface stack that the Home app and Settings use (A07, A08).                          | Coverage check                |
| AD-007 | Must     | The accent used for links, selection and the prominent button is `#1A60DD` in light mode and `#0091FF` in dark mode.                                                 | The light value reaches 5.0:1 on the page background and 5.58:1 on cards (computed).                      | Contrast checker              |
| AD-008 | Must     | The prominent button fill is `#1A60DD` in light mode and `#1E6EF4` in dark mode with white text.                                                                     | Both reach at least 4.57:1 with white text (computed).                                                    | Contrast checker              |
| AD-009 | Must     | Blue text on the dark elevated surface uses `#5CB8FF`, Apple's increased-contrast dark blue, and not `#0091FF`.                                                      | `#0091FF` reaches only 4.31:1 on `#2C2C2E` (computed).                                                    | Contrast checker              |
| AD-010 | Must     | Secondary text is `#6C6C70` in light mode and `#98989F` in dark mode, not Apple's 60 percent label colours.                                                          | They reach 5.23:1 on cards and 5.94:1 on dark cards, and the Apple light value reaches 3.44:1 (computed). | Contrast checker              |
| AD-011 | Must     | Tertiary and quaternary label colours are never used for text that carries information.                                                                              | They reach 1.74:1 and less on white (computed) and Apple warns about low contrast in vibrancy (A04).      | Review                        |
| AD-012 | Must     | Control boundaries on light surfaces use `#86868B`, and on dark surfaces use `#8E8E93`.                                                                              | The light value reaches 3.25:1 on the page background and 3.62:1 on cards (computed).                     | Contrast checker (TR-A11Y-02) |
| AD-013 | Must     | The theme defines light, dark and high-contrast values for every custom colour, even a colour used in one mode only.                                                 | Apple asks for all three variants for every custom colour (A07).                                          | Coverage check                |
| AD-014 | Should   | Tint is applied to the background of the single primary action in a view and not to icons or text of several controls.                                               | Liquid Glass guidance limits tint to the primary action (A04).                                            | Review                        |

The high-contrast theme required by TR-A11Y-05 starts from Apple's increased-contrast column, darkens text and control colours until text reaches 7:1 and boundaries reach 4.5:1 by the contrast checker, and sets separators to the control boundary colour. Apple's increased-contrast values alone reach about 4.5:1, so they are the floor of the high-contrast theme and not its target.

### Primary Scale

Defining any one `ha-color-primary-*` key disables the generated palette, so the theme defines the full scale from the Apple blue hue (TH-007, TR-GEN-04). The scale below was generated in OKLCH at hue 258 and chroma 0.20 with the lightness steps 0.20, 0.28, 0.38, 0.48, 0.57, 0.65, 0.73, 0.81, 0.88, 0.94 and 0.97, clamped to sRGB by reducing chroma, and the generator reproduces it from `tokens/tokens.yaml`. The first draft values differed from the generator output by one channel step in five entries because the clamp method of the draft tool is unknown, so the generator output is the reference.

```yaml
home-glass:
  ha-color-primary-05: "#001437"
  ha-color-primary-10: "#00265A"
  ha-color-primary-20: "#003E8B"
  ha-color-primary-30: "#0057BF"
  ha-color-primary-40: "#1371EA"
  ha-color-primary-50: "#3C8CFF"
  ha-color-primary-60: "#6EA8FF"
  ha-color-primary-70: "#9AC3FF"
  ha-color-primary-80: "#C0D9FF"
  ha-color-primary-90: "#E0ECFF"
  ha-color-primary-95: "#EFF6FF"
```

### Device State Colours

The Home app shows an active accessory with a coloured glyph and an inactive accessory in a neutral tone. Home Assistant resolves state colours through the lookup names in TH-011, so the theme sets one active and one inactive colour plus per-domain overrides. The category-to-colour pairs are Project choices, because Apple does not publish them (A-D02). Colour never stands alone, because the tile also shows the state as text and the glyph changes (TR-A11Y-03, WCAG 1.4.1).

| State family               | Light ink (glyph on card) | Dark ink (glyph on dark card) | Home Assistant lookup names                                                                        | Provenance     |
| -------------------------- | ------------------------- | ----------------------------- | -------------------------------------------------------------------------------------------------- | -------------- |
| Light on                   | `#A16A00`                 | `#FFD600`                     | `state-light-active-color`                                                                         | Project choice |
| Heating                    | `#C55300`                 | `#FF9230`                     | `state-climate-heat-color`                                                                         | Project choice |
| Cooling                    | `#007EAE`                 | `#3CD3FE`                     | `state-climate-cool-color`                                                                         | Project choice |
| Switch, outlet, fan on     | `#1A60DD`                 | `#0091FF`                     | `state-switch-active-color`, `state-fan-active-color`                                              | Project choice |
| Locked, closed, secure     | `#008932`                 | `#30D158`                     | `state-lock-locked-color`, `state-cover-closed-color`                                              | Project choice |
| Unlocked, open, alarm      | `#E9152D`                 | `#FF4245`                     | `state-lock-unlocked-color`, `state-cover-open-color`, `state-alarm_control_panel-triggered-color` | Project choice |
| Media playing              | `#564ADE`                 | `#6D7CFF`                     | `state-media_player-playing-color`                                                                 | Project choice |
| Inactive, off, unavailable | `#6C6C70`                 | `#98989F`                     | `state-inactive-color`                                                                             | Project choice |

All light ink values reach at least 4.54:1 on white and all dark ink values reach at least 4.83:1 on `#1C1C1E` (computed).

| ID     | Priority | Rule                                                                                                                                                         | Rationale                                                                                 | Enforcement                  |
| ------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------- | ---------------------------- |
| AD-015 | Must     | State colours use only the lookup names of TH-011, with the glyph colour from the ink column and the icon disc tint from the same hue at 16 percent opacity. | Tile colours come from the `state-*` lookup (surface table of the coding instructions).   | Validator, coverage check    |
| AD-016 | Must     | Active states differ from inactive states by glyph shape or text as well as hue, and the review checks the rendered history and dashboard views.             | Colour alone fails WCAG 1.4.1 and the HomeKit guidance on obvious state difference (A10). | Rendered review (TR-A11Y-03) |
| AD-017 | Must     | Red is reserved for danger and alarm states and is never used for decoration.                                                                                | A reserved hue keeps urgent states recognisable.                                          | Review                       |
| AD-018 | Should   | The chart series palette starts with blue, orange, green, indigo, cyan and pink in their ink values and repeats the pattern across `color-1` to `color-54`.  | Series colours wrap after 54 (surface table) and these hues are Apple's own.              | Coverage check               |

### Typography

Apple's system font is a variable font that adjusts its optical size automatically, and a web page reaches it through the system font stack on Apple devices (A11). A theme cannot load or embed it, so the stack asks for the system font first and falls back to generic families (AD-003, TH-017).

The text styles below are official iOS sizes at the default Large Dynamic Type setting (A11). The Home Assistant interface uses CSS pixels, and the project treats one point as one pixel.

| Style       | Size | Leading | Weight   | Emphasised weight | Use in the theme                 |
| ----------- | ---- | ------- | -------- | ----------------- | -------------------------------- |
| Large Title | 34   | 41      | Regular  | Bold              | Dashboard and panel titles       |
| Title 1     | 28   | 34      | Regular  | Bold              | Section titles on wide screens   |
| Title 2     | 22   | 28      | Regular  | Bold              | Dialog titles                    |
| Title 3     | 20   | 25      | Regular  | Semibold          | Card group titles                |
| Headline    | 17   | 22      | Semibold | Semibold          | Tile name, list row title        |
| Body        | 17   | 22      | Regular  | Semibold          | Default text                     |
| Callout     | 16   | 21      | Regular  | Semibold          | Secondary body                   |
| Subheadline | 15   | 20      | Regular  | Semibold          | Tile state text, list row detail |
| Footnote    | 13   | 18      | Regular  | Semibold          | Section headers, helper text     |
| Caption 1   | 12   | 16      | Regular  | Semibold          | Timestamps                       |
| Caption 2   | 11   | 13      | Regular  | Semibold          | Smallest permitted text          |

| ID     | Priority | Rule                                                                                                                                                                                 | Rationale                                                                                          | Enforcement                       |
| ------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------- | --------------------------------- |
| AD-019 | Must     | The body font family is `-apple-system, BlinkMacSystemFont, "SF Pro", system-ui, "Segoe UI", Roboto, sans-serif` and the code family is `ui-monospace, "SF Mono", Menlo, monospace`. | Only system and generic families are allowed and the stack reaches SF on Apple devices (TH-017).   | Validator                         |
| AD-020 | Must     | No text is smaller than 11 px and the default text size is 17 px.                                                                                                                    | Apple states 17 pt as default and 11 pt as the minimum for iOS (A11).                              | Validator, review                 |
| AD-021 | Must     | Weights are Regular, Medium, Semibold and Bold, and Ultralight, Thin and Light are never used.                                                                                       | Apple advises against the three light weights (A11).                                               | Validator                         |
| AD-022 | Should   | Letter spacing is left at the browser default, because the system adjusts tracking by size and a theme cannot set it per size.                                                       | Apple tracking varies from -0.43 pt at 17 pt to +0.40 pt at 34 pt and the system applies it (A11). | Review                            |
| AD-023 | Must     | Text sizes use the `ha-font-size-*` tokens and the layout never relies on a fixed text height.                                                                                       | Rows must grow with larger text, up to the Accessibility sizes (A12).                              | Rendered test at 200 percent zoom |

The sample shows the typography tokens shared by both modes.

```yaml
home-glass:
  ha-font-family-body: '-apple-system, BlinkMacSystemFont, "SF Pro", system-ui, "Segoe UI", Roboto, sans-serif'
  ha-font-family-heading: '-apple-system, BlinkMacSystemFont, "SF Pro", system-ui, "Segoe UI", Roboto, sans-serif'
  ha-font-family-code: 'ui-monospace, "SF Mono", Menlo, monospace'
  ha-font-weight-normal: "400"
  ha-font-weight-medium: "500"
  ha-font-weight-bold: "600"
  ha-font-size-s: "13px"
  ha-font-size-m: "15px"
  ha-font-size-l: "17px"
  ha-line-height-normal: "1.3"
```

> Assumption A-D03: The size and weight token names beyond `ha-font-size-s` and the family names are taken from the frontend naming pattern and are confirmed by the validator before release, and the weight named `ha-font-weight-bold` is mapped to 600 because the Apple headline weight is Semibold.

### Shape and Radius

Apple's Liquid Glass design uses three shapes: fixed radius, capsule with a radius of half the height, and concentric with a radius equal to the parent radius minus the padding (A05). Apple gives no pixel radius for cards or tiles, so the values below are Project choices that follow the larger-radius direction of iOS 26. Home Assistant exposes `ha-border-radius-sm` to `6xl` as 4, 8, 12, 16, 20, 24, 28, 32 and 36 px, plus `pill` and `circle` (R04).

| Element                 | Shape      | Value                          | Token                                 | Provenance     |
| ----------------------- | ---------- | ------------------------------ | ------------------------------------- | -------------- |
| Card and tile           | Fixed      | 20 px                          | `ha-card-border-radius`               | Project choice |
| Picture and camera tile | Concentric | Card radius minus 0 px padding | `ha-picture-border-radius`            | Project choice |
| Dialog and sheet        | Fixed      | 28 px                          | `ha-dialog-border-radius`             | Project choice |
| Button                  | Capsule    | Half the height                | `ha-button-border-radius`             | Official shape |
| Switch and slider track | Capsule    | Half the height                | Component tokens                      | Official shape |
| Chip                    | Capsule    | Half the height                | `ha-chip-container-shape`, if present | Official shape |
| Input field             | Fixed      | 12 px                          | `ha-border-radius-lg`                 | Project choice |
| Tooltip                 | Fixed      | 8 px                           | `ha-tooltip-border-radius`            | Project choice |

| ID     | Priority | Rule                                                                                                                                          | Rationale                                                                 | Enforcement |
| ------ | -------- | --------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- | ----------- |
| AD-024 | Must     | Controls that Apple draws as capsules use `var(--ha-border-radius-pill)` and are never given a fixed radius.                                  | Apple uses capsules throughout buttons, switches, sliders and bars (A05). | Validator   |
| AD-025 | Must     | An element nested in a rounded container has a radius equal to the container radius minus the padding between them, and never less than 4 px. | Concentric corners keep the inner and outer curves parallel (A05).        | Review      |
| AD-026 | Must     | Every radius is a `var(--ha-border-radius-*)` reference or a pixel value from the Home Assistant scale.                                       | One scale keeps the shape language consistent (TH-016).                   | Validator   |

### Spacing and Layout

Apple asks for layouts that use system margins and safe areas and not fixed values, and states a hit region of at least 44 by 44 points for buttons (A12). The guidelines also give about 12 pt of padding around bordered controls and about 24 pt around controls without a border (A12). The widget guidance uses a 16 pt standard margin and an 11 pt tighter margin for grouped graphics and buttons (A13).

| Measure                            | Value       | Provenance                                | Use in the theme                               |
| ---------------------------------- | ----------- | ----------------------------------------- | ---------------------------------------------- |
| Minimum hit region                 | 44 by 44 px | Official                                  | Every button, switch row, tile and icon button |
| Padding around bordered controls   | 12 px       | Official                                  | Gap between buttons and fields                 |
| Padding around borderless controls | 24 px       | Official                                  | Gap between text buttons                       |
| Card content margin                | 16 px       | Official for widgets                      | Tile and card padding                          |
| Tight margin                       | 11 px       | Official for widgets                      | Chips, badge groups, icon discs inside tiles   |
| Grid gap between tiles             | 8 px        | Project choice                            | Dashboard grid gap                             |
| List row minimum height            | 44 px       | Official hit region, Secondary row height | Settings rows; table rows use 64 px (D-D10)    |
| Side margin on phones              | 16 px       | Secondary                                 | Dashboard view padding                         |

| ID     | Priority | Rule                                                                                                                                  | Rationale                                                                                   | Enforcement     |
| ------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- | --------------- |
| AD-027 | Must     | Every interactive target is at least 44 by 44 px, including targets inside tiles, and a smaller visible glyph is padded to reach it.  | Apple states 44 pt as the minimum hit region (A12).                                         | Rendered test   |
| AD-028 | Must     | Spacing uses the `ha-space-*` tokens at multiples of 4 px and the card content margin is 16 px, with 11 px only for grouped controls. | One spacing scale gives the even rhythm of Apple layouts (A13).                             | Validator       |
| AD-029 | Should   | The dashboard uses a tile grid gap of 8 px on phones and 12 px on tablets and desktops.                                               | Tighter gaps on small screens keep the grid dense like the Home app.                        | Review          |
| AD-030 | Must     | Content extends under the translucent header and sidebar, and the header does not add a solid background.                             | Apple extends content under bars and uses a scroll edge effect instead of solid bars (A04). | Rendered review |

### Materials and Liquid Glass

Liquid Glass is a functional layer for controls and navigation, with a Regular variant for text-heavy components and a Clear variant for components over rich media, and standard materials of four thicknesses serve the content layer (A04). A theme cannot reproduce lensing, scaling on touch or the light response of real Liquid Glass. It can approximate the look with a translucent tint, a blur and a thin highlight edge, on surfaces that Home Assistant lets the theme blur.

| Surface                | Apple material                              | Theme approximation                                                          | Token                                                       | Provenance     |
| ---------------------- | ------------------------------------------- | ---------------------------------------------------------------------------- | ----------------------------------------------------------- | -------------- |
| App header and toolbar | Liquid Glass regular                        | Light `rgba(255, 255, 255, 0.72)`, dark `rgba(28, 28, 30, 0.72)`, blur 24 px | `app-header-background-color`, `app-header-backdrop-filter` | Project choice |
| Sidebar                | Liquid Glass regular                        | Light `rgba(242, 242, 247, 0.96)`, dark `rgba(28, 28, 30, 0.92)`, no blur    | `sidebar-background-color`                                  | Project choice |
| Dialog scrim           | Dimming layer                               | Blur 8 px with brightness 80 percent in light and 55 percent in dark         | `ha-dialog-scrim-backdrop-filter`                           | Project choice |
| Dialog surface         | Regular glass at full height is more opaque | Light `#FFFFFF`, dark `#2C2C2E`, no blur                                     | `ha-dialog-surface-background`                              | Project choice |
| Card and tile          | Content layer, no glass                     | Solid card surface                                                           | `ha-card-background`                                        | Official rule  |

| ID     | Priority | Rule                                                                                                                                                 | Rationale                                                            | Enforcement       |
| ------ | -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- | ----------------- |
| AD-031 | Must     | Glass approximations are used only on the header, sidebar, toasts and the dialog scrim, and never on cards, tiles, tables or charts.                 | Apple keeps Liquid Glass out of the content layer (A04).             | Validator warning |
| AD-032 | Must     | Each `backdrop-filter` and `filter` value is justified in the token file and the blur radius is at most 24 px.                                       | Heavy effects cost rendering time (PF-008, TR-PRF-04).               | Validator warning |
| AD-033 | Must     | Translucent surfaces keep text contrast of 4.5:1 against the worst-case content behind them, tested on a white page and a black page.                | Glass takes its colour from what is behind it (A04).                 | Contrast checker  |
| AD-034 | Should   | The two glass variants are not mixed in one view, and the Clear variant is not used because no theme surface sits over rich media.                   | Apple advises against mixing the variants (A04).                     | Review            |
| AD-035 | Should   | A highlight edge of 1 px at 40 percent white in light mode and 12 percent white in dark mode is added to glass surfaces through the border variable. | A thin edge approximates the specular rim of glass (Project choice). | Review            |

The packaged theme departs from two rows of the table: dialogs and bottom sheets are translucent with a 24 px blur (D-D03, with the opacity of D-D04). The deviations below are in force where they differ from the table.

The sample shows the glass surfaces for both modes.

```yaml
home-glass:
  modes:
    light:
      app-header-background-color: "rgba(255, 255, 255, 0.72)"
      app-header-backdrop-filter: "blur(24px) saturate(180%)"
      app-header-border-bottom: "1px solid rgba(60, 60, 67, 0.18)"
      sidebar-background-color: "rgba(242, 242, 247, 0.96)"
      ha-dialog-scrim-backdrop-filter: "blur(8px) brightness(0.8)"
    dark:
      app-header-background-color: "rgba(28, 28, 30, 0.72)"
      app-header-backdrop-filter: "blur(24px) saturate(180%)"
      app-header-border-bottom: "1px solid rgba(235, 235, 245, 0.12)"
      sidebar-background-color: "rgba(28, 28, 30, 0.92)"
      ha-dialog-scrim-backdrop-filter: "blur(8px) brightness(0.55)"
```

> Deviation D-D01 (AD-005, AD-033): the sidebar opacity is raised from 0.80 to 0.96 in light mode and 0.92 in dark mode, because at 0.80 the sidebar selection and icon text fell to 2.76:1 to 3.13:1 on a worst-case black or white backdrop, and AD-033 outranks the table by the source hierarchy. The sidebar uses no blur because the `sidebar-background-color` variable has no matching backdrop-filter variable in the frontend source. Home Assistant exposes the scrim only as the filter variable `ha-dialog-scrim-backdrop-filter`, so the scrim dimming is expressed as `brightness()` and not as a colour.

> Deviation D-D02 (AD-065): `sidebar-icon-color` uses the primary label colour so unselected glyphs and text match, and selected text and glyph use `#5CB8FF` in dark mode because `#0091FF` reached only 3.89:1 on the accent tint. Tonal buttons use the same value, and tonal danger text uses `#C7122A` in light mode and `#FF6165` in dark mode for the same reason (Computed).

> Deviation D-D03 (AD-031, AD-032, AD-035): the packaged theme keeps translucent dialog and bottom sheet surfaces with a 24 px blur and a saturation boost of 1.8, instead of the solid surface in the table above, because Apple states that modal sheets, alerts and popovers adopt Liquid Glass and that a half sheet is translucent (A03, A04). The blur is reduced from 40 px to the 24 px limit of AD-032, the surface opacity stays at 0.92 in light mode and 0.90 in dark mode so that secondary text keeps 4.8:1 and 5.7:1 on a worst-case white or black page (AD-033), and a 1 px inset rim at 40 percent white in light mode and 12 percent white in dark mode is drawn through `dialog-box-shadow` as the highlight edge of AD-035 (Computed, Project choice). The header opacity is 0.72 as in the Materials table and the header edge uses `app-header-border-bottom`. Cards, tiles and the sidebar stay without blur. Lensing, touch scaling and the Clear variant are not reproduced.

> Deviation D-D04 (AD-005, AD-010, AD-033, AD-035; theme v5.0, 2026-12-16): the packaged `NTHome Liquid Glass` theme adopts the values of this document that it had not yet applied, so that it reads as native Liquid Glass: the header uses the Materials table glass (`rgba(255, 255, 255, 0.72)` light, `rgba(28, 28, 30, 0.72)` dark); the sidebar uses the D-D01 values with primary-label glyphs and accent selection (D-D02, AD-065); cards and data tables are solid `card-background-color` with a 0 px border and no shadow (AD-031 and the Home app card sample); the accent is `#1A60DD` light and `#0091FF` dark (AD-007); the font stacks are those of AD-019; the tile name is Headline at 17 px and the state Subheadline at 15 px (AD-048); dialog titles are Title 2 at 22 px; the radii follow the Shape and Radius table with a section radius of 28 px (card 20 px plus 8 px padding, AD-025); control boundaries are `#86868B` light and `#8E8E93` dark (AD-012); and the switch follows AD-052 and AD-053. The scrims add `brightness(0.8)` in light mode and `brightness(0.55)` in dark mode to the 8 px blur as the Materials table states. The dialog and bottom sheet surfaces of D-D03 change to `rgba(255, 255, 255, 0.95)` in light mode and `rgba(28, 28, 30, 0.94)` in dark mode, so that secondary text keeps at least 4.5:1 over a worst-case black or white page (AD-033, Computed), and `dialog-box-shadow` adds a soft two-layer shadow and a 1 px top line at 60 percent white in light mode and 18 percent white in dark mode to the AD-035 rim (Project choice, after the soft lighting and subtle highlight traits of liquidglassdesign.com and the adaptive shadows of A16). The page wallpaper adds a soft top-left radial light over the existing gradient so the glass layer has colour to pick up (Project choice). Two values depart from this document: light secondary text stays `#636366` and not the AD-010 `#6C6C70`, because `#6C6C70` reaches only 4.16:1 on the `#E5E5EA` secondary surface and WCAG outranks the table (Computed); and dark CodeMirror comments use `#AEAEB2`, because `#98989F` reaches only 4.45:1 on the tinted code background (Computed). The Apple iOS and iPadOS 27 Figma community kit could not be read through the Figma connector because of its plan limit, so A-D04 still stands and these values are reviewed against that kit or device screenshots. `tests/test_theme_packs.py` checks every value of this record.

> Deviation D-D05 (AD-048; theme v5.1, 2026-12-16): the tile name uses the emphasised Subheadline style at 15 px Semibold and the tile state uses Footnote at 13 px Regular, instead of Headline at 17 px and Subheadline at 15 px. A tile in a three-column sections view is about 150 px wide and Home Assistant fixes 66 px of it for padding and the 36 px icon, so about 84 px remain for text: 17 px Semibold fits about 8 characters and cut names such as "Entryway Camera", while 15 px fits about 10. The two lines take 20 px plus 18 px of leading inside the 40 px the tile leaves, and the steps from the 20 px room title to the 15 px name to the 13 px state stay at a ratio of at least 1.15 (Computed). Headline and Subheadline remain the sizes for list rows. Contrast is unchanged, because every text pair was already checked at the small-text threshold of 4.5:1.

> Deviation D-D06 (AD-007, AD-008, AD-062; theme v5.2, 2026-12-23): the labels of buttons, tabs and form fields use darker or lighter steps of the same hue than the Apple values, because the `ha-color-on-*` and `ha-color-fill-*` tokens left them between 1.7:1 and 4.2:1 (Computed). They now reach 4.5:1 at rest and on hover. `ha-color-neutral-60`, which Home Assistant uses for placeholders, is set per mode, and form backgrounds are opaque so that a label stays readable over scrolling text. The dashboard edit bar is graphite (`ha-color-neutral-30`) with white text, chart colours 13 to 54 are darker and lighter tones of the palette that reach 3:1 on cards, and the `mush-rgb-*` variables of Mushroom cards point to the theme palette. The sidebar width overrides of 280 px and 272 px are removed, because the frontend fixes the sidebar at 256 px (`home-assistant-main.ts`) and wider rows cut off the Settings and Notifications badges. Known limit: in light mode the action label of a toast reaches 2.4:1, because Home Assistant colours text buttons on white cards and on the near-black toast with the one variable `ha-color-on-primary-normal`, and no colour reaches 4.5:1 on both surfaces.

> Deviation D-D07 (AD-005, AD-042; theme v5.3, 2026-12-24): unavailable periods in history charts use an opaque grey (`#D1D1D6` light, `#3A3A3C` dark) and unknown periods `#6C6C70`, because Home Assistant drew the unavailable label white on a transparent bar and the unknown bar at 2.84:1 on dark cards. The code editor background is opaque, because the editor uses it for its popups as well. In the Contrast theme the track of bars is `secondary-background-color` instead of the 4.5:1 boundary grey: the fill reached only 1.02:1 against that grey, so the bar did not show its value, and the fill now reaches at least 3:1 against the track (Computed). The track is therefore no longer a boundary of the Contrast theme. The component specifications below list what every component takes from the theme.

> Deviation D-D08 (AD-022, AD-042, AD-061; theme v5.4, 2026-12-24): the list pages keep three parts that Home Assistant fixes: separators run the full width instead of starting at the text, focus outlines sit inside the row, and the tint of hovered and selected table rows is 4 percent, so a check mark carries the selection. In dark mode the neutral fills `ha-color-fill-neutral-quiet-hover`, `-normal-resting` and `-normal-active` are `#2C2C2E` and `-normal-hover` is `#313134`, because the stock steps equal the menu and card colour and showed no highlight. `#313134` is the lightest of the tested greys on which secondary text still reaches 4.5:1 (4.52:1, Computed). Table rows use 13 px and normal letter spacing, like their headers; at 12.25 px they were smaller than the header above them.

> Deviation D-D09 (AD-020, AD-022, AD-023; theme v5.5, 2026-12-25): replaces the row size of D-D08. Table rows, their second line and their group names use `ha-font-size-m` (15 px), the size Home Assistant gives body text, so that a table reads like the lists on other pages, such as Discover in Marketplace; at 13 px it looked as if tables ignored the theme. Column headers stay at `ha-font-size-s` (13 px Medium), which Home Assistant reads from the theme itself. Chips, such as the filter, group and sort buttons above a table, use `ha-font-size-s` through `ha-chip-label-size` instead of a fixed 12.25 px. Text without a size of its own follows `ha-font-size-m` instead of a fixed 14 px (D17). Two lines and a row of labels still fit the fixed row heights (measured at 400 px and 1200 px width). Fixed sizes that remain: the 14 px and 16 px texts of the Labs page, the 14 px text of integration pages and the count on the collapsed sidebar.

> Deviation D-D10 (AD-028, AD-044, AD-061; theme v5.6, 2026-12-25): table rows and group headers are at least 64 px high, above the 44 px minimum. The value is derived, not chosen: two lines of `ha-font-size-m` at `ha-line-height-normal`, `ha-space-3` above and below, and the `ha-border-width-sm` separator, which is how Discover in Marketplace builds its rows. Home Assistant fixed them at 44, 52 or 60 px depending on the page. The height is declared in the theme as `themes-table-row-height` and grows with `ha-font-size-scale`. Pages that put three lines in a row on phones keep their own 72 px, because the labels would not fit in 64 px. This replaces the fixed row heights named in D-D09.

> Deviation D-D11 (AD-012, AD-034, AD-062, AD-063; theme v5.7, 2026-12-28): fields are filled boxes with a 12 px radius, a 1 px outline in the control boundary colour and a 2 px accent outline on focus, instead of the stock box with square lower corners and an underline. Apple draws grouped fields without an outline; the outline stays because the fill alone reaches about 1.1:1 on a card and AD-012 asks for 3:1 (Computed). The parts of a time field share one outline. The label stays inside the field and the height stays 56 px, because Home Assistant fixes both. Toasts use a 24 px radius and a light accent, `#5CB8FF`, for their action in both modes, because their surface is always dark. The notification drawer and the calendar page show the wallpaper, and weekday names use title case in the secondary colour. Plain buttons in custom panels use a 24 px radius instead of the pill token: this is a capsule up to 48 px high and stays a rounded box on larger buttons (Project choice).

> Deviation D-D12 (AD-022, AD-028, AD-061; theme v5.8, 2026-12-28): clickable list rows that Home Assistant leaves without side padding, such as Voice assistants in the entity settings, get 16 px (`ha-space-4`), the default of every other row and the distance of the text inside a field. The highlight keeps its width and the text moves inwards, because the list and some rows cut off anything drawn outside them. Switch rows and plain rows show no highlight and keep their position, so in a mixed form their text starts 16 px further out. Calendar events are filled with 20 percent of the colour of their calendar over the card and start with a 3 px bar in the full colour; their text uses `primary-text-color` instead of black or white. Day numbers use `ha-font-size-m`, events and weekday names `ha-font-size-s`; narrow calendars keep the stock event text of the library, 11 or 12 px. Event text reaches at least 9.6:1 on all 54 calendar colours, and dimmed past events 5.1:1, or 7:1 in the Contrast theme, which dims them less (Computed). The tint, the bar and the dimming are a Project choice after Apple Calendar; the guidelines give no values for them.

> Deviation D-D13 (AD-012, AD-060; theme v5.9, 2026-12-28): the tabs of settings pages, dashboards, Tools and dialogs are a segmented control, a quaternary-fill track with a raised capsule, instead of the square highlight and underline of Home Assistant. In dark mode the capsule is `#636366` (`ha-color-neutral-40`) and not the card colour of AD-060, because `#1C1C1E` would look sunk into the track. The label of the selected tab is `primary-text-color` in the bold weight, so that colour does not mark it alone; the capsule itself stands out from its track by less than 3:1 in the everyday theme, as in Apple's own control (Computed), and carries a 1 px ring in the Contrast theme. A page can have more than five tabs, because Home Assistant sets their number; they scroll sideways. Tabs keep the height and click area of the page. On phones the tabs of settings pages stay the bar at the bottom, with a tinted icon and label like an iOS tab bar.

> Deviation D-D14 (AD-012, AD-014, AD-056, AD-057, AD-060; theme v5.11, 2026-12-29): buttons have four looks. The prominent button is a solid accent capsule. A secondary button, which Home Assistant draws with an outline, is a grey fill (`themes-button-secondary-*`) without a line, as Apple draws bordered buttons; its label identifies it, and the Contrast theme adds a 1 px line in the control boundary colour. A destructive button is red text on a red tint (`themes-button-destructive-*`) and never a solid red fill. A toggle group, such as UI mode and YAML mode, is the segmented control of D-D13 with the same `themes-tab-*` tokens. Buttons keep the 32 px and 40 px heights of Home Assistant, below the 44 px of AD-056, because pages place them in rows of fixed height. Disabled labels use `disabled-text-color`, because the stock step reached 1.4:1 on its fill (Computed). Several prominent buttons can still appear on one page, because each page sets the role of its buttons.

> Deviation D-D15 (AD-004, AD-061; theme v5.11, 2026-12-29): on the Media page the icons of Home Assistant itself use `state-icon-color` instead of a fixed light blue, pictures follow the corners of their card, a long title keeps its distance from the edge, and the list view is one inset group with 16 px margins and separators that start 16 px from its edge. The button that chooses the player is a secondary button, because it opens a menu and is not the main action. The bar of the player stays solid: content does not scroll under it, and glass is limited to the surfaces of AD-030.

> Deviation D-D16 (AD-012, AD-028, AD-061, AD-062; theme v5.12, 2026-12-29): replaces the resting outline of D-D11 and the separator inset of D-D15. Rows of lists are separated by a 1 px line in `divider-color` that starts at the text and ends at the edge of the card; the last row has none (`themes-list-separator-*`). Menus, navigation, lists with gaps between their rows and lists that draw lines or boxes of their own get no line. The arrow at the end of a row is `secondary-text-color` on every page. At rest, fields use the separator colour for their outline instead of the control boundary, at the request of the owner, because Apple draws text fields with a light line. This line does not reach the 3:1 of AD-012. WCAG 1.4.11 asks for that contrast only where the line is needed to identify the control; here the label inside the field reaches 4.5:1 and identifies it, and focus and error outlines still reach 3:1. The Contrast theme keeps the control boundary. A button in the title of a card keeps 12 px to the content below (`themes-card-header-gap`, AD-028).

**Component specifications.** Every value comes from the active theme; no component gets a value of its own. "Script" marks parts that only `theme-fonts.js` reaches (D17 of the technical requirements). "Fixed" marks parts that Home Assistant hard-codes and that neither a variable nor the script changes.

| Component                                                                                                                            | Inherits from the theme                                                                                                                                                                                        | Font                                                                                                                                                     | Fixed by Home Assistant                                                                                                     |
| ------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Line, bar and statistics charts                                                                                                      | Series `color-1` to `color-54`; grid and axis lines `divider-color`; labels and legend `primary-text-color`; tooltip `card-background-color`                                                                   | Script                                                                                                                                                   | 12 px text, 1.5 px lines                                                                                                    |
| History timeline                                                                                                                     | `state-*-color`, `history-unavailable-color`, `history-unknown-color`                                                                                                                                          | Script                                                                                                                                                   | Black or white label, chosen by luminance                                                                                   |
| Energy graphs, sankey, distribution                                                                                                  | `energy-*-color`, `history-unknown-color` for untracked use, `card-background-color` for label outlines                                                                                                        | Script                                                                                                                                                   | None found                                                                                                                  |
| Gauge                                                                                                                                | Severity `success-color`, `warning-color`, `error-color`, `info-color`; needle and value `primary-text-color`; empty track `primary-background-color`                                                          | Script                                                                                                                                                   | Stroke widths; the empty track reaches about 1.1:1 on a card, and its only variable is the page background                  |
| Bars and progress                                                                                                                    | Fill `primary-color` or status colour; track `ha-bar-background-color`, `ha-progress-bar-track-color`                                                                                                          | Inherited                                                                                                                                                | None found                                                                                                                  |
| Circular slider (climate, humidifier)                                                                                                | Arc `state-*-color`; track `disabled-color`; value `primary-text-color`                                                                                                                                        | Script                                                                                                                                                   | 24 px stroke, track opacity, white handle, 57 px value                                                                      |
| Control sliders and switches (lock, light, cover, fan)                                                                               | `state-*-color`, `disabled-color`; radius `ha-border-radius-md`, `ha-border-radius-lg` or, on tiles, `ha-card-features-border-radius`                                                                          | Script for the state text                                                                                                                                | Thickness, opacity, white handle and active icon; the `control-slider-*` and `control-switch-*` keys have no effect on them |
| Buttons and icon buttons                                                                                                             | `ha-color-fill-*`, `ha-color-on-*`; the round plus and minus buttons `secondary-text-color`; bordered and destructive buttons `themes-button-*`, toggle groups `themes-tab-*` (script)                         | `ha-font-weight-action`; script where the font is inherited                                                                                              | 32 px and 40 px height                                                                                                      |
| Media page and dialog                                                                                                                | Icons, corners, list and title margin `themes-media-*`; player button `themes-button-secondary-*` (script)                                                                                                     | Inherited                                                                                                                                                | Logos of other products; size of tiles; height of the player bar                                                            |
| Dialog titles, sidebar, large values                                                                                                 | `primary-text-color`, `ha-dialog-header-title-*`                                                                                                                                                               | Script                                                                                                                                                   | 36 px state text                                                                                                            |
| Date picker, vacuum area mapper                                                                                                      | `primary-text-color`, `disabled-text-color`                                                                                                                                                                    | `ha-font-body`, `ha-font-body-l`, `ha-font-body-s`                                                                                                       | Hovered range text on `primary-color`                                                                                       |
| Analog clock                                                                                                                         | Hands `primary-text-color`; second hand `ha-color-border-danger-normal`, which follows `error-color`                                                                                                           | Not applicable                                                                                                                                           | Hand widths and shadows                                                                                                     |
| Code editor                                                                                                                          | `code-editor-background-color` (opaque), `codemirror-*`                                                                                                                                                        | Not set by Home Assistant                                                                                                                                | Search field and completion detail in Roboto; shadows                                                                       |
| Map, temperature forecast scale, cover drawing, restart dialog icons                                                                 | Markers, zones and trails follow `color-*` and `primary-color`                                                                                                                                                 | Not checked                                                                                                                                              | Popups, controls and data palettes. Map land and water read `ha-color-map-*`, which the theme does not set yet              |
| Settings tables (dashboards, automations, scenes, scripts, blueprints, devices, entities, helpers, labels, users, tags, Marketplace) | Surface and group rows `ha-data-table-background`; lines `divider-color`; text `primary-text-color`; second line and icons `secondary-text-color`                                                              | `ha-font-family-body`; size, spacing and row height by script from `themes-table-font-size`, `themes-table-letter-spacing` and `themes-table-row-height` | 72 px rows with three lines on phones, full-width lines, 4 percent hover and selection tint                                 |
| Table toolbar and filter pane                                                                                                        | Bar `ha-panel-toolbar-background`; button outlines `ha-assist-chip-outline-color`; search field `ha-color-form-background`                                                                                     | Inherited; button text `ha-chip-label-size`                                                                                                              | 10 px radius of the search field                                                                                            |
| Menus and pickers                                                                                                                    | Surface `card-background-color`; highlight `ha-color-fill-neutral-normal-resting` in menus and `ha-color-fill-neutral-quiet-hover` in lists                                                                    | Inherited                                                                                                                                                | None found                                                                                                                  |
| Integration cards and rows                                                                                                           | Type icons `label-badge-grey`; row icons `ha-color-fill-neutral-loud-resting`; surface `card-background-color`                                                                                                 | Inherited                                                                                                                                                | Title size; quality scale icon colours                                                                                      |
| Settings overview, areas, people, updates, repairs, logs                                                                             | `ha-card-*`, `primary-text-color`, `secondary-text-color`, `divider-color`                                                                                                                                     | Inherited                                                                                                                                                | Coloured icon circles with white icons; card title spacing                                                                  |
| State and action tools                                                                                                               | Rows `primary-background-color` and `table-row-alternative-background-color`; links `primary-color`                                                                                                            | Inherited                                                                                                                                                | None found                                                                                                                  |
| Text fields, text areas, selects, pickers, date and time fields, label and chip fields, upload area                                  | Fill `ha-color-form-background`; shape and outline `themes-field-*` (script); resting outline `divider-color`                                                                                                  | Inherited                                                                                                                                                | 56 px height, label inside the field                                                                                        |
| Notification drawer, toasts                                                                                                          | `themes-notifications-*`, `themes-toast-*` (script); toast surface `ha-color-neutral-10`                                                                                                                       | Inherited                                                                                                                                                | Full-width square toast on phones                                                                                           |
| Calendar page and card                                                                                                               | Grid `card-background-color`, lines `divider-color`, events `color-*`; page shape, event tint and text sizes `themes-calendar-*` (script)                                                                      | Inherited                                                                                                                                                | 4 px corners of events; event text size on narrow calendars                                                                 |
| Tabs                                                                                                                                 | Track, segment, label and margin `themes-tab-*` (script)                                                                                                                                                       | Inherited; label `themes-tab-active-weight`                                                                                                              | Height and padding per page; bottom bar on phones                                                                           |
| Lists of rows (Settings, Profile, hardware pages, dialogs)                                                                           | Lines `themes-list-separator-*`; arrow `themes-list-chevron-color` (script)                                                                                                                                    | Inherited                                                                                                                                                | Row height per page                                                                                                         |
| Clickable list rows without side padding                                                                                             | `themes-row-padding-inline` (script); highlight as in menus and pickers                                                                                                                                        | Inherited                                                                                                                                                | 8 px corners of the highlight                                                                                               |
| Custom panels of other integrations                                                                                                  | Wallpaper `ha-panel-background`; radius `themes-field-border-radius`, `themes-panel-button-border-radius` (script)                                                                                             | Set by the panel                                                                                                                                         | Everything else the panel draws, such as its card outlines                                                                  |
| Framed apps with the component library of Home Assistant                                                                             | Bars `app-header-*`; cards `ha-card-border-radius`, `ha-card-border-color`; buttons `ha-border-radius-pill`, `themes-button-secondary-*`; status colours, corners, text sizes and shadows `ha-*` (script, D19) | `ha-font-family-body`, `ha-font-family-code` (script)                                                                                                    | Set by the app: icon sizes, heights of dialog bars, syntax colours of code editors                                          |
| Framed apps with their own palettes, Materialize parts and the Ace editor                                                            | Page, card, line and text colours; bars `app-header-*`; buttons `ha-border-radius-pill`; dialogs `ha-dialog-*`; code `codemirror-*` (script, D24)                                                              | `ha-font-family-body`, `ha-font-family-code` (script)                                                                                                    | Set by the app: larger text sizes (least sizes from `themes-app-caption-size` and `themes-app-code-size`, D25), spacing, icons and shadows of floating parts                                                         |
| Help icons, Assist chat code                                                                                                         | `ha-help-tooltip-color`                                                                                                                                                                                        | `code-font-family` for code                                                                                                                              | None found                                                                                                                  |

The rows were read in the source of frontend 20261125.7. Charts, gauges, circular and tile sliders, buttons, dialogs and the clock were also checked in a browser on 20261125.6; the other rows were checked in source only. For theme v5.4 the list pages were checked in a browser on frontend 20261125.6, Marketplace with made-up data; help icons and Assist chat code were checked in source only. For theme v5.5 the settings tables were measured in a browser on frontend 20261125.5, whose table and chip code is the same as in 20261125.7; of Marketplace, Discover was measured with made-up data and the table through its shared component.

> Assumption A-D04: The translucency, blur and saturation values are Project choices tuned to resemble iOS 26 bars, because Apple publishes no blur radius or opacity for its materials (A04), and they are reviewed against device screenshots.

### Motion

Apple asks for purposeful motion that is optional, brief and never the only carrier of information, and with Reduce Motion on it asks for fewer zooms and bounces and for fades instead of movement (A06, A12). SwiftUI's default animation is a critically damped spring with a response of 0.55 s, and duration-based springs default to 0.5 s with bounce values of 0 for smooth, 0.15 for snappy and 0.3 for bouncy (A14). CSS cannot run those springs, so the project approximates them with cubic-bezier curves.

| Use                        | Duration | CSS timing function              | Provenance     |
| -------------------------- | -------- | -------------------------------- | -------------- |
| Switch, chip, button press | 200 ms   | `cubic-bezier(0.32, 0.72, 0, 1)` | Project choice |
| Tile state change          | 250 ms   | `cubic-bezier(0.32, 0.72, 0, 1)` | Project choice |
| Dialog and sheet enter     | 350 ms   | `cubic-bezier(0.32, 0.72, 0, 1)` | Project choice |
| Dialog and sheet exit      | 250 ms   | `cubic-bezier(0.4, 0, 1, 1)`     | Project choice |

| ID     | Priority | Rule                                                                                                                                              | Rationale                                                        | Enforcement |
| ------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- | ----------- |
| AD-036 | Must     | Motion durations are at most 350 ms and the theme animates only opacity, transform and colour.                                                    | Apple asks for brief feedback and no waiting on animation (A06). | Review      |
| AD-037 | Must     | The animation duration variables are left to Home Assistant, which sets them to 1 ms for reduced motion, and the theme adds no motion of its own. | Overriding them removes the reduced-motion collapse (TH-018).    | Review      |
| AD-038 | Must     | Nothing in the theme depends on animation to convey a state change.                                                                               | Motion must not be the only carrier of information (A06).        | Review      |

### Iconography

The Home app uses SF Symbols, which a web theme cannot load, and Home Assistant draws its icons from Material Design Icons. The theme therefore sets icon colour, size and container and leaves the glyph shapes to Home Assistant.

| ID     | Priority | Rule                                                                                                                                   | Rationale                                                                     | Enforcement      |
| ------ | -------- | -------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------- | ---------------- |
| AD-039 | Must     | The theme does not replace Home Assistant icons with copies of SF Symbols and does not ship icon fonts.                                | SF Symbols are licensed for Apple platforms and fonts are forbidden (AD-003). | Review           |
| AD-040 | Should   | Dashboard configuration guides prefer outline icons for inactive states and filled icons for active states, as Apple does in tab bars. | Filled symbols mark the selected or active item (A15).                        | Documentation    |
| AD-041 | Must     | A glyph that carries meaning alone uses the ink colour of its state and reaches 3:1 against its surface.                               | Non-text contrast applies to icons (TR-A11Y-02).                              | Contrast checker |

### Accessibility

Apple uses WCAG AA values: 4.5:1 for text up to 17 pt, 3:1 from 18 pt and for bold text, and a design target of 7:1 for small custom text in dark mode (A12, A16). It asks for text enlargement of at least 200 percent, for no reliance on colour alone, and for variants that respond to Increase Contrast, Reduce Transparency and Bold Text (A12).

| ID     | Priority | Rule                                                                                                                                                | Rationale                                                                                  | Enforcement                |
| ------ | -------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ | -------------------------- |
| AD-042 | Must     | Every text and background pair reaches 4.5:1, and every glyph, boundary and focus ring reaches 3:1, in light, dark and the high-contrast theme.     | This matches Apple's AA guidance and TR-A11Y-01 and TR-A11Y-02 (A12).                      | Contrast checker           |
| AD-043 | Must     | The focus ring is a 2 px outline in the accent colour with a 2 px offset and is visible on every surface.                                           | Visible focus is required by WCAG 2.2 and is set through `ha-color-focus` (surface table). | axe, keyboard test         |
| AD-044 | Must     | Layouts remain usable at 200 percent text zoom, and rows grow and wrap instead of truncating essential text.                                        | Apple supports sizes up to the largest Accessibility size (A11, A12).                      | Rendered test              |
| AD-045 | Must     | When the user turns on Reduce Transparency, the glass surfaces resolve to solid card colours.                                                       | Apple glass variants change with Reduce Transparency (A04).                                | Documentation, device test |
| AD-046 | Should   | The theme documents that Home Assistant has no per-theme switch for Reduce Transparency, so the high-contrast theme uses solid surfaces throughout. | A pure YAML theme cannot read the media query (TR-ARC-01).                                 | README                     |

> Assumption A-D05: Home Assistant themes cannot apply `prefers-reduced-transparency` or `prefers-contrast`, so the high-contrast theme is a separate named theme that users select, and this is confirmed in the first rendering test.

## Apple Home App Patterns

The Home app shows a home as sections of tiles: category and status controls at the top, then favourite accessories, cameras, scenes and one section per room. Home Assistant has no section model, so these patterns are reproduced with dashboard layout and card choices that the README documents, and the theme supplies the surface, shape, type and colour (A02, A-D02).

| Apple Home pattern                   | What the theme does                                                                 | What the dashboard author does                             | Fidelity     |
| ------------------------------------ | ----------------------------------------------------------------------------------- | ---------------------------------------------------------- | ------------ |
| Accessory tile                       | Rounded card, solid surface, coloured glyph disc when active, neutral when inactive | Uses the tile card with name and state text                | Close        |
| Tile active state                    | Ink-coloured glyph, 16 percent tint disc, state text in secondary label             | Sets the tile to show the state                            | Close        |
| Room sections with large titles      | Title 3 or Title 2 heading style with 8 px gap below                                | Uses heading cards per area                                | Partial      |
| Status summary chips                 | Capsule chip with glyph and count                                                   | Uses badges for lights, climate, security, media and water | Partial      |
| Scenes                               | Same tile shape with a distinct glyph                                               | Uses tile cards for scenes                                 | Partial      |
| Camera tile                          | Picture radius equal to the card radius, no overlay on the image                    | Uses picture cards without covering text                   | Close        |
| Long-press detail with large control | Dialog surface, capsule slider, large title                                         | Uses the more-info dialog                                  | Partial      |
| Floating tab bar                     | Not reproduced, because the sidebar and header belong to Home Assistant             | Uses the sidebar and optional views as tabs                | Not possible |
| Siri and voice setup flows           | Not applicable                                                                      | None                                                       | Not possible |

| ID     | Priority | Rule                                                                                                                                                  | Rationale                                                                       | Enforcement     |
| ------ | -------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- | --------------- |
| AD-047 | Must     | Interface text in documentation and samples uses Home app terms: home, room, zone, accessory, scene, automation, and never service or characteristic. | HomeKit guidance bans internal object terms and asks for scene (A02).           | Review          |
| AD-048 | Must     | The tile card shows the accessory name in Headline and the state in Subheadline with the secondary label colour.                                      | This is the two-line tile text pattern of the Home app (Project choice, A-D02). | Review          |
| AD-049 | Must     | Camera pictures are not overlaid by chrome, and the theme sets no overlay colour on picture elements.                                                 | HomeKit guidance says not to block camera images (A02).                         | Rendered review |
| AD-050 | Should   | A tile that is unavailable is shown with the inactive colour, a dashed or struck glyph where the card allows it, and the text Unavailable.            | The Home app shows a No Response state in text (Project choice).                | Rendered review |
| AD-051 | Should   | The theme documentation names the Apple Home app as a source of inspiration on first mention and Home app afterwards, without logos.                  | HomeKit branding guidance on naming and prominence (A02).                       | Review          |

The sample shows the card and tile surfaces for both modes.

```yaml
home-glass:
  ha-card-border-radius: "20px"
  ha-card-border-width: "0px"
  ha-card-box-shadow: "none"
  ha-picture-border-radius: "20px"
  modes:
    light:
      primary-background-color: "#F2F2F7"
      lovelace-background: "#F2F2F7"
      ha-panel-background: "#F2F2F7"
      card-background-color: "#FFFFFF"
      ha-card-background: "#FFFFFF"
      primary-text-color: "#000000"
      secondary-text-color: "#6C6C70"
      divider-color: "#C6C6C8"
      state-active-color: "#1A60DD"
      state-inactive-color: "#6C6C70"
      state-light-active-color: "#A16A00"
      state-climate-heat-color: "#C55300"
      state-climate-cool-color: "#007EAE"
      state-lock-locked-color: "#008932"
      state-lock-unlocked-color: "#E9152D"
      state-media_player-playing-color: "#564ADE"
      app-theme-color: "#F2F2F7"
    dark:
      primary-background-color: "#000000"
      lovelace-background: "#000000"
      ha-panel-background: "#000000"
      card-background-color: "#1C1C1E"
      ha-card-background: "#1C1C1E"
      primary-text-color: "#FFFFFF"
      secondary-text-color: "#98989F"
      divider-color: "#38383A"
      state-active-color: "#0091FF"
      state-inactive-color: "#98989F"
      state-light-active-color: "#FFD600"
      state-climate-heat-color: "#FF9230"
      state-climate-cool-color: "#3CD3FE"
      state-lock-locked-color: "#30D158"
      state-lock-unlocked-color: "#FF4245"
      state-media_player-playing-color: "#6D7CFF"
      app-theme-color: "#000000"
```

The card border is zero and the shadow is none because Apple separates grouped cards by surface tone and not by outline in both appearances (A07); the high-contrast theme restores a 1 px border in the control boundary colour.

## Component Specifications

Apple's guidelines give behaviour for each component and few numbers, so the table states the behaviour as rules and keeps the sizes in the token samples as Secondary or Project choice values (A09 to A16).

| ID     | Priority | Rule                                                                                                                                                                       | Rationale                                                                               | Enforcement      |
| ------ | -------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- | ---------------- |
| AD-052 | Must     | The switch is a capsule of 51 by 31 px with a 27 px white thumb, a green checked track and a grey unchecked track.                                                         | The 51 by 31 pt size is the long-cited iOS switch size, Secondary and unverified (A09). | Rendered review  |
| AD-053 | Must     | A switch has a 1 px boundary of `#86868B` unchecked and `#008932` checked in light mode, and `#8E8E93` and `#4AD968` in dark mode.                                         | The standard fills reach only 1.2:1 to 2.2:1 against the surface (computed), below 3:1. | Contrast checker |
| AD-054 | Must     | A switch is used only inside a list row, and outside lists a toggle button with an icon and a changed background is used.                                                  | Apple reserves the switch style for list rows (A09).                                    | Review           |
| AD-055 | Must     | The slider has a 4 px or thicker filled track in the accent colour from minimum to thumb, a white capsule thumb with a 1 px boundary, and no value label inside the track. | Apple fills the track to the thumb and gives no track size (A09).                       | Rendered review  |
| AD-056 | Must     | At most one prominent button appears in a view, and it uses the accent fill with white text, a capsule shape and a 44 px minimum height.                                   | Apple limits prominent buttons and sets a 44 pt hit region (A09).                       | Review           |
| AD-057 | Must     | A destructive button uses the red ink colour as text on a tinted or plain background and is never the prominent button.                                                    | Apple forbids a prominent destructive default (A09).                                    | Review           |
| AD-058 | Must     | Dialogs have a title, an optional message and at most three buttons, with verbs as button text and Cancel on the leading side.                                             | Apple alert and sheet guidance (A10, A11).                                              | Review           |
| AD-059 | Should   | Dialogs that act as sheets show a grabber on narrow screens and have a corner radius of 28 px.                                                                             | Apple resizable sheets include a grabber and use larger radii (A10).                    | Rendered review  |
| AD-060 | Must     | Chips and segmented controls use a quaternary-fill trough, a capsule selected segment with the card surface colour, and at most five segments on a phone.                  | Apple limits segments to about five on iPhone (A10).                                    | Review           |
| AD-061 | Must     | List rows are at least 44 px high, separated by 1 px separators inset from the leading text edge, with no outer borders.                                                   | Apple grouped lists use inset separators and generous rows (A10).                       | Rendered review  |
| AD-062 | Must     | Input fields have a 12 px radius, a quaternary-fill background, a visible placeholder of at least 4.5:1 contrast and an accent focus ring.                                 | Placeholder text is still text for contrast (WCAG 1.4.3).                               | Contrast checker |
| AD-063 | Must     | Section headers use Footnote size in the secondary label colour in title case, and not forced uppercase.                                                                   | Apple's iOS 26 section headers are title case (A03).                                    | Review           |
| AD-064 | Must     | The header title uses the large title that collapses on scroll where the page supports it and is shorter than 15 characters.                                               | Apple toolbar guidance (A10).                                                           | Review           |
| AD-065 | Must     | The sidebar selection uses an accent tint capsule with accent text and glyph, and unselected items use the primary label colour.                                           | Tab and sidebar selection uses the accent colour (A15).                                 | Rendered review  |

The sample shows the switch, slider and button tokens for both modes.

```yaml
home-glass:
  ha-switch-width: "51px"
  ha-switch-size: "31px"
  ha-switch-thumb-size: "27px"
  ha-button-border-radius: "var(--ha-border-radius-pill)"
  ha-slider-thumb-color: "#FFFFFF"
  modes:
    light:
      ha-switch-background-color: "rgba(120, 120, 128, 0.16)"
      ha-switch-border-color: "#86868B"
      ha-switch-checked-background-color: "#34C759"
      ha-switch-checked-border-color: "#008932"
      ha-switch-thumb-background-color: "#FFFFFF"
      ha-switch-checked-thumb-background-color: "#FFFFFF"
      ha-slider-indicator-color: "#1A60DD"
      ha-color-fill-primary-loud-resting: "#1A60DD"
      ha-color-on-primary-loud: "#FFFFFF"
      ha-color-focus: "#1A60DD"
    dark:
      ha-switch-background-color: "rgba(120, 120, 128, 0.32)"
      ha-switch-border-color: "#8E8E93"
      ha-switch-checked-background-color: "#30D158"
      ha-switch-checked-border-color: "#4AD968"
      ha-switch-thumb-background-color: "#FFFFFF"
      ha-switch-checked-thumb-background-color: "#FFFFFF"
      ha-slider-indicator-color: "#0091FF"
      ha-color-fill-primary-loud-resting: "#1E6EF4"
      ha-color-on-primary-loud: "#FFFFFF"
      ha-color-focus: "#5CB8FF"
```

## Widgets and Dashboard Cards

Apple's widget guidance applies to the dashboard because a Home Assistant card is a glanceable tile like a widget: it prefers glanceable content, a 16 pt margin, text of at least 11 pt, system fonts and semantic colours, and it gives full-colour, tinted and vibrant appearances (A13). The theme implements the full-colour appearance in light and dark and offers the high-contrast theme as the nearest equivalent of the tinted and vibrant modes.

| ID     | Priority | Rule                                                                                                                                                      | Rationale                                                            | Enforcement   |
| ------ | -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- | ------------- |
| AD-066 | Must     | Card content has a 16 px margin, or 11 px when it groups buttons or shapes, and text is never smaller than 11 px.                                         | These are Apple widget margins and the widget text floor (A13).      | Rendered test |
| AD-067 | Must     | A card shows one primary piece of information that reads at a glance, and the documentation advises authors to split dense cards.                         | Apple asks for glanceable, not app-like, widgets (A13).              | Review        |
| AD-068 | Should   | A card that acts as a control offers a toggle or button only for a simple action and leaves other actions to the more-info dialog.                        | Apple limits widget interactivity to simple actions (A13).           | Review        |
| AD-069 | Must     | Controls that touch security, such as locks and alarm panels, are shown with the locked and unlocked text and need a confirmation in the dashboard setup. | Apple requires authentication for security-affecting controls (A13). | README        |
| AD-070 | Should   | A tile that has a numeric value uses tabular figures where the font allows it, so values do not shift width.                                              | Stable numbers keep a glanceable layout steady.                      | Review        |

## Verification

Each rule above is checked by the contrast checker, the validator, the render harness or review, as its Enforcement column states, and the planned coverage manifest lists every variable that this document sets (TH-020).

The render harness and the coverage manifest are not built (D10 of the technical requirements). Until they exist, `tests/test_theme_packs.py` checks values and contrast, `domain/validation.py` checks the file rules, and review covers the rest. The samples below show the planned checks.

The sample shows a Python check that the palette pairs of this document reach their ratios, in the style of the coding instructions.

```python
from dataclasses import dataclass

MIN_TEXT = 4.5
MIN_UI = 3.0


@dataclass(frozen=True)
class Pair:
    name: str
    foreground: str
    background: str
    minimum: float


def _channel(value: int) -> float:
    """Return the linear sRGB channel for the WCAG 2.2 luminance formula."""
    scaled = value / 255
    return scaled / 12.92 if scaled <= 0.04045 else ((scaled + 0.055) / 1.055) ** 2.4


def luminance(hex_color: str) -> float:
    """Return the relative luminance of a six-digit hex colour."""
    red, green, blue = (int(hex_color[i : i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * _channel(red) + 0.7152 * _channel(green) + 0.0722 * _channel(blue)


def ratio(foreground: str, background: str) -> float:
    """Return the WCAG 2.2 contrast ratio of two colours."""
    high, low = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (high + 0.05) / (low + 0.05)


PAIRS = (
    Pair("light secondary text on card", "#6C6C70", "#FFFFFF", MIN_TEXT),
    Pair("light accent on page background", "#1A60DD", "#F2F2F7", MIN_TEXT),
    Pair("light button text", "#FFFFFF", "#1A60DD", MIN_TEXT),
    Pair("light control boundary on page background", "#86868B", "#F2F2F7", MIN_UI),
    Pair("dark secondary text on elevated surface", "#98989F", "#2C2C2E", MIN_TEXT),
    Pair("dark accent on card", "#0091FF", "#1C1C1E", MIN_TEXT),
    Pair("dark light-state glyph on card", "#FFD600", "#1C1C1E", MIN_UI),
)


def failing_pairs() -> list[str]:
    """Return the names of the pairs below their minimum ratio."""
    return [pair.name for pair in PAIRS if ratio(pair.foreground, pair.background) < pair.minimum]
```

The sample shows a rendered check that the tile radius, the minimum hit region and the absence of external requests hold on a themed dashboard.

```typescript
import { expect, test } from "@playwright/test";

test("themed tiles keep the radius and the 44 px hit region", async ({
  page,
}) => {
  await page.goto("/lovelace/0");
  const tile = page.locator("hui-tile-card ha-card").first();
  await expect(tile).toHaveCSS("border-top-left-radius", "20px");
  const box = await page.locator("ha-switch").first().boundingBox();
  expect(box?.height ?? 0).toBeGreaterThanOrEqual(31);
  const row = await page.locator("ha-settings-row").first().boundingBox();
  expect(row?.height ?? 0).toBeGreaterThanOrEqual(44);
});
```

```yaml
# Non-compliant: Apple's standard yellow as the only light-mode state colour,
# a blur above the limit on a card, and a remote font.
home-glass:
  state-light-active-color: "#FFCC00"
  ha-card-backdrop-filter: "blur(60px)"
  ha-font-family-body: "url(https://example.com/sf.woff2)"
```

## Open Items and Assumptions

- The Apple Home app tile size, tile radius, category colours, camera tile layout and long-press detail layout are unverified and need device screenshots (A-D02).
- The Secondary neutral values in the semantic table need a check against a current iOS simulator with Increase Contrast on (A07, A08).
- The switch, slider and row sizes are Secondary or Project choice values and need confirmation against Apple's design resources (A09).
- The `ha-card-backdrop-filter` name appears in three files of the frontend source on 2026-12-08, but the theme does not use it because AD-031 keeps glass out of cards, and the validator warns on any use (A-D01).
- The default text size is 17 px (AD-020), but the sample sets `ha-font-size-m` to 15 px and `ha-font-size-l` to 17 px, and Home Assistant draws body text at `ha-font-size-m`. The packaged theme keeps 15 px and also uses 15 px for the tile name (D-D05); the owner decides whether `ha-font-size-m` becomes 17 px.
- TR-VAL-02 rejects any value that contains a semicolon, so a `data:image/png;base64` payload cannot be used and inline images must be percent-encoded `data:image/svg+xml`.
- The thumb boundary of the slider (AD-055) and the 51 by 31 px switch (AD-052) depend on frontend variables that exist, but the rendered result is unconfirmed until the render harness runs against a Home Assistant instance.
- The behaviour of the Home Assistant companion apps with these variables is not confirmed and is tested on devices (Assumption A03 of the technical requirements).

## References and Sources

Each entry lists title, publisher, year and URL; Apple pages were read as the JSON backing data of the page on 2026-12-08, and the Home Assistant sources are those of the coding instructions with the references R01 to R52 unchanged.

**Apple sources**

- A01 Human Interface Guidelines, Apple, 2026, https://developer.apple.com/design/human-interface-guidelines
- A02 HomeKit, Apple, 2026, https://developer.apple.com/design/human-interface-guidelines/homekit
- A03 Designing for iOS and Adopting Liquid Glass, Apple, 2025, https://developer.apple.com/documentation/technologyoverviews/adopting-liquid-glass
- A04 Materials, Apple, 2025, https://developer.apple.com/design/human-interface-guidelines/materials
- A05 Get to know the new design system, WWDC25 session 356, Apple, 2025, https://developer.apple.com/videos/play/wwdc2025/356/
- A06 Motion, Apple, 2026, https://developer.apple.com/design/human-interface-guidelines/motion
- A07 Color, Apple, 2026, https://developer.apple.com/design/human-interface-guidelines/color
- A08 Dark color cheat sheet, Sarunw, 2019, https://sarunw.com/posts/dark-color-cheat-sheet/
- A09 Toggles, Sliders and Buttons, Apple, 2025, https://developer.apple.com/design/human-interface-guidelines/toggles and https://developer.apple.com/design/human-interface-guidelines/sliders and https://developer.apple.com/design/human-interface-guidelines/buttons
- A10 Sheets, Alerts, Segmented controls, Toolbars, Lists and tables, Apple, 2026, https://developer.apple.com/design/human-interface-guidelines/sheets and https://developer.apple.com/design/human-interface-guidelines/alerts and https://developer.apple.com/design/human-interface-guidelines/segmented-controls and https://developer.apple.com/design/human-interface-guidelines/toolbars and https://developer.apple.com/design/human-interface-guidelines/lists-and-tables
- A11 Typography, Apple, 2026, https://developer.apple.com/design/human-interface-guidelines/typography
- A12 Accessibility, Layout and Dark Mode, Apple, 2026, https://developer.apple.com/design/human-interface-guidelines/accessibility and https://developer.apple.com/design/human-interface-guidelines/layout and https://developer.apple.com/design/human-interface-guidelines/dark-mode
- A13 Widgets and Controls, Apple, 2026, https://developer.apple.com/design/human-interface-guidelines/widgets and https://developer.apple.com/design/human-interface-guidelines/controls
- A14 SwiftUI Animation and Spring, Apple, 2026, https://developer.apple.com/documentation/swiftui/animation/default and https://developer.apple.com/documentation/swiftui/spring
- A15 Tab bars and Sidebars, Apple, 2026, https://developer.apple.com/design/human-interface-guidelines/tab-bars and https://developer.apple.com/design/human-interface-guidelines/sidebars
- A16 Meet Liquid Glass, WWDC25 session 219, Apple, 2025, https://developer.apple.com/videos/play/wwdc2025/219/
- A17 iOS interface measurements, screens.guide, 2026, https://screens.guide/guide

**Home Assistant sources**

- R01 and R04 to R10, R16 and R18 of the coding instructions, with the Home Assistant frontend documentation for switch, slider, button, tooltip and card tokens read through Context7 on 2026-12-08, https://github.com/home-assistant/frontend

The references are reviewed at each major iOS release and at each monthly Home Assistant release, and an entry is updated or replaced when a source changes edition or is superseded.

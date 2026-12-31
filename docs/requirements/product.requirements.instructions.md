# Product Requirements — Home Assistant Themes

| Item     | Value                                                                           |
| -------- | ------------------------------------------------------------------------------- |
| Version  | 1.0                                                                             |
| Date     | 2026-12-31                                                                      |
| Owner    | Maintainer of the home-assistant-themes repository                              |
| Status   | Draft for owner review                                                          |
| Baseline | Release 1.10.0, verified against the source code and its tests                  |

## Executive Summary

Home Assistant Themes is a free, open-source custom integration for Home Assistant. It installs packaged interface themes and lets an administrator choose one theme for the whole interface, including pages that ordinary theme files do not reach. It ships one theme pack, NTHome Liquid Glass, in an everyday and an increased-contrast variant, each with a light and a dark mode.

The product serves people who run Home Assistant at home and want one calm, readable look on every page without editing files or adding other frontend tools. It also serves household members who only use the interface, and people who need stronger contrast.

The product exists to show that a theme can be complete, accessible and private at the same time. It makes no network request, stores no credentials and collects no telemetry, which matches the privacy values of the Home Assistant community (E02).

This document describes the product at a high level. It is derived from the features in release 1.10.0 and from the existing requirement documents. It supports two decisions: which capabilities the product must keep, and what belongs to its scope. Product requirements carry the identifiers PR-01 to PR-25, and each one states whether it is built, open or planned. Dashboards are part of the scope and are planned for a later release. By decision of the owner, this document sets no target values, deadlines or roadmap.

### Product Vision

Every person in a home sees one clear, consistent and readable Home Assistant interface, whichever page, card or app they open. One choice by the administrator is enough, nobody has to edit a file, and nothing about the home leaves the home. Ready-made dashboards in the same look will follow.

### Product Strategy Alignment

The product is a community project without a commercial goal. The strategic objectives below come from the existing requirement documents and the behaviour of the product.

| Strategic objective                   | How the product contributes                                                       | Measure                                             | Evidence                                      |
| ------------------------------------- | --------------------------------------------------------------------------------- | --------------------------------------------------- | --------------------------------------------- |
| Theme the full interface              | Theme variables plus three local scripts cover pages, dialogs, charts and apps    | Share of listed surfaces with a rendered test       | Theme technical requirements, TR-COV and D13 to D22 |
| Stay current with Home Assistant      | Tests run on the pinned stable release and on the beta                            | Days from a stable release to a compatible version  | Theme technical requirements, D14             |
| Be trusted                            | Validated files, no network access, attested releases                             | Open high-severity findings at release              | `SECURITY.md`, release workflow               |
| Be readable for everyone              | Contrast tests and a separate Contrast theme                                      | Contrast pairs that pass in every mode              | `tests/test_theme_packs.py`                   |
| Offer ready-made dashboards           | Optional dashboards that use the same look and only native cards                  | Dashboards shipped                                  | Owner decision of 2026-12-31                  |
| Keep maintenance low                  | Themes are data files, scripts hold no visual value of their own                  | Files changed to add a theme                        | Theme technical requirements, D7 and D20      |

> Assumption PA-01: These objectives are inferred from the project documents, because the owner has not published a separate strategy.

### Product Value Proposition

For administrators, the product replaces manual theme setup with a choice in the user interface that applies to every user. For household members, it gives one consistent look on every page. For people with low vision, it offers a Contrast theme with solid surfaces and 7:1 text. Unlike theme files alone, it also reaches fonts, charts, tables, tabs, lists and framed apps, and it does so without card-mod or remote files.

| Aspect                         | Home Assistant Themes                             | iOS Themes (E05)                           | Catppuccin (E06)                      | Liquid Glass by studio-prisma (E07)     |
| ------------------------------ | ------------------------------------------------- | ------------------------------------------ | ------------------------------------- | --------------------------------------- |
| Form of delivery               | Custom integration                                | Theme files                                | Theme files                           | Theme file                              |
| Where the theme is chosen      | Setup form, options or entity, for all users      | User profile or action                     | User profile                          | User profile or dashboard view          |
| Light and dark                 | Both modes in one theme                           | Separate light and dark theme names        | Four flavours                         | Separate variants, automatic one experimental |
| Reach beyond theme variables   | Three bundled local scripts                       | Not stated                                 | Not stated                            | Optional card-mod snippets              |
| Stated contrast target         | 4.5:1 text, 7:1 in the Contrast theme             | Not stated                                 | Not stated                            | WCAG AA for the dark variants           |
| Remote files                   | None, enforced by validation                      | Background images from GitHub by default   | Not stated                            | Optional local background pack          |

The comparison uses what each project states on its public page on 2026-12-31. "Not stated" means that the page read does not mention the aspect, not that the capability is missing.

### Market Opportunity & Problem Statement

**Problem.** Home Assistant documents only a small set of theme variables and says that the behaviour of others can change between releases (E01). Many themes therefore style dashboards but leave settings pages, dialogs, charts and apps in the default look, or break after an update. A user must also edit configuration, reload themes and select the theme in each profile. The author of a comparable theme reports that recent changes to form controls and dialogs broke many older themes (E07).

**Market size.** The figures below count installations, not revenue, because the product is free.

| Level                               | Estimate                          | Basis                                                                                     |
| ----------------------------------- | --------------------------------- | ----------------------------------------------------------------------------------------- |
| Total addressable market            | More than 2 million installations | Active Home Assistant installations in 2025, up 28 percent on the year before (E02)       |
| Measured installations              | 785,605 installations             | Installations that share analytics, read on 2026-12-31; fewer than a fourth opt in (E03) |
| Serviceable and obtainable market   | Not known                         | No source for the share of users who install themes was found                             |

> Assumption PA-02: The number of users who install custom themes is unknown. Repository stars of comparable themes, 897 for iOS Themes and 525 for Catppuccin on 2026-12-31, show interest but not use (E05, E06).

**Opportunity.** The Home Assistant Marketplace, which grew out of HACS, now offers custom integrations inside Home Assistant and lets an integration ship its own frontend code (E08, E09). A theme product can therefore be installed and configured like any other integration.

## Product Objectives

Each objective below names what success means and how it is measured. Baselines come from release 1.10.0. Target values and deadlines are left out by decision of the owner.

### Business Objectives

| ID    | Objective                             | Metric                                                                 | Baseline on 2026-12-31                       | Owner      |
| ----- | ------------------------------------- | ---------------------------------------------------------------------- | -------------------------------------------- | ---------- |
| BO-01 | Keep every release verified           | Releases published with all required checks passing                    | All gates pass on 1.10.0                     | Maintainer |
| BO-02 | Prove interface coverage by rendering | Themeable surfaces with an automated rendered test in light and dark   | None, only manual checks and data tests      | Maintainer |
| BO-03 | Follow Home Assistant                 | Days from a stable release to a compatible version or known-issue note | Not measured                                 | Maintainer |
| BO-04 | Be listed in the Marketplace          | Catalogue pull request accepted                                        | Not confirmed                                | Maintainer |
| BO-05 | Offer a real choice of themes         | Theme packs shipped                                                    | 1 pack with 2 themes                         | Maintainer |
| BO-06 | Offer ready-made dashboards           | Dashboards shipped                                                     | None                                         | Maintainer |

### User Objectives

| ID    | User goal                                                       | Measurable outcome                                                                                  | State   | Persona             |
| ----- | --------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- | ------- | ------------------- |
| UO-01 | I want to change the look of the whole interface in one place   | One selection changes the server theme and the theme in every user profile                          | Built   | Home administrator  |
| UO-02 | I want to install a theme without editing a theme file          | Setup needs one form with one field when the themes folder is already included                      | Built   | Home administrator  |
| UO-03 | I want every page to look alike                                 | No themeable surface in the coverage table keeps a stock colour or font without a recorded reason   | Open    | Household member    |
| UO-04 | I want to read everything without effort                        | Text pairs reach 4.5:1 in the everyday theme and 7:1 in the Contrast theme                          | Built   | Low-vision user     |
| UO-05 | I want to add my own theme safely                               | One YAML file in the packaged folder is enough, and a wrong file is rejected with the broken rule   | Built   | Theme contributor   |
| UO-06 | I want to go back at any time                                   | Choosing the default restores the standard theme, and removal deletes every installed theme file    | Built   | Home administrator  |
| UO-07 | I want a ready-made dashboard without building one              | A dashboard can be switched on in the settings and needs no other tool                              | Planned | Home administrator  |

## Target Market & User Research

No interviews, surveys or usage data exist for this product, and it collects none. The insights rest on desk research of public pages, on the requests recorded in the decision records, and on the behaviour of the code. Confidence is high for product facts, medium for the needs of administrators, and low for the size of each segment.

Three insights shaped the requirements. Users notice the parts that a theme misses more than the parts it covers, which is why most releases since 1.4.0 extended coverage. A theme saved in a user profile outranks the server default, so a server setting alone looks broken to users (D12). Readability problems often appear on hover, in dark mode and on disabled controls, so contrast is tested in those states.

### Market Segmentation

| Segment                         | Definition                                                        | Size    | Needs                                                  | Priority | Rationale                                       |
| ------------------------------- | ----------------------------------------------------------------- | ------- | ------------------------------------------------------ | -------- | ----------------------------------------------- |
| Design-minded administrators    | Run their own Home Assistant and care about its look              | Unknown | Complete look, simple setup, safe updates              | 1        | They install integrations and choose the theme |
| Households with shared screens  | Several people use phones, tablets and wall panels                | Unknown | Consistent look, readable tiles, no training           | 2        | They benefit from the choice of the first group |
| Users who need more contrast    | Have low vision or use screens in bright light                    | Unknown | Solid surfaces, strong edges, high text contrast       | 2        | Few themes state a contrast target              |
| Theme and integration authors   | Build themes, panels or apps for Home Assistant                   | Unknown | Documented tokens, validation, examples                | 3        | They extend the product and its reach           |

Design-minded administrators are the first segment to win, because only an administrator can install the integration and change the theme.

### Personas

The personas are proto-personas. They are hypotheses based on desk research and not on interviews, and their quotes are illustrative.

**Alex, home administrator (primary).** Alex is 30 to 50 years old, runs Home Assistant on a small server, and is confident with settings but not with CSS. Alex updates monthly and dislikes fixing the look after an update. Goals are a coherent interface and a quick way back. Pain points are half-themed pages, manual file edits and profiles that ignore the server theme. Alex has no special accessibility need. Quote: "I want to pick it once and have it right everywhere."

**Sam, household member (primary).** Sam can be of any age, uses the companion app and a wall tablet, and never opens the settings. Goals are to find a device and see its state at a glance. Pain points are cut-off names and a look that changes between pages. Technical skill is basic. Quote: "It should look like one app."

**Robin, low-vision user (primary).** Robin uses larger text and needs strong contrast. Goals are to read states and find the edges of controls. Pain points are translucent surfaces, grey text and colour as the only signal. Technical skill varies. Quote: "If I cannot see the border, I cannot find the button."

**Kim, theme contributor (secondary).** Kim writes themes or integrations, knows YAML and reads the source. Kim needs clear rules, fast feedback and stable tokens.

### Use Cases

```mermaid
flowchart LR
    subgraph s1["Use Cases"]
        n1["UC-1 Install and choose a theme"]
        n2["UC-2 Change the theme"]
        n3["UC-3 Automate the theme"]
        n4["UC-4 Use a personal theme"]
        n5["UC-5 Fix themes that do not load"]
        n6["UC-6 Remove the product"]
        n7["UC-7 Add a theme pack"]
    end
    A(["Home administrator"]) --> n1 & n2 & n3 & n5 & n6
    n1 --> B["Household member"]
    n2 --> B
    n2 --> C["Low-vision user"]
    n4 --> C
    n7 --> D["Theme contributor"]
```

The diagram shows the administrator starting most use cases, household members and low-vision users receiving the result, and the contributor adding packs.

| Use case | Goal                          | Trigger                          | Main flow                                                                                          | Outcome                                                       | Persona            |
| -------- | ----------------------------- | -------------------------------- | -------------------------------------------------------------------------------------------------- | ------------------------------------------------------------- | ------------------ |
| UC-1     | Get a complete theme          | The integration is added         | Choose a theme in the setup form; files are validated, written and loaded; the theme is applied    | Every user sees the theme                                     | Home administrator |
| UC-2     | Change the look               | A different theme is wanted      | Choose a theme in the options, the reconfigure form or the select entity                           | Server theme and all profiles change                          | Home administrator |
| UC-3     | Change the look by rule       | An automation runs               | The automation selects an option of the select entity                                              | The theme changes without a user                              | Home administrator |
| UC-4     | Keep a personal choice        | A user prefers another theme     | The user picks a theme in the profile                                                              | The choice survives restarts until the administrator selects again | Low-vision user |
| UC-5     | Repair the setup              | Themes are installed but unknown | A repair issue explains which line the configuration needs                                         | Themes load after a reload                                    | Home administrator |
| UC-6     | Leave without traces          | The integration is removed       | Installed files and the folder are deleted and themes are reloaded                                 | Only theme names in user profiles remain                      | Home administrator |
| UC-7     | Offer a new theme             | A contributor has a theme file   | Add one YAML file to the packaged themes; validation and tests check it                            | The theme appears in the list of choices                      | Theme contributor  |

### User Journey Map

```mermaid
journey
    title User Journey Map
    section Discover
      Look for a complete theme: 3: Home administrator
      Read what is covered and what is not: 3: Home administrator
    section Install
      Copy the folder and restart: 2: Home administrator
      Add the integration and choose a theme: 5: Home administrator
    section Use
      Open dashboards and settings pages: 5: Home administrator, Household member
      Open an app in a frame: 4: Household member
      Switch to the Contrast theme: 4: Low-vision user
    section Update
      Install a new version and reload the page: 3: Home administrator
      Check pages after a Home Assistant release: 2: Home administrator
```

The journey shows high satisfaction while using the theme and lower scores for installation and updates. The scores are estimates and not survey results.

| Stage    | Pain point                                                        | Opportunity                                              |
| -------- | ----------------------------------------------------------------- | -------------------------------------------------------- |
| Discover | The README holds no screenshots                                   | Add screenshots made with synthetic data                 |
| Install  | The README describes only a manual copy                           | Document the Marketplace link and seek a catalogue entry |
| Use      | Some surfaces cannot be themed                                    | Keep the list of known limits current                    |
| Update   | Interface changes are found by hand                               | Add rendered tests and a drift check                     |

## Product Architecture

The product is a Python integration with four layers, a folder of theme files and three small browser scripts. It uses the standard Home Assistant interfaces for setup, entities, repairs and diagnostics. Details are in the layer architecture requirements, the theme technical requirements and the security architecture requirements, which Appendix B lists.

### Architecture Stack

Area Paths group the strategic themes of the product, and each Area Path is realised by one or more Epics. An Epic is used here in the sense of a significant solution initiative (E10), scaled to a small open-source project.

#### Theme Design

This theme covers what users see: the visual language and its accessible variant. The design is inspired by Apple's published interface guidelines, and the product uses no Apple name, font, logo or icon.

##### Liquid Glass Theme Pack

###### Description

The Epic covers the everyday theme NTHome Liquid Glass. Glass is limited to the header, dialogs, sheets and their scrims, the sidebar is nearly opaque, and cards stay solid. It serves all personas, depends on the variables of the Home Assistant frontend, and excludes remote images and fonts.

| ID    | Requirement                                                                                               | Priority | Status |
| ----- | --------------------------------------------------------------------------------------------------------- | -------- | ------ |
| PR-01 | The product ships an everyday theme with a light and a dark mode in one theme.                            | Must     | Built  |
| PR-02 | The theme uses system font stacks and local values only.                                                  | Must     | Built  |
| PR-03 | Blur is at most 24 px and is never used on cards, tiles, tables or charts.                                | Must     | Built  |

###### Business Outcome Hypothesis

For design-minded administrators who want a modern and calm interface, the Liquid Glass Theme Pack will give every page one visual language unlike themes that style only dashboards, our approach keeps content on solid surfaces and limits glass to navigation and overlays. The leading indicator is the number of reported unthemed surfaces.

##### Increased Contrast Theme

###### Description

The Epic covers NTHome Liquid Glass Contrast, a separate theme with solid surfaces, visible edges and stronger text. It matters because a theme cannot read the accessibility settings of a device, so users need a theme they can choose. It excludes changes to text size, which stays a Home Assistant or browser setting.

| ID    | Requirement                                                                                                   | Priority | Status |
| ----- | ------------------------------------------------------------------------------------------------------------- | -------- | ------ |
| PR-04 | The product ships a Contrast theme with opaque surfaces and no blur on them.                                  | Must     | Built  |
| PR-05 | Text in the Contrast theme reaches 7:1, and text in the everyday theme reaches 4.5:1.                         | Must     | Built  |

###### Business Outcome Hypothesis

For low-vision users who struggle with translucent surfaces and pale lines, the Increased Contrast Theme will make text and control edges easy to find unlike themes without a stated contrast target, our approach tests the contrast of the theme values automatically in both modes. The leading indicator is the share of tested contrast pairs that pass.

#### Interface Coverage

This theme covers how far the look reaches. Theme variables come first, and a local script is used only where a variable cannot reach.

##### Page and Component Styling

###### Description

The Epic covers fonts, charts, tables, fields, tabs, lists, buttons, notifications, toasts, the calendar and the Media page. It serves all personas and depends on component internals of Home Assistant that can change. When a component changes, the affected part returns to its stock look. Login and onboarding pages, the neon map and fixed texts are out of scope because they cannot be themed.

| ID    | Requirement                                                                                                                  | Priority | Status |
| ----- | ---------------------------------------------------------------------------------------------------------------------------- | -------- | ------ |
| PR-06 | The active theme styles page text, charts, tables, fields, tabs, lists, buttons, notifications, the calendar and media pages. | Must     | Built  |
| PR-07 | Every visual value comes from the theme file, and a theme without a value keeps the Home Assistant look.                     | Must     | Built  |
| PR-08 | An automated rendered test covers every themeable surface in light and dark mode.                                            | Should   | Open   |

###### Business Outcome Hypothesis

For household members who move between dashboards, settings and dialogs, Page and Component Styling will make all pages look like one app unlike theme files that end where variables end, our approach reads every value from the active theme and falls back to the stock look. The leading indicator is the rendered coverage of BO-02.

##### Framed App Theming

###### Description

The Epic covers apps and pages that Home Assistant shows in a frame from the same origin. Colours reach every such page. Apps built on the component library of Home Assistant, and apps with a light and a dark palette of their own, also receive fonts, shapes and the light or dark mode. The [feature requirements](./features/framed.app.palettes.feature.requirements.instructions.md) describe the second group. Pages from another host and sandboxed frames are out of scope.

| ID    | Requirement                                                                                                            | Priority | Status |
| ----- | ---------------------------------------------------------------------------------------------------------------------- | -------- | ------ |
| PR-09 | Same-origin framed pages receive the colours of the active theme and follow changes of theme and mode.                 | Must     | Built  |
| PR-10 | Framed apps with the Home Assistant component library also receive fonts, shapes, status colours and mode.             | Should   | Built  |
| PR-26 | Framed apps with a light and a dark palette of their own take the colours, controls, code colours and mode of the theme. | Should   | Built  |

###### Business Outcome Hypothesis

For home administrators who open apps inside Home Assistant, Framed App Theming will remove the visual break between Home Assistant and the app unlike styling rules written for single apps, our approach recognises how an app is built and never an app by name. The leading indicator is the number of rules written for one named app.

##### Custom Cards and Panels

###### Description

The Epic covers popular custom cards and the panels of other integrations. Cards are reached through variables only, and panels receive the wallpaper and the shape of plain fields and buttons. Cards with fixed colours stay as their authors made them.

| ID    | Requirement                                                                                                  | Priority | Status |
| ----- | ------------------------------------------------------------------------------------------------------------ | -------- | ------ |
| PR-11 | Custom cards that read Home Assistant or Mushroom theme variables take the colours of the active theme.      | Should   | Built  |
| PR-12 | Panels of other integrations show the theme wallpaper when they use the plain page colour.                   | Could    | Built  |

###### Business Outcome Hypothesis

For home administrators who combine cards from many authors, Custom Cards and Panels will keep the dashboard coherent unlike a setup with a style snippet for each card, our approach sets the variables that cards already read. The leading indicator is the number of extra frontend tools a user needs.

#### Theme Management

This theme covers how a theme reaches Home Assistant and how people choose it.

##### Theme Installation

###### Description

The Epic covers writing the packaged files, loading them, reporting problems and removing them. The product owns one folder inside the themes folder and never edits the configuration of the user. It depends on the themes folder being included in the frontend configuration.

| ID    | Requirement                                                                                                                       | Priority | Status |
| ----- | --------------------------------------------------------------------------------------------------------------------------------- | -------- | ------ |
| PR-13 | Setup installs the packaged themes into a folder that the product owns and loads them without a further restart.                  | Must     | Built  |
| PR-14 | A repair issue tells the administrator how to include the themes folder when Home Assistant does not load the themes.             | Must     | Built  |
| PR-15 | Removal deletes every installed theme file and leaves the theme choices in user profiles.                                         | Must     | Built  |

###### Business Outcome Hypothesis

For home administrators who do not want to manage theme files, Theme Installation will deliver working themes from one form unlike manual copying and reloading, our approach installs, checks and removes its own files. The leading indicator is the number of configuration edits.

##### Theme Selection

###### Description

The Epic covers the setup form, the options, the reconfigure form and the select entity. A selection sets the server theme for light and dark mode and the theme in every active user profile. Personal choices made afterwards are kept across restarts. Only administrators and automations can change the theme.

| ID    | Requirement                                                                                                                              | Priority | Status |
| ----- | ---------------------------------------------------------------------------------------------------------------------------------------- | -------- | ------ |
| PR-16 | An administrator can choose a shipped theme or the Home Assistant default during setup, in the options, by reconfiguring or by entity.  | Must     | Built  |
| PR-17 | A selection applies to the server default and to every active user profile, and later personal choices survive a restart.               | Must     | Built  |
| PR-18 | A user without administrator rights cannot change the theme through the entity, and the refusal is logged.                              | Must     | Built  |

###### Business Outcome Hypothesis

For home administrators who share Home Assistant with others, Theme Selection will show the chosen theme to every active user at once unlike a server default that saved profiles override, our approach updates the profiles together with the server default. The leading indicator is the number of steps per theme change.

#### Trust and Quality

This theme covers why users can rely on the product.

##### Theme Validation

###### Description

The Epic covers the checks that every theme file passes before it is used. It serves contributors, who receive the broken rule, and administrators, who are protected from unsafe files. It excludes design review, which remains human work.

| ID    | Requirement                                                                                                                          | Priority | Status |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------ | -------- | ------ |
| PR-19 | A theme file with remote content, script, unsafe syntax, duplicate keys or excessive size is rejected before anything is written.   | Must     | Built  |

###### Business Outcome Hypothesis

For theme contributors who want fast and clear feedback, Theme Validation will stop unsafe or broken files before users see them unlike themes that are loaded unchecked, our approach accepts only what the rules allow and names the broken rule. The leading indicator is the share of hostile samples that are rejected.

##### Release Assurance and Support

###### Description

The Epic covers release checks, provenance, diagnostics, the security policy and compatibility with new Home Assistant versions. It serves administrators and the maintainer. Paid support and support for older versions are out of scope.

| ID    | Requirement                                                                                                                      | Priority | Status |
| ----- | -------------------------------------------------------------------------------------------------------------------------------- | -------- | ------ |
| PR-20 | Every release has an attested archive, a software bill of materials and notes with the minimum version and support period.       | Must     | Built  |
| PR-21 | Diagnostics contain no identifying data and no user names.                                                                       | Must     | Built  |
| PR-22 | An automated check reports theme variables that a new Home Assistant release adds, renames or removes.                           | Should   | Open   |

###### Business Outcome Hypothesis

For home administrators who update monthly, Release Assurance and Support will make updates predictable unlike projects without a stated support period, our approach attests each release and tests against the Home Assistant beta. The leading indicator is the delay of BO-03.

#### Dashboards

This theme covers ready-made dashboards that extend the product from how the interface looks to what a page shows. It is planned and not part of release 1.10.0. Two earlier proposals, pull requests 21 and 32, were closed without merging and serve as input.

##### Dashboard Framework

###### Description

The Epic covers a way to ship dashboards as files and to switch each one on or off in the settings. It serves administrators, who decide what appears, and contributors, who add a dashboard without writing code. It depends on the dashboard component of Home Assistant, which has no public interface for publishing a dashboard. Custom cards and other frontend tools are out of scope.

| ID    | Requirement                                                                                                                    | Priority | Status  |
| ----- | ------------------------------------------------------------------------------------------------------------------------------ | -------- | ------- |
| PR-23 | An administrator can switch each shipped dashboard on or off, and every dashboard is off by default.                          | Must     | Planned |
| PR-24 | A dashboard uses native cards only, and a file with a custom card, a remote address or script is rejected.                    | Must     | Planned |
| PR-25 | A faulty dashboard or an address that is already in use affects neither the themes nor the other dashboards.                  | Must     | Planned |

###### Business Outcome Hypothesis

For home administrators who want a useful page without building it card by card, the Dashboard Framework will provide dashboards that can be switched on in the settings unlike dashboards copied from code snippets, our approach ships validated files and native cards only. The leading indicator is the number of extra frontend tools a dashboard needs.

##### Predefined Dashboards

###### Description

The Epic covers the dashboards themselves. The earlier proposals described a security page with cameras, alerts, sirens and sensors. The selection, the content and the order of dashboards are not decided, and a feature requirements document will define them before development starts.

###### Business Outcome Hypothesis

For household members who need the state of the home at a glance, Predefined Dashboards will show the relevant devices in one calm page unlike an automatically generated overview, our approach combines native cards with the look of the theme. The leading indicator is the number of dashboards that work without manual editing.

> Assumption PA-03: PR-23 to PR-25 are derived from the closed proposals. The owner confirmed dashboards as scope on 2026-12-31 and has not yet confirmed these requirements.

### Conceptual Architecture Diagrams

```mermaid
flowchart LR
    subgraph s1["Personas"]
        p1["Home administrator"]
        p2["Household member"]
        p3["Low-vision user"]
        p4["Theme contributor"]
    end
    subgraph s2["Area Paths"]
        a1["Theme Design"]
        a2["Interface Coverage"]
        a3["Theme Management"]
        a4["Trust and Quality"]
        a5["Dashboards<br/>planned"]
    end
    subgraph s3["Technology"]
        t1["Theme packs<br/>YAML files"]
        t2["Frontend scripts<br/>JavaScript modules"]
        t3["Integration<br/>Python, four layers"]
        t4["Release pipeline<br/>GitHub Actions"]
    end
    p1 --> a3 & a4 & a5
    p2 --> a1 & a2 & a5
    p3 --> a1 & a2
    p4 --> a1 & a4
    a1 --> t1
    a2 --> t1 & t2
    a3 --> t3
    a4 --> t3 & t4
    a5 --> t3
```

The diagram maps each persona to the Area Paths that matter most to that persona, and each Area Path to the technology that delivers it.

### Logical Functional Areas

```mermaid
flowchart LR
    n1["Home Assistant Themes"] -- Area Path --> n2["Theme Design"] & n3["Interface Coverage"] & n4["Theme Management"] & n5["Trust and Quality"] & n15["Dashboards"]
    n2 -- Epic --> n6["Liquid Glass Theme Pack"] & n7["Increased Contrast Theme"]
    n3 -- Epic --> n8["Page and Component Styling"] & n9["Framed App Theming"] & n10["Custom Cards and Panels"]
    n4 -- Epic --> n11["Theme Installation"] & n12["Theme Selection"]
    n5 -- Epic --> n13["Theme Validation"] & n14["Release Assurance and Support"]
    n15 -- Epic --> n16["Dashboard Framework"] & n17["Predefined Dashboards"]
```

Each logical functional area is one Area Path of the Architecture Stack and carries the same name. Theme Design and Interface Coverage hold what users see, while Theme Management and Trust and Quality hold how it is delivered and protected. Dashboards is planned.

### Domain Models

```mermaid
erDiagram
    "Theme Pack" ||--|{ "Theme" : "defines"
    "Theme" ||--|{ "Mode" : "has"
    "Mode" ||--|{ "Theme Variable" : "sets"
    "Theme" ||--o{ "Theme Variable" : "sets for both modes"
    "Theme Selection" }o--o| "Theme" : "names"
    "Theme Selection" ||--|| "Server Default" : "updates"
    "Theme Selection" ||--o{ "User Profile" : "updates"
    "Frontend Script" }o--o{ "Theme Variable" : "reads"
```

The diagram shows a pack defining themes, themes setting variables for two modes, and a selection updating the server default and the user profiles.

| Entity          | Definition                                                                                          |
| --------------- | --------------------------------------------------------------------------------------------------- |
| Theme Pack      | One validated YAML file that ships with the product and defines one or more themes.                 |
| Theme           | A named set of variables that a user can select.                                                    |
| Mode            | The light or the dark part of a theme.                                                              |
| Theme Variable  | A name and a value that the interface reads as a CSS custom property.                               |
| Theme Selection | The stored choice of one shipped theme or of the Home Assistant default.                            |
| Server Default  | The theme that Home Assistant uses for users without a theme of their own.                          |
| User Profile    | The saved interface settings of one user, including a theme that outranks the server default.      |
| Frontend Script | A local browser module that applies theme variables where Home Assistant does not read them.       |

### Information Architecture

```mermaid
flowchart TD
    A(["Home Assistant"]) --> n1["Settings"] & n2["User profile"] & n3["Dashboards"]
    n1 --> n4["Devices and services<br/>Home Assistant Themes"] & n5["Repairs<br/>Themes are not loaded"]
    n4 --> n6["Setup, options and reconfigure form"] & n7["Service device with the Theme entity"] & n8["Diagnostics download"]
    n2 --> n9["Personal theme and mode"]
    n3 --> n10["Theme entity on a card"]
```

The product adds no page of its own and places each function where Home Assistant users expect it. Setup and support live in Settings, and personal choice stays in the user profile.

### User Interface Flow Diagram

```mermaid
flowchart LR
    A(["Add the integration"]) --> B{"Packaged themes valid?"}
    B -- No --> C["Message: reinstall the integration"]
    B -- Yes --> D["Choose a theme"]
    D --> E["Install and load the themes"]
    E --> F{"Themes loaded?"}
    F -- No --> G["Repair issue: include the themes folder"]
    G --> H["Edit the configuration and reload"]
    H --> E
    F -- Yes --> I["Apply to the server and all profiles"]
    I --> J(["Themed interface"])
    C --> K(["Setup ends"])
```

The first flow shows setup with its two failure paths. The usability risk is the repair path, because it is the only step that asks the user to edit a configuration file.

```mermaid
flowchart LR
    A(["Select a theme on the entity"]) --> B{"Administrator or automation?"}
    B -- No --> C["Refuse and log"]
    B -- Yes --> D["Update user profiles"]
    D --> E["Set the server default"]
    E --> F{"Successful?"}
    F -- Yes --> G["Remember the choice"]
    G --> H(["All users see the theme"])
    F -- No --> I["Show a translated error"]
    C --> J(["Theme unchanged"])
    I --> K(["Previous choice stays stored"])
```

The second flow shows a change through the entity. The usability risk is that an administrator replaces the personal choices of all users with one selection, which the form text states.

## Product Constraints & Dependencies

The constraints below affect several Epics or the whole product. Limits of a single Epic are stated in its description.

### Business & Operational Constraints

| Constraint                                                                               | Type           | Impact                                                       | Source                                      |
| ---------------------------------------------------------------------------------------- | -------------- | ------------------------------------------------------------ | ------------------------------------------- |
| The product is free, MIT-licensed and has no budget.                                     | Budget         | Only free tools and services can be used                     | `LICENSE`                                   |
| Maintenance is done by a small volunteer team.                                           | Resources      | Work is limited to small, independent changes                | Assumption PA-04                            |
| Home Assistant releases monthly.                                                         | Timeline       | Compatibility work recurs every month                        | Theme technical requirements, Operational Considerations |
| Only the latest version receives fixes.                                                  | Business rule  | Users must update to receive a fix                           | Theme technical requirements, D15           |
| Support runs through the issue tracker without fixed hours.                              | Support        | Security reports are acknowledged within 7 days              | `SECURITY.md`                               |
| No maintenance window exists, because updates are installed by the user.                 | Operations     | An update needs a restart and a reload of the browser page   | `README.md`, E08                            |
| Dashboards use native cards only, and custom cards and layout tools stay out of scope.   | Scope          | No third-party frontend code is needed                       | Pull request 32, assumption PA-03           |

> Assumption PA-04: The size of the maintainer team is not documented.

### Ecosystem & System Dependencies

| Dependency                                  | Type            | Owner                | Criticality | Risk                                                        | Mitigation                                                          |
| ------------------------------------------- | --------------- | -------------------- | ----------- | ----------------------------------------------------------- | ------------------------------------------------------------------- |
| Home Assistant 2026.11.0 or later           | Platform        | Open Home Foundation | High        | An interface changes                                        | Tests on the stable release and the beta                            |
| Frontend theme variables                    | Platform        | Open Home Foundation | High        | Undocumented variables change between releases (E01)        | Classic and semantic variables are both set; PR-22                  |
| Frontend component internals                | Platform        | Open Home Foundation | High        | A renamed component loses its styling                       | Fallback to the stock look                                          |
| Frontend user storage                       | Platform        | Open Home Foundation | Medium      | The interface is not a documented one (D12)                 | One adapter and tests against the real storage                      |
| Dashboard component (planned)               | Platform        | Open Home Foundation | Medium      | It has no public interface for publishing a dashboard       | One adapter and tests against the real component                    |
| Themes folder included in the configuration | User setup      | Home administrator   | High        | Themes are installed but not loaded                         | Repair issue with the needed line                                   |
| Marketplace and HACS validation             | Distribution    | Home Assistant project | Medium      | A rule changes or a catalogue review takes months (E09)     | Daily validation and installation by hand                           |
| Browser style queries                       | Client          | Browser vendors      | Medium      | Older browsers show the stock look for some parts           | Stated minimum browser versions in the README                       |
| GitHub releases and attestations            | Release         | GitHub               | Medium      | A service outage delays a release                           | The release can be repeated from the tag                            |

### Design & User Experience Constraints

- The theme names, documents and pictures use no Apple trademark as a name and state only that the design is inspired by Apple's guidelines.
- The product ships no Apple font, symbol, logo or icon, and it keeps the icons of Home Assistant.
- The design values follow the Apple Design instructions, and every departure is recorded there.
- The target is WCAG 2.2 level AA for text and state colours, with 7:1 text in the Contrast theme (E04).
- The resting outline of fields in the everyday theme is lighter than 3:1 by decision of the owner, because the label identifies the field (D-D16).
- Phones, tablets and desktop browsers are supported, and the page structure of Home Assistant is not changed.
- User-facing text comes from translation files and gives a next step when something fails.

### Regulatory and Compliance Requirements

This section is not legal advice, and the applicability statements need legal review.

| Regulation or standard                               | Jurisdiction   | Applicability                                                                                                      | Obligation                                          | Product implication                                             |
| ---------------------------------------------------- | -------------- | ------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------- | --------------------------------------------------------------- |
| GDPR, Regulation (EU) 2016/679 (E11)                 | European Union | The project receives no personal data; the integration changes a setting in local user profiles only               | Data protection by design                           | No telemetry, no user names in logs or diagnostics              |
| Cyber Resilience Act, Regulation (EU) 2024/2847 (E12) | European Union | The Commission states that open-source software that its maker does not monetise is not a commercial activity      | None expected while the product stays non-commercial | Security policy, bill of materials and attestation are kept anyway |
| European Accessibility Act (E13)                     | European Union | The listed products and services do not name a free theme; applicability is not established                        | None confirmed                                      | WCAG 2.2 AA remains a voluntary target                          |
| WCAG 2.2 (E04)                                       | International  | Adopted by the project                                                                                             | Contrast, focus and use of colour                   | Contrast tests and the Contrast theme                           |
| Marketplace rules (E08, E09)                         | Platform       | Needed for distribution                                                                                            | Valid manifest, licence, release and brand icon     | hassfest and HACS validation on every change and every day      |
| MIT License                                          | International  | Licence of the product                                                                                             | Keep the notice                                     | Every contribution is published under the same terms            |

## Product Quality Attributes

The attributes describe how well the product works. They follow the product quality model of ISO/IEC 25010:2023 (E14). Performance maps to performance efficiency, usability to interaction capability, and scalability to flexibility. Reliability, security and maintainability keep their names.

### Performance & Responsiveness

- A theme file is at most 256 KiB, and one theme is at most 64 KiB.
- Reading and validating all packaged themes takes less than 2 seconds in the test environment.
- Each call to the Home Assistant frontend ends or fails within 10 seconds, and so does the update of all user profiles.
- File access never blocks the event loop.
- The product polls nothing and causes no work while nobody changes a theme.
- The time to change a theme or a mode in the browser is not measured yet.

### Reliability & Availability

- The product runs inside Home Assistant and has no availability target of its own.
- An invalid packaged theme stops the setup with a clear message, and nothing is written.
- A folder that cannot be written, or a frontend that does not answer, makes Home Assistant retry the setup.
- If the scripts cannot be registered, the themes still work and a warning is logged.
- If a stored theme is no longer shipped, the product falls back to the Home Assistant default.
- The stored selection is the only state, and Home Assistant backups include it.
- Recovery means installing the previous release.

### Security & Data Protection

- Home Assistant authenticates users, and only administrators can configure the product or change the theme through the entity (OWASP ASVS 5.0.0, E15).
- Data is classified as public for themes and internal for the stored theme name. No restricted or confidential data is stored, so encryption at rest does not apply.
- The product opens no network connection. Scripts are served by Home Assistant over the connection of the user.
- Theme files pass an allow-list check that rejects remote addresses, script, CSS escapes and YAML aliases.
- Files are written only in the folder that the product owns, and a symbolic link is refused as that folder.
- Theme changes and refused changes are logged without personal data.
- Vulnerabilities are reported privately. The targets are 7 days for the acknowledgement, 30 days for a confirmed high-severity issue and 90 days for other confirmed issues.

### Usability & Accessibility

- An administrator can apply a theme from one form with one field.
- Errors, repairs and labels are written in plain language and name the next step.
- Text reaches at least 4.5:1, state colours reach at least 3:1, and text in the Contrast theme reaches 7:1 (WCAG 2.2 criteria 1.4.3, 1.4.6 and 1.4.11, E04).
- Text on glass keeps 4.5:1 over a white and over a black page.
- Keyboard operation and screen reader support stay as Home Assistant provides them, because the product adds no control to a page.
- A review with a keyboard, a screen reader and 200 percent zoom is not automated and remains open under PR-08.

> Assumption PA-05: No satisfaction score is set, because no user research exists. A System Usability Scale survey can be planned once users can be reached.

### Maintainability & Supportability

- Line and branch coverage is at least 95 percent for the package and 100 percent for the forms and diagnostics. Release 1.10.0 reaches 100 percent.
- An automated test enforces the direction of imports between the layers.
- Every design value lives in a theme file, and an automated test keeps visual values out of the scripts.
- Diagnostics list the packs and the number of themes, which is enough to see what is installed.
- Each deviation from a requirement is recorded as a decision.
- Theme variables with the prefix `themes-` are the extension interface for theme authors, and a removal is stated in the changelog.

### Scalability & Extensibility

- One entry per Home Assistant instance is enough, and the number of users affects only the time needed to update profiles.
- A new theme needs one YAML file and no code change.
- Theme names are unique across all packs.
- A new page that uses shared Home Assistant components is styled without a page-specific rule.

> Assumption PA-06: No growth figures exist. The design is reviewed if a selection with many users comes close to the 10-second limit.

### Internationalization and Localization

- The integration ships English text only, in translation files that other languages can be added to.
- Theme names are proper names in ASCII and are not translated.
- Dates, numbers and currencies are formatted by Home Assistant.
- Right-to-left layout has no automated test and is not claimed.

> Assumption PA-07: The next languages are not decided. Translations depend on contributors.

## Appendices

The appendices define the terms, list the documents and summarise the evidence behind this document.

### Appendix A: Glossary

| Term                 | Definition                                                                                                  |
| -------------------- | ----------------------------------------------------------------------------------------------------------- |
| App                  | Software that Home Assistant runs beside itself, formerly called an add-on.                                 |
| Area Path            | A strategic theme that groups Epics.                                                                        |
| ASCII                | American Standard Code for Information Interchange, a basic character set.                                  |
| ASVS                 | Application Security Verification Standard of the Open Worldwide Application Security Project (OWASP).      |
| card-mod             | A third-party frontend tool that changes the style of cards.                                                |
| Contrast ratio       | The ratio of the brightness of two colours as WCAG defines it.                                              |
| CSS                  | Cascading Style Sheets, the language that describes the look of web pages.                                  |
| Custom integration   | An integration that is installed separately and is not part of Home Assistant Core.                         |
| Diagnostics          | A file that Home Assistant creates for support cases.                                                       |
| Epic                 | A significant solution initiative within an Area Path.                                                      |
| GDPR                 | General Data Protection Regulation of the European Union.                                                   |
| Glass                | A translucent, blurred surface for navigation and overlays.                                                 |
| HACS                 | Home Assistant Community Store, from which the Marketplace grew.                                            |
| hassfest             | The validation tool of Home Assistant for integrations.                                                     |
| Marketplace          | The place inside Home Assistant to find and install custom integrations and themes.                         |
| Mode                 | The light or dark appearance of the interface.                                                              |
| Repair issue         | A message in Home Assistant that explains a problem and its solution.                                       |
| Select entity        | A Home Assistant entity that offers a list of options.                                                      |
| Surface              | A part of the interface that can carry a look, such as a dialog or a table.                                 |
| Theme pack           | One theme file that ships with the product.                                                                 |
| Theme variable       | A named value that the interface reads to draw itself.                                                      |
| WCAG                 | Web Content Accessibility Guidelines of the World Wide Web Consortium (W3C).                                |
| YAML                 | A text format for configuration and theme files.                                                            |

### Appendix B: Reference Documents

Project documents:

- [Theme technical requirements](./theme.technical.requirements.instructions.md), with decision records D1 to D25.
- [Layer architecture requirements](./layer.architecture.requirements.instructions.md).
- [Security architecture requirements](./security.architecture.requirements.instructions.md).
- [Platform technical requirements](./technical.requirements.instructions.md).
- [Theme coding instructions](../instructions/theme.coding.instructions.md).
- [Apple Design instructions](../instructions/apple-design.instructions.md), with deviations D-D01 to D-D16.
- `README.md`, `SECURITY.md` and `CHANGELOG.md` in the repository root.

External sources, all accessed on 2026-12-31:

- E01 Home Assistant frontend, defining themes. Home Assistant, 2026. https://www.home-assistant.io/integrations/frontend/
- E02 The first of many: Our 2025 Annual Report. Open Home Foundation, 2026. https://www.openhomefoundation.org/blog/the-first-of-many-our-2025-annual-report/
- E03 Home Assistant Analytics. Home Assistant, 2026. https://analytics.home-assistant.io/
- E04 Web Content Accessibility Guidelines 2.2. W3C, 2024. https://www.w3.org/TR/WCAG22/
- E05 iOS Themes repository. B. Nijholt, 2026. https://github.com/basnijholt/lovelace-ios-themes
- E06 Catppuccin for Home Assistant repository. Catppuccin, 2026. https://github.com/catppuccin/home-assistant
- E07 Liquid Glass theme announcement. studio-prisma, Home Assistant Community, 2026. https://community.home-assistant.io/t/liquid-glass-premium-glass-morphism-theme-with-six-variants/1009825
- E08 Publish a custom integration. Home Assistant Contributors, 2026. https://contributors.home-assistant.io/marketplace/guides/integrations/
- E09 Get into the catalog. Home Assistant Contributors, 2026. https://contributors.home-assistant.io/marketplace/guides/catalog/
- E10 Epic. Scaled Agile, 2025. https://framework.scaledagile.com/epic/
- E11 Regulation (EU) 2016/679, General Data Protection Regulation. European Union, 2016. https://eur-lex.europa.eu/eli/reg/2016/679/oj
- E12 Cyber Resilience Act, open source. European Commission, 2026. https://digital-strategy.ec.europa.eu/en/policies/cra-open-source
- E13 European Accessibility Act. European Commission, 2025. https://ec.europa.eu/social/main.jsp?catId=1202
- E14 ISO/IEC 25010:2023, Product quality model. ISO and IEC, 2023. https://www.iso.org/standard/78176.html
- E15 Application Security Verification Standard 5.0.0. OWASP, 2025. https://owasp.org/www-project-application-security-verification-standard/

### Appendix C: Supporting Research & Data

| Evidence ID | Source                                   | Finding                                                                                          | Date       | Confidence | Section supported                      |
| ----------- | ---------------------------------------- | ------------------------------------------------------------------------------------------------ | ---------- | ---------- | -------------------------------------- |
| E01         | Home Assistant frontend documentation    | Few variables are documented, and others can change between releases                              | 2026       | High       | Market Opportunity & Problem Statement |
| E02         | Open Home Foundation report              | More than 2 million active installations in 2025, up 28 percent                                  | 2026-06-11 | High       | Market Opportunity & Problem Statement |
| E03         | Home Assistant Analytics                 | 785,605 installations share analytics, fewer than a fourth of all users                          | 2026-12-31 | High       | Market Opportunity & Problem Statement |
| E04         | WCAG 2.2                                 | Current W3C Recommendation for accessible web content                                            | 2024-12-12 | High       | Usability & Accessibility              |
| E05, E06    | Repositories of comparable themes        | 897 and 525 stars, and one theme loads background images from GitHub by default                  | 2026-12-31 | Medium     | Product Value Proposition              |
| E07         | Announcement of a comparable theme       | Six variants, stated contrast for dark variants, and a report that many older themes broke       | 2026-05-09 | Low        | Product Value Proposition              |
| E08, E09    | Marketplace guides                       | Integrations can ship frontend code, and a catalogue review takes months                         | 2026-12-24 | High       | Ecosystem & System Dependencies        |
| E10         | SAFe guidance                            | An Epic is a significant solution initiative                                                     | 2025-03-11 | Medium     | Architecture Stack                     |
| E11 to E13  | European Union pages                     | Data protection rules, the open-source scope of the Cyber Resilience Act and the scope of the Accessibility Act | 2026 | Medium | Regulatory and Compliance Requirements |
| E14, E15    | ISO and OWASP pages                      | Current editions of the quality model and the verification standard                              | 2026       | High       | Product Quality Attributes             |
| Project     | Code and tests of release 1.10.0         | 484 tests pass with 100 percent line and branch coverage of the package                          | 2026-12-31 | High       | Maintainability & Supportability       |

The method has limits. There are no interviews, no usage data and no measured satisfaction. Star counts change and do not show use. The full text of ISO/IEC 25010:2023 was not read, only its public summary. The statements about comparable products describe their public pages and were not tested.

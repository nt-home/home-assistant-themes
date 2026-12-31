# Feature Requirements — Framed Apps With Their Own Palette

| Field            | Value                                                                    |
| ---------------- | ------------------------------------------------------------------------ |
| Document version | 1.1                                                                      |
| Date             | 2026-12-31                                                               |
| Owner            | Project owner of the home-assistant-themes repository                    |
| Status           | Built in release 1.11.0, extended in release 1.12.0                      |
| Requirement      | PR-26 in `docs/requirements/product.requirements.instructions.md`        |
| Decision records | D24 and D25 in `docs/requirements/theme.technical.requirements.instructions.md` |

## Overview

This Feature is derived from the following Epic:

- **ID:** Not provided in the supplied context, because the product requirements identify an Epic by its title.
- **Title:** Framed App Theming
- **Link:** `docs/requirements/product.requirements.instructions.md`

The scope and functional requirements described in this Feature are aligned with the strategic objectives defined in the Epic above.

Home Assistant shows many apps inside its own window. The active theme already reaches apps that read its colours and apps that are built on the component library of Home Assistant. A third group stays foreign: apps that bring a light and a dark palette of their own. They keep their own bar, accent colour, buttons and code editor beside a themed Home Assistant. This Feature lets such apps take the look of the active theme.

The value is one consistent interface without any setup by the user or by the author of the app. The Feature recognises how an app is built and never which app it is, so it also covers apps that do not exist yet. This keeps the promise of the Epic that no rule is written for a single app.

## Business Hypothesis

For home administrators who open apps inside Home Assistant, the palette bridge is a theming mechanism that recognises the light and dark palettes an app declares and that gives the app the look of the active theme unlike styling rules written for single apps, which break with every release of an app, our solution works for every app that is built this way and needs no setup.

The success indicator is that no rule names an app and that no accent, bar or editor colour of the app's own palette remains on the checked pages in both packaged themes and both modes.

> Assumption FA-01: Administrators value a consistent look inside framed apps. The owner asked for it for two apps in succession, and there is no wider usage data.

## Design Constraints

The constraints below are fixed parameters of the solution. A design that breaks one of them is not acceptable, even when it looks better.

### Product Design Constraints

These limits apply to the form, the interface and the experience of a themed app.

#### Brand and Visual Constraints

- **Brand Guidelines**: Every colour, shape and font comes from the active theme or from Home Assistant, and a script holds no visual value of its own (D20).
- **Design System Compatibility**: The app uses the same tokens as Home Assistant 2026.11.0 and later, such as `app-header-*`, `ha-card-*`, `ha-button-*`, `themes-button-*` and `codemirror-*`, and only the two text sizes have tokens of their own, `themes-app-caption-size` and `themes-app-code-size`.

#### User Interface Constraints

- **Platform Limitations**: The Feature works at every width from 390 px and with touch, mouse and keyboard, because it changes no position or behaviour of a control and only raises text that is too small.
- **Accessibility Requirements**: No text of a readable style rule is smaller than 12 px in the packaged themes (AD-020), text reaches 4.5:1 (WCAG 2.2, 1.4.3) and state indicators reach 3:1 (WCAG 2.2, 1.4.11) at level AA, and the visible focus of the app is kept (WCAG 2.2, 2.4.7) (E04).

#### User Experience Constraints

- **Performance Expectations**: The look is applied when the frame has loaded and again within one animation frame after a change of the theme or mode.
- **Target User Capabilities**: Users need no technical knowledge, because there is no setting, no file and no step to perform.

### Technical Design Constraints

The Feature runs in the page of Home Assistant and reaches into a frame only where the browser allows it.

#### Platform Limitations

- **Operating System Support**: The Feature needs no operating system version of its own, because it runs in the browser on every system that Home Assistant supports.
- **Browser Support**: The Feature uses only interfaces that the existing frontend scripts already need, and it is checked in Chromium and WebKit.

#### Security and Compliance Constraints

- **Data Protection Requirements**: The Feature reads style rules and the mode attribute only, and it neither stores nor transmits any data (`SECURITY.md`).
- **Regulatory Compliance**: The Feature processes no personal data, so it creates no new duty under the General Data Protection Regulation; this statement is not legal advice and needs legal review.

## Functional Requirements

The stories below are ordered by priority. Each one can be tested on its own with an invented app, so no test depends on a released app.

### Palette Follows the Theme

As a home administrator, I want an app with its own palette to use the colours of the active theme, so that the app and Home Assistant show no visible break in both modes.

#### Acceptance Criteria

The scenarios are written in Gherkin.

##### Scenario: A declared palette takes the theme colours

- Given an app declares literal colours as root variables and declares them again for its dark mode
- When Home Assistant shows the app in a same-origin frame
- Then page, surface, text, line, bar, sidebar, dialog and accent variables carry the matching colours of the active theme

##### Scenario: A translucent theme surface stays readable

- Given the active theme uses a translucent header, sidebar or dialog colour
- When the colour is given to a variable of the app
- Then the colour is composed over the page colour of the theme, so that no content shows through

##### Scenario: An unknown variable keeps its value

- Given the palette of an app holds a variable whose name does not state a purpose
- When the palette is themed
- Then that variable keeps the value of the app

##### Scenario: An app without two palettes is left alone

- Given an app declares no dark counterpart of its root colours
- When Home Assistant shows the app
- Then the app receives the shared colours of the iframe bridge and nothing else

##### Scenario: A style sheet from another host does not stop the theming

- Given an app loads one of its style sheets from another host, whose rules the browser does not reveal
- When the palette is read
- Then that style sheet is skipped and the readable ones are used

### Mode Follows Home Assistant

As a household member, I want the app to use the light or dark mode of Home Assistant, so that no dark part appears on a light page or the reverse.

#### Acceptance Criteria

The scenarios are written in Gherkin.

##### Scenario: The browser prefers another mode

- Given Home Assistant is light and the browser prefers dark
- When the app starts in its automatic mode
- Then the app is light

##### Scenario: The mode changes while the app is open

- Given an app is open in a frame
- When Home Assistant changes between light and dark
- Then the palette, the mode attribute and the listeners of the app follow without a reload

##### Scenario: The saved choice of the app is kept

- Given a user saved a display mode in the app
- When the app is shown in Home Assistant in the other mode
- Then the app follows Home Assistant and its saved choice is not changed

### Controls and Editor Match Home Assistant

As a home administrator, I want buttons, dialogs, menus and the code editor of the app to look like those of Home Assistant, so that I recognise their purpose at once.

#### Acceptance Criteria

The scenarios are written in Gherkin.

##### Scenario: Fixed toolkit colours are replaced

- Given an app uses a component toolkit whose style sheet holds fixed colours without variables
- When the app is themed
- Then its buttons, dialogs, menus, cards and status colours take the tokens of the theme

##### Scenario: The code editor uses the code colours of the theme

- Given the app contains a code editor with a palette of its own
- When the active theme defines code colours
- Then background, gutter, cursor, selection and syntax colours are those of the code editor of Home Assistant

##### Scenario: A theme without code colours

- Given the active theme defines no code colours
- When the app is themed
- Then the editor keeps its own complete palette, so that no mixture of two palettes appears

##### Scenario: The editor font keeps its columns

- Given the editor measures the width of one character
- When the font is themed
- Then only the fixed-width code font of the theme reaches the text of the editor

### Small Text Is Readable

As a home administrator, I want small text and code in an app to have a readable size, so that I can read timestamps and files without zooming.

#### Acceptance Criteria

The scenarios are written in Gherkin.

##### Scenario: Small text grows to a caption

- Given a style rule of the app makes text smaller than the caption size of the theme
- When the app is themed
- Then the text has the caption size, the regular weight and the colour of secondary text

##### Scenario: Larger text keeps its size

- Given a style rule of the app makes text larger than the caption size
- When the app is themed
- Then the size of that text does not change

##### Scenario: The user picks a size for code

- Given the code editor has the least code size of the theme
- When the user picks a larger size in the app
- Then the editor uses the picked size and places its cursor correctly

##### Scenario: Larger text needs a second line

- Given a list row of the toolkit has a fixed height
- When its text grows and wraps
- Then the row grows and no line is cut off

##### Scenario: A theme without text sizes

- Given the active theme declares no least text size
- When the app is themed
- Then every text of the app keeps its size

## Non-Functional Requirements

The quality attributes below follow the terms of the ISO/IEC 25010:2023 product quality model (E14). They govern the Feature in addition to the existing requirements of the product.

### Performance

- The palette of an app is read once per page load and its result is reused at every theme change.
- Theming one app takes less than 50 ms on the test computer, so that it stays below the limit of a long task (E08).
- The Feature adds no network request and no polling.

### Security and Compliance

- The Feature reaches same-origin frames only and does not weaken a sandbox or a content security policy.
- The Feature evaluates no dynamic code, inserts no markup and writes to no browser storage, which `tests/test_security.py` checks.
- Values from an app are used only to compare brightness and are never copied into a style rule, so a hostile value cannot reach Home Assistant.
- The injected style sheet contains fixed selectors and references to variables only.

### Scalability and Reliability

- An error in one style sheet of an app affects neither the app nor other frames.
- A release of an app that renames a variable loses the theming of that variable only.
- A closed frame is released, because state is held with weak references.
- Unloading the integration stops the scripts from being loaded, and a page reload restores the look of the app.

## Design Requirements

The elements below are positive design requirements. They state what a themed app shows, whereas the constraints state what it must not do.

### User Interface Design

The interface keeps the layout of the app, replaces its look and raises text that is too small.

#### Information Architecture

The Feature adds no page. The diagram shows where a framed app sits and which of its parts are themed.

```mermaid
flowchart TD
    home(["Home Assistant"]) --> pages["Pages of Home Assistant"] & panel["Framed app"]
    panel --> bar["Bar"] & side["Sidebar"] & content["Page and cards"] & dialog["Dialogs and menus"] & code["Code editor"]
```

Home Assistant contains its own pages and the framed app, and the app consists of a bar, a sidebar, page content, dialogs with menus, and a code editor.

##### Navigation Patterns

Navigation belongs to Home Assistant and to the app, and the Feature changes neither.

```mermaid
flowchart TD
    subgraph primary["Sidebar of Home Assistant"]
        overview["Overview"]
        app["Framed app"]
        settings["Settings"]
    end
    start(["Start"]) -- lateral navigation --> overview & app & settings
    app <-- "forward and reverse navigation" --> dialog["Dialog of the app"]
```

The user moves between pages in the sidebar of Home Assistant, and opens and closes dialogs inside the app.

#### Visual Design Specifications

##### Design Language

| Purpose in the app         | Token of the theme                                          |
| -------------------------- | ----------------------------------------------------------- |
| Page                       | `primary-background-color`                                  |
| Surface, card, menu, field | `card-background-color`                                     |
| Alternate or hover surface | `secondary-background-color`                                |
| Line                       | `divider-color`                                             |
| Text                       | `primary-text-color`                                        |
| Muted text                 | `secondary-text-color`                                      |
| Accent                     | `primary-color`                                             |
| Text on accent             | `text-primary-color`                                        |
| Bar                        | `app-header-background-color`, `app-header-text-color`      |
| Sidebar                    | `sidebar-background-color`, `sidebar-text-color`            |
| Dialog                     | `ha-dialog-surface-background`, `ha-dialog-border-radius`   |
| Status                     | `error-color`, `warning-color`, `success-color`, `info-color` |
| Code                       | `code-editor-background-color`, `codemirror-*`, `themes-app-code-size` |
| Small text                 | `themes-app-caption-size`                                   |

##### Responsive Design Requirements

The Feature changes no breakpoint, so the app keeps its own behaviour at every width, and list rows grow with their text. It is checked at 390 px and 1300 px.

##### Animation and Transition Standards

The Feature adds no animation. A transition that the app declares keeps its duration, and a reduced-motion rule of the app stays in force.

#### Interface Components

##### Core UI Components

```mermaid
graph TD
    root["Themed parts"] --> bar["Bar:<br/>header colour and text<br/>line instead of shadow"]
    root --> button["Button:<br/>capsule shape<br/>accent, plain or destructive look"]
    root --> dialog["Dialog and menu:<br/>solid surface<br/>corners of the theme"]
    root --> card["Card and panel:<br/>card colour and corners"]
    root --> field["Field:<br/>text and label colours"]
    root --> editor["Code editor:<br/>code colours and code font"]
```

Every part keeps its label, state and behaviour, and takes its colours and corners from the theme.

##### Custom Interface Elements

The Feature adds no element of its own to the interface. The only additions to the framed page are root variables and one style sheet.

#### Wireframes

##### Purpose

The sketch shows which areas of a framed app take which part of the theme.

##### Scope

The wireframe covers the main view of an app with a bar, a side area and an editor.

- `Main view – Bar, side area and code editor inside Home Assistant`

##### Fidelity

The wireframe has a low fidelity and shows blocks only.

###### Low-Fidelity Wireframes

```text
+-----------+--------------------------------------------+
| Sidebar   | Title bar of Home Assistant                |
| of Home   +--------------------------------------------+
| Assistant | [A] Bar of the app                         |
|           +-------------+------------------------------+
|           | [B] Side    | [C] Code editor              |
|           | area        |                              |
|           |             |                   [D] Button |
+-----------+-------------+------------------------------+
```

- **Content Placement**: The layout of the app is unchanged.
- **Navigation**: The bar and the side area of the app keep their controls.
- **Interaction Points**: The bar, the fields and the buttons keep their behaviour.

###### Interactive Prototypes

A prototype is not needed, because the Feature is checked in the running interface.

##### Annotations

- Area A carries the header colour and text of the theme, as the story Palette Follows the Theme requires.
- Area B carries the page colour, the text colour and the line colour of the theme.
- Area C carries the code colours and the code font, as the story Controls and Editor Match Home Assistant requires.
- Area D carries the accent colour and its text colour.

##### Location

The wireframe is part of this document, and there is no external design file.

### User Experience Design

The experience is that nothing has to be done and nothing looks foreign.

#### User Flows

The flows cover opening an app and the cases in which it cannot be themed.

##### Critical Path Flows

```mermaid
flowchart LR
    start(["App is opened"]) --> library{"Uses the library of Home Assistant?"}
    library -- Yes --> known["Existing library theming"]
    library -- No --> palette{"Declares a light and a dark palette?"}
    palette -- Yes --> themed["Palette, mode, controls and editor are themed"]
    palette -- No --> colours["Shared colours only"]
    known --> done(["App is shown"])
    themed --> done
    colours --> done
```

1. The user opens an app from the sidebar.
2. The frame loads and the iframe bridge passes on the shared colours.
3. The app theme script recognises how the app is built and applies the matching look.
4. The user changes the theme or mode, and the open app follows.

##### Error Handling Flows

```mermaid
graph TD
    load["Frame has loaded"] --> access{"Same origin?"}
    access -- No --> skip["Leave the page unchanged"]
    access -- Yes --> read["Read the style sheets"]
    read --> open{"Rules readable?"}
    open -- No --> next["Skip this style sheet"]
    open -- Yes --> use["Use its palette"]
    next --> finish(["App stays usable"])
    use --> finish
    skip --> finish
```

| Case                                 | Message to the user | Behaviour                                         |
| ------------------------------------ | ------------------- | ------------------------------------------------- |
| Page of another host                 | None                | The page keeps its own look                       |
| Style sheet of another host          | None                | The other style sheets are still used             |
| No palette or an unknown name        | None                | The app or the variable keeps its own look        |

No case needs a message, because the app works in every case and only its look differs.

#### Interaction Design

Input, feedback and disclosure stay as the app defines them.

##### Input Methods

- Touch, mouse and keyboard input reach the app unchanged.
- Assistive technology reads the same names, roles and states as before, because no element or attribute other than the mode attribute changes.

##### Feedback Mechanisms

- Hover and focus states stay visible on every themed control.
- The Feature adds no haptic or auditory feedback.

##### Progressive Disclosure

The Feature shows no option, so nothing needs to be revealed step by step.

#### Usability Requirements

The targets follow the terms effectiveness, efficiency and satisfaction of ISO 9241-11.

##### Learnability Standards

A new user needs no instruction and no step, and the `README.md` explains which apps are covered.

##### Efficiency Requirements

The number of steps to open or use an app does not change, and zero steps are needed to theme it.

##### Memorability Features

Controls with the same purpose look the same in the app and in Home Assistant, so returning users recognise them.

## References

All pages were accessed on 2026-12-31.

- E01 Frontend integration, themes. Home Assistant, 2026. https://www.home-assistant.io/integrations/frontend/
- E02 Frontend panel for apps, release 20261125.7. Home Assistant, 2026. https://github.com/home-assistant/frontend/blob/20261125.7/src/panels/app/ha-panel-app.ts
- E03 CSSStyleSheet: cssRules property. MDN Web Docs, 2026. https://developer.mozilla.org/en-US/docs/Web/API/CSSStyleSheet/cssRules
- E04 Web Content Accessibility Guidelines 2.2. W3C, 2024. https://www.w3.org/TR/WCAG22/
- E05 Materialize 1.0.0 style sheet. Materialize, 2018. https://cdn.jsdelivr.net/npm/materialize-css@1.0.0/dist/css/materialize.css
- E06 Materialize themes documentation. Materialize community, 2026. https://github.com/materializecss/materialize-docs/blob/main/docs/themes.html
- E07 Ace virtual renderer and font metrics, release 1.9.6. Ajax.org, 2022. https://github.com/ajaxorg/ace/blob/v1.9.6/src/virtual_renderer.js
- E08 Long Tasks API. W3C, 2026. https://w3c.github.io/longtasks/
- E09 CSS Object Model. W3C CSS Working Group, 2026. https://drafts.csswg.org/cssom/
- E10 Human Interface Guidelines, Typography. Apple, 2026. https://developer.apple.com/design/human-interface-guidelines/typography
- E14 ISO/IEC 25010:2023, Product quality model. ISO and IEC, 2023. https://www.iso.org/standard/78176.html

## Conclusion

This Feature closes the largest remaining gap of Framed App Theming. Apps that bring their own light and dark palettes take the look and the mode of the active theme, with no rule for a single app and no setup. It strengthens the main promise of the product, which is one consistent interface on every page.

## Appendices

**Glossary**

| Term          | Meaning                                                                                   |
| ------------- | ----------------------------------------------------------------------------------------- |
| Framed app    | An app that Home Assistant shows in an iframe                                             |
| Palette       | Root variables with literal colours that an app declares again for its other mode         |
| Mode attribute | The attribute of the root element with which an app selects its light or dark palette    |
| Iframe bridge | The existing script that copies the colours of the theme into same-origin frames (D13)    |
| Toolkit       | A shared set of styled components that many apps use                                      |

**Recognition of a purpose**

The purpose of a variable is taken from the words of its name, such as text, border, surface, muted, bar, sidebar, dialog or accent. When a name states an area but not whether it is a surface or a text, the two modes decide: a text is darker in the light palette, and a surface is lighter. A name that states no purpose is never guessed.

**Research summary**

| Evidence | Finding                                                                                             | Confidence |
| -------- | --------------------------------------------------------------------------------------------------- | ---------- |
| E01, E02 | Home Assistant passes size and route data to a framed app but no theme data                         | High       |
| E03, E09 | A browser refuses to reveal the rules of a style sheet from another host                            | High       |
| E05, E06 | Materialize up to version 1 has fixed colours, and version 2 introduced variables                   | High       |
| E07      | The editor adds its palette at runtime and measures one character width, so its font must be fixed-width | High   |

**Alternatives rejected**

| Alternative                              | Reason                                                                           |
| ---------------------------------------- | -------------------------------------------------------------------------------- |
| Rules for one named app                  | They break with releases of the app and are excluded by D13 and D19              |
| Loading a foreign style sheet again      | It would add a network request, which `tests/test_security.py` forbids           |
| Inverting the app with a filter          | It changes images and status colours and does not match the theme                |
| Theming every root variable by brightness | A colour scale without a stated purpose would lose its meaning                  |

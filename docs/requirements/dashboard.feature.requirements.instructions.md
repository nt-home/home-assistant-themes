# Feature Requirements — Optional Custom Dashboards

| Field                   | Value                                         |
| ----------------------- | --------------------------------------------- |
| Version                 | 1.0                                           |
| Date                    | 2026-12-30                                    |
| Owner                   | Maintainer of Home Assistant Themes           |
| Status                  | Implemented in version 2.0.0                 |
| Security classification | Public                                        |
| Decision record         | D23 in the theme technical requirements       |

## Overview

This Feature is derived from the following Epic:

- **ID:** Not provided in the supplied context
- **Title:** Not provided in the supplied context
- **Link:** Not provided in the supplied context

The scope and functional requirements described in this Feature are aligned with the strategic objectives defined in the Epic above.

> Assumption A1: no Epic exists. The feature is derived from the owner's request of 2026-12-30.

Home Assistant Themes installs pre-defined themes and lets the user choose one. This feature adds a second kind of pre-defined content: dashboards. The integration offers a list of dashboards that ship with it. Every dashboard is off until an administrator switches it on.

The feature delivers the framework, not the dashboards. A developer adds a dashboard by adding one file. The integration then lists it, checks it, publishes it, records its changes in Activity and exposes it to automations without a change to the code.

Capital keywords such as MUST and SHOULD follow BCP 14 (RFC 2119 and RFC 8174).

## Business Hypothesis

For Home Assistant administrators who want a finished dashboard without building one, the optional dashboards are a catalog of checked, read-only dashboard files that adds or removes a complete page with one switch, unlike copying YAML from a forum or installing separate card packages, our solution uses only the built-in cards of Home Assistant, starts switched off, and leaves nothing behind when it is switched off.

Success indicator: a developer adds a working dashboard with one new file and no change to a Python, JavaScript or translation file, verified by an automated test in every build.

## Design Constraints

The constraints below are fixed parameters of the solution. They come from the platform, the project documents and the owner's request.

### Product Design Constraints

These limits apply to the form, the interface and the experience of the feature.

#### Brand and Visual Constraints

- **Brand Guidelines**: The feature MUST NOT add colours, fonts, logos or styles of its own. Dashboards take their look from the active theme.
- **Design System Compatibility**: Every control and every card MUST be a component of Home Assistant 2026.11.0 or later. Custom cards, custom strategies and additional frontend scripts are not allowed.

#### User Interface Constraints

- **Platform Limitations**: The controls appear in the settings of Home Assistant in desktop browsers, mobile browsers and the companion apps, with touch, mouse and keyboard.
- **Accessibility Requirements**: The interface MUST NOT reduce the WCAG 2.2 level AA conformance of the Home Assistant components it uses. Targets keep at least 24 by 24 CSS pixels (success criterion 2.5.8) [E8].

#### User Experience Constraints

- **Performance Expectations**: A switched dashboard MUST appear in or disappear from the sidebar within 1 second, without a restart and without a page reload.
- **Target User Capabilities**: The user is an administrator who can open the settings of an integration. No knowledge of YAML is needed to use a dashboard.

### Technical Design Constraints

These limits set the technical context for design and implementation.

#### Platform Limitations

- **Operating System Support**: Every installation type that runs Home Assistant 2026.11.0 or later. The feature adds no binary and no package.
- **Browser Support**: Every browser that Home Assistant supports. The feature adds no script and therefore no browser requirement.

#### Security and Compliance Constraints

- **Data Protection Requirements**: The feature stores only the identifiers of the dashboards that are on. It sends nothing over the network. Events and log records MUST NOT hold names of users, hosts, tokens or other personal data; the event context of Home Assistant carries the user reference.
- **Regulatory Compliance**: No personal data is collected, so no additional duty under the GDPR (Regulation (EU) 2016/679) was identified. This statement is not legal advice and needs legal review.

## Functional Requirements

The stories below are ordered by priority. Each one can be tested on its own, and the appendix links each one to its tests.

### DSH-01 Switch a Dashboard On or Off

As an administrator, I want to switch each offered dashboard on or off, so that only the dashboards I chose appear in my sidebar.

#### Acceptance Criteria

The scenarios are written in Gherkin.

##### Scenario: Every dashboard is off by default

- Given an integration that offers a dashboard
- When the integration is installed or updated and nobody changed the dashboard settings
- Then the dashboard is off
- And it is not listed in the sidebar and has no address

##### Scenario: An administrator switches a dashboard on in the Configuration section

- Given a dashboard that is off
- When an administrator turns on its switch in the Configuration section of the integration device
- Then the dashboard appears in the sidebar without a restart
- And it is still on after a restart

##### Scenario: An administrator chooses dashboards in the integration options

- Given the options form of the integration
- When an administrator ticks dashboards in the Dashboards section and submits the form
- Then exactly the ticked dashboards are on
- And the selected theme does not change

##### Scenario: A dashboard is switched off

- Given a dashboard that is on
- When an administrator switches it off
- Then its sidebar entry and its address disappear
- And the integration leaves no dashboard data behind

##### Scenario: A user who is not an administrator tries to switch a dashboard

- Given a signed-in user without administrator rights
- When the user operates the switch of a dashboard
- Then the change is refused
- And the refusal is written to the log without personal data

##### Scenario: The address is already used

- Given a dashboard of the user at the same address
- When an administrator switches the packaged dashboard on
- Then the existing dashboard stays unchanged
- And a translated message explains the conflict

### DSH-02 See Changes in Activity

As an administrator, I want theme and dashboard changes in Activity, so that I can see what changed and when without reading log files.

#### Acceptance Criteria

The scenarios are written in Gherkin.

##### Scenario: A dashboard change is recorded

- Given Activity is available
- When a dashboard is switched on or off by the switch, the options form or an automation
- Then Activity shows one entry of the integration that names the dashboard and the change

##### Scenario: A theme change is recorded

- Given Activity is available
- When the theme is changed with the select entity, the options form or the reconfigure form
- Then Activity shows one entry of the integration that names the new theme

##### Scenario: Nothing changed

- Given a dashboard that is on
- When it is switched on again, the integration is reloaded or Home Assistant restarts
- Then no entry of the integration is added

##### Scenario: A change fails

- Given a dashboard whose address is already used
- When an administrator tries to switch it on
- Then no entry claims that the dashboard was enabled

### DSH-03 Use Changes and Actions in Automations

As an author of automations, I want triggers and actions for themes and dashboards, so that my home can react to changes and make them.

#### Acceptance Criteria

The scenarios are written in Gherkin.

##### Scenario: An automation starts when a dashboard is enabled

- Given an automation with the trigger Dashboard enabled
- When a dashboard is switched on
- Then the automation runs once
- And the identifier, title and address of the dashboard are available as trigger variables

##### Scenario: An automation reacts to one dashboard only

- Given a trigger that is limited to one dashboard identifier
- When another dashboard is switched on
- Then the automation does not run

##### Scenario: An automation starts when the theme changes

- Given an automation with the trigger Theme changed
- When the theme is changed through the integration
- Then the automation runs with the new and the previous theme as trigger variables

##### Scenario: An automation changes the theme or a dashboard

- Given an automation that uses the built-in actions of the switch and the select entity
- When the automation runs
- Then the theme or the dashboard changes
- And the change is recorded as in DSH-02

### DSH-04 Add a Dashboard With One File

As a developer, I want to define a dashboard in one file, so that I can add it without changing the code of the integration.

#### Acceptance Criteria

The scenarios are written in Gherkin.

##### Scenario: A new file is offered

- Given a valid definition file in the dashboards folder of the integration
- When the integration loads
- Then the options form, a switch, Activity and the triggers support the dashboard
- And no other file was changed

##### Scenario: One file is invalid

- Given one valid and one invalid definition file
- When the integration loads
- Then the valid dashboard is offered and the themes keep working
- And the invalid dashboard is not offered
- And the log names the file and the broken rule

##### Scenario: A definition uses content that is not native

- Given a definition file with a custom card, a remote address or a script address
- When the integration loads
- Then the file is refused

##### Scenario: A dashboard is no longer shipped

- Given a dashboard that is on
- When an update removes its file
- Then the integration starts without an error
- And the switch of that dashboard is removed

## Non-Functional Requirements

The quality attributes follow the vocabulary of ISO/IEC 25010. Each target is checked by an automated test or by the end-to-end check in the appendix.

### Performance

- **DSH-NF-01** Reading and checking 50 definition files MUST take less than 2 seconds on the build server.
- **DSH-NF-02** Files MUST be read outside the event loop, and only when the integration loads or a form opens.
- **DSH-NF-03** Publishing or removing a dashboard MUST NOT read a file or wait for input or output.
- **DSH-NF-04** The feature MUST NOT poll and MUST NOT load a script in the browser.

### Security and Compliance

- **DSH-SEC-01** The integration MUST check every definition before use against the rules in the appendix and MUST refuse what is not explicitly allowed (SR-010, SR-014, CI-060; OWASP Input Validation Cheat Sheet [E9]).
- **DSH-SEC-02** Every change through an entity MUST require an administrator when a user makes it (SR-017, SR-018). The options form is limited to administrators by Home Assistant.
- **DSH-SEC-03** Every change and every refused change MUST be written to the log without personal data (SR-019, SR-022; OWASP Logging Cheat Sheet [E10]).
- **DSH-SEC-04** A published dashboard MUST be read-only and MUST NOT replace or delete a dashboard that the integration does not own.
- **DSH-SEC-05** The `require_admin` key hides a dashboard from other users. Home Assistant does not check it when a client asks for the dashboard configuration, so a definition MUST NOT hold confidential data.
- **DSH-SEC-06** A dashboard shows entities with the rights of the signed-in user. It grants no additional right.

### Scalability and Reliability

- **DSH-NF-05** One invalid definition MUST NOT affect themes or other dashboards.
- **DSH-NF-06** A dashboard that cannot be published MUST raise a Repairs issue and MUST NOT stop the setup.
- **DSH-NF-07** Unloading or removing the integration MUST remove every dashboard it published.
- **DSH-NF-08** An entry of version 1.10.0 or earlier MUST be migrated with every dashboard off, and version 1.10.0 MUST be able to load the migrated entry.

## Design Requirements

The elements below are positive design requirements. They describe what the feature provides, not its limits.

### User Interface Design

The interface consists of existing Home Assistant pages with additional content of the integration.

#### Information Architecture

Content is grouped by task: controls on the integration pages, results in the sidebar, history in Activity.

```mermaid
flowchart TD
    A(["Settings"]) --> B["Devices and services"]
    B --> C["Home Assistant Themes"]
    C --> D["Options form"]
    C --> E["Device page"]
    D --> F["Theme"]
    D --> G["Dashboards section"]
    E --> H["Controls: Theme"]
    E --> I["Configuration: one switch per dashboard"]
    E --> J["Activity"]
```

The options form and the device page both lead to the same setting, so a change in one is visible in the other.

##### Navigation Patterns

```mermaid
flowchart TD
    subgraph s1["Primary navigation: sidebar"]
        n1["Existing dashboards"]
        n2["Enabled dashboard"]
        n3["Activity"]
        n4["Settings"]
    end
    A(["Start"]) -- lateral --> n1 & n2 & n3 & n4
    n4 <-- forward and back --> n5["Integration page"]
    n5 <-- forward and back --> n6["Options form"]
    n5 <-- forward and back --> n7["Device page"]
```

An enabled dashboard is a normal sidebar entry, which each user can hide or move. The address is `nthome-` followed by the dashboard identifier with hyphens.

#### Visual Design Specifications

The three specifications below keep the feature inside the design of Home Assistant.

##### Design Language

Controls use the standard spacing, typography and colours of Home Assistant. Dashboards SHOULD use the sections layout, whose grid Home Assistant controls. Icons use the `mdi:` set.

##### Responsive Design Requirements

| Viewport        | Behaviour                                                                 |
| --------------- | ------------------------------------------------------------------------- |
| Below 768 px    | Home Assistant shows one column and opens the sidebar on demand           |
| 768 px or wider | Home Assistant shows as many section columns as the view allows           |
| Any orientation | The page scrolls vertically; the definition sets no fixed width or height |

##### Animation and Transition Standards

The feature adds no animation. Switches and pages use the transitions of Home Assistant, which follow the reduced-motion setting of the system.

#### Interface Components

All components come from Home Assistant.

##### Core UI Components

```mermaid
graph TD
    S["Core UI Components"] --> A["Switch entity<br/>Turns one dashboard on or off<br/>Shows the published state"]
    S --> B["Options form section<br/>Groups the dashboard choices<br/>One submit for theme and dashboards"]
    S --> C["Checkbox list<br/>One row per dashboard<br/>Uses the title of the definition"]
    S --> D["Sidebar entry<br/>Opens the dashboard<br/>Uses title and icon of the definition"]
    S --> E["Activity entry<br/>Names the change and the user<br/>Uses the event of the integration"]
    S --> F["Repairs issue<br/>Explains an address conflict"]
```

| Component      | States                       | Keyboard and screen reader                                       |
| -------------- | ---------------------------- | ---------------------------------------------------------------- |
| Switch entity  | On, off, unavailable         | Provided by Home Assistant; the name contains the title          |
| Checkbox list  | Ticked, not ticked, empty    | Provided by Home Assistant; label and help text are translated   |
| Sidebar entry  | Shown, active, hidden        | Provided by Home Assistant                                       |
| Repairs issue  | Open, resolved               | Provided by Home Assistant                                       |

##### Custom Interface Elements

None are required, and none are allowed.

#### Wireframes

Provides visual blueprints illustrating the layout, structure, and basic flow of the user interface. The set covers the options form and the device page.

##### Purpose

The wireframes show where the controls of DSH-01 and the history of DSH-02 appear.

##### Scope

- Options form – choose the theme and the dashboards
- Device page – switch single dashboards and read Activity

##### Fidelity

The wireframes are low-fidelity text blocks, because Home Assistant fixes the visual design.

###### Low-Fidelity Wireframes

```text
Options form                         Device page
+------------------------------+     +------------------------------+
| Choose a theme               |     | Controls                     |
| Theme        [ Default   v ] |     |   Theme        [ Default v ] |
| v Dashboards                 |     | Configuration                |
|   [ ] Energy overview        |     |   Energy dashboard     ( o ) |
|   [x] Rooms                  |     |   Rooms dashboard      (o  ) |
|                   [ Submit ] |     | Activity                     |
+------------------------------+     +------------------------------+
```

###### Interactive Prototypes

No separate prototype is made. The implementation is checked in a running Home Assistant.

##### Annotations

The Dashboards section and the Configuration switches implement DSH-01. The Activity card implements DSH-02. The dashboard names in the wireframe are examples; version 2.0.0 ships no dashboard.

##### Location

The complete set of wireframes is the one in this section.

### User Experience Design

The feature is quiet: it changes nothing until the administrator asks for it.

#### User Flows

The flows cover switching a dashboard and recovering from an error.

##### Critical Path Flows

```mermaid
flowchart LR
    A(["Start"]) --> B{"Where?"}
    B --> C["Turn on switch on the device page"]
    B --> D["Tick dashboard in the options form"]
    B --> E["Automation calls switch.turn_on"]
    C --> F["Dashboard is published"]
    D --> F
    E --> F
    F --> G["Event is fired"]
    G --> H["Activity entry"]
    G --> I["Triggers run"]
    H --> J(["Finish"])
    I --> J
```

1. The administrator or an automation switches a dashboard on.
2. The integration checks the rights, publishes the dashboard and stores the choice.
3. The integration fires one event, which Activity describes and triggers use.

##### Error Handling Flows

```mermaid
graph TD
    A["Switch dashboard on"] --> B{"Administrator or automation?"}
    B -- "No" --> C["Refuse and write to the log"]
    B -- "Yes" --> D{"Address free?"}
    D -- "Yes" --> E["Publish and record"]
    D -- "No, by switch" --> F["Show translated message"]
    D -- "No, by options or restart" --> G["Raise Repairs issue"]
    F --> H["User changes the address of the other dashboard"]
    G --> H
    H --> A
```

| Error                         | Message                                                  | Recovery                                              |
| ----------------------------- | -------------------------------------------------------- | ----------------------------------------------------- |
| Address in use                | The dashboard cannot be shown because its address is used | Change the other dashboard, then switch on again      |
| No administrator rights       | Standard message of Home Assistant                       | Ask an administrator                                  |
| Invalid definition            | Log entry with file and rule                             | The developer corrects the file                       |

#### Interaction Design

Input, feedback and disclosure follow the conventions of Home Assistant.

##### Input Methods

Touch, mouse, keyboard and assistive technology work as in every Home Assistant form. Voice control works when the user exposes the switch to a voice assistant; it is not exposed by the integration.

##### Feedback Mechanisms

- The switch shows the new state within 1 second.
- The sidebar changes at the same time.
- Errors appear as a message at the control or as a Repairs issue.
- No sound or vibration is added.

##### Progressive Disclosure

The options form shows titles only. The content of a dashboard is visible after it is switched on.

#### Usability Requirements

The targets below describe effective and efficient use in the sense of ISO 9241-11.

##### Learnability Standards

Help text in the form explains that dashboards are off by default and where they appear. The README explains every option, trigger and action.

##### Efficiency Requirements

Switching one dashboard takes one action on the device page. Switching several takes one submit in the options form.

##### Memorability Features

Title and icon are identical in the options form, the switch, the sidebar and Activity.

## References

All sources were accessed on 2026-12-30.

| ID  | Source                                                                                                                                                              |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| E1  | Triggers and conditions, Home Assistant Developer Docs, 2026, <https://developers.home-assistant.io/docs/automations>                                                |
| E2  | Firing events, Home Assistant Developer Docs, 2026, <https://developers.home-assistant.io/docs/integration_events/>                                                  |
| E3  | Data entry flow, Home Assistant Developer Docs, 2026, <https://developers.home-assistant.io/docs/data_entry_flow_index>                                              |
| E4  | Managing dashboards, Home Assistant, 2026, <https://www.home-assistant.io/dashboards/dashboards/>                                                                    |
| E5  | Registering custom dashboard strategies, Home Assistant Developer Blog, 2026, <https://developers.home-assistant.io/blog/2026/04/21/registering-custom-dashboard-strategies/> |
| E6  | 2026.7: Automations that speak your language, Home Assistant, 2026, <https://www.home-assistant.io/blog/2026/07/01/release-20267/>                                   |
| E7  | Home Assistant Core source, release 2026.12.3, components `lovelace`, `frontend` and `logbook`, 2026, <https://github.com/home-assistant/core>                       |
| E8  | Understanding Success Criterion 2.5.8: Target Size (Minimum), W3C, <https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html>                            |
| E9  | Input Validation Cheat Sheet, OWASP, <https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html>                                              |
| E10 | Logging Cheat Sheet, OWASP, <https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html>                                                                |

ISO/IEC 25010 and ISO 9241-11 are named for vocabulary only; their texts were not consulted.

## Conclusion

The feature turns the integration into a small, safe catalog of dashboards. Users decide what appears, Activity shows what changed, automations can react and act, and developers add a dashboard with one file.

## Appendices

**Definition file.** One file per dashboard: `custom_components/home_assistant_themes/dashboards/<identifier>.yaml`. A commented example is `docs/samples/dashboard.yaml`.

| Key               | Required | Type    | Rule                                                                    |
| ----------------- | -------- | ------- | ----------------------------------------------------------------------- |
| `title`           | Yes      | Text    | 1 to 64 printable characters without padding                            |
| `icon`            | Yes      | Text    | `mdi:` icon name                                                        |
| `require_admin`   | No       | Boolean | Default `false`; hides the dashboard from other users                   |
| `show_in_sidebar` | No       | Boolean | Default `true`                                                          |
| `config`          | Yes      | Mapping | Home Assistant dashboard configuration with either `views` or `strategy` |

**Validation rules.**

| Rule    | Requirement                                                                                                   |
| ------- | ------------------------------------------------------------------------------------------------------------- |
| DSH-R01 | The file is UTF-8 YAML of 256 KiB at most, without aliases, duplicate keys or custom tags; reported as TH-001, PF-001 or TR-VAL-03 |
| DSH-R02 | The file name is lowercase snake case, 32 characters at most; reported as TH-019 |
| DSH-R03 | The file has exactly the keys of the table above, with the given types                                        |
| DSH-R04 | `config` has a non-empty list `views` or a mapping `strategy`, not both, and no `resources`                   |
| DSH-R05 | Every `type` that is text is a native name: lowercase letters, digits, `-` and `_`, so `custom:` is refused   |
| DSH-R06 | Text, including the title and text in HTML notation, holds no remote, script or data address and no address that starts with two slashes; an address that a template builds at run time is found in the review of the file |
| DSH-R07 | Values are text, finite numbers, booleans, null, lists or mappings with text keys, nested 64 levels at most   |

**Event.** The event type is `home_assistant_themes_event`. Its context names the user when a user changed an entity.

| `type`               | Additional data                      |
| -------------------- | ------------------------------------ |
| `theme_changed`      | `theme`, `previous_theme`            |
| `dashboard_enabled`  | `dashboard`, `title`, `url_path`     |
| `dashboard_disabled` | `dashboard`, `title`, `url_path`     |

**Design alternatives considered.**

| Alternative                                  | Why it was not chosen                                                                                                    |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| Python or JavaScript module per dashboard    | Executable content is harder to review, and a script is not a native component                                           |
| Storage dashboards that users can edit       | An update could not replace them safely, and the collection of Home Assistant is not reachable for integrations          |
| Event entity instead of a bus event          | Recommended in general [E2], but its Activity entry names only the kind of change, not the dashboard; triggers cover discovery |
| Own actions for theme and dashboards         | The actions of the switch and select entities already do the same                                                        |

**Traceability.**

| Requirement                        | Tests                                                                      |
| ---------------------------------- | -------------------------------------------------------------------------- |
| DSH-01, DSH-SEC-02, DSH-SEC-04     | `tests/test_dashboards.py`, `tests/test_config_flow.py`                    |
| DSH-02, DSH-SEC-03                 | `tests/test_activity.py`                                                   |
| DSH-03                             | `tests/test_activity.py`                                                   |
| DSH-04, DSH-SEC-01, DSH-R01 to R07 | `tests/test_dashboard_catalog.py`, `tests/test_security.py`                |
| DSH-NF-01                          | `tests/test_performance.py`                                                |
| DSH-NF-05 to DSH-NF-08             | `tests/test_dashboards.py`, `tests/test_dashboard_catalog.py`              |

**Assumptions.**

> Assumption A2: dashboards ship with the integration. Loading definition files that users add to their own configuration folder is out of scope.

> Assumption A3: titles are written in one language in the definition file. Translated titles are out of scope until a second language is supported.

> Assumption A4: Activity entries are in English, like the entries of Home Assistant itself, because the platform offers no translation for them.

**Glossary.** Definition file: the YAML file of one dashboard. Identifier: the file name without the ending. Publish: make a dashboard available under its address. Activity: the Home Assistant page formerly named Logbook.

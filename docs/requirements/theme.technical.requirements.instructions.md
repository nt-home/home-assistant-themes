# Technical Requirements — Home Assistant Theme

| Field                   | Value                                                       |
| ----------------------- | ----------------------------------------------------------- |
| Document version        | 0.2 (draft)                                                 |
| Date                    | 2026-12-31                                                  |
| Owner                   | Project owner of the home-assistant-themes repository       |
| Status                  | Draft for review                                            |
| Security classification | Public (open-source, no personal or confidential data)      |
| Target platform         | Home Assistant Core 2026.11.0 and later (D14)               |

Evidence IDs such as E05 refer to the References section. Requirement IDs follow the pattern TR-AREA-nn. Assumptions are quoted lines starting with Assumption and are consolidated in the Appendices. This document is not legal advice; the licensing, accessibility and trademark statements need legal review before release.

## Overview

The project delivers one or more Home Assistant themes that restyle every user-facing surface of the Home Assistant frontend, not only dashboards, and that track the current Home Assistant theme specification. The technical foundation is a source-of-truth token set, a deterministic generator, an automated verification pipeline and a HACS-compatible release, so that the visual result stays correct as Home Assistant ships a new frontend every month.

**Implementation status.** The product is delivered as a custom integration (D7), and release 1.10.0 is the baseline of the table below, checked against the code on 2026-12-31. The generator, coverage manifest, render harness and compatibility monitor (M1 to M3, M6 and M7) are not built. The sections below keep describing them as the target design. Built means that code, a test or a workflow meets the requirement. Partly built names the gap. Open means that nothing in the repository meets it yet.

| Requirements                                    | Status       | Evidence or gap                                                                                                                                     |
| ----------------------------------------------- | ------------ | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| TR-ARC-01                                       | Built        | Theme packs are pure YAML; the three scripts belong to the integration (D13, D17, D19, D24, D25)                                                              |
| TR-ARC-02, TR-GEN-01, TR-GEN-05, TR-API-01      | Open         | No token files and no generator exist; the theme pack is edited by hand                                                                             |
| TR-ARC-03, TR-INF-01, TR-INF-02, TR-PRF-05      | Built        | `ci.yml` runs the local commands on a temporary runner with a read-only token and a 20 minute limit                                                 |
| TR-ARC-04, TR-INT-01                            | Superseded   | Packs live in `custom_components/home_assistant_themes/themes/`, and the HACS category is `integration` (D7)                                        |
| TR-GEN-02 to TR-GEN-04                          | Built        | `domain/validation.py` enforces the resulting file rules TH-002, TH-003, TH-004 and TH-007                                                          |
| TR-COV-01, TR-COV-02, TR-CMP-01, TR-INF-03      | Open         | No coverage manifest, rendered test, drift check or test container exists                                                                           |
| TR-COV-03, TR-COV-04, TR-CMP-03                 | Built        | The packs define the variable groups and `app-theme-color`; `domain/validation.py` rejects names without effect (TH-010)                            |
| TR-CMP-02                                       | Partly built | A non-blocking CI job runs the Python tests on the beta; no visual suite exists                                                                     |
| TR-CMP-04                                       | Open         | Releases carry the archive and the bill of materials, but no contrast or network evidence                                                           |
| TR-API-02, TR-API-03                            | Built        | The contract is kept in `docs/`, and `hacs.json` names 2026.11.0 (D14)                                                                              |
| TR-SEC-02 to TR-SEC-04                          | Built        | The workflows declare minimum permissions, and only a version tag starts a release; tag protection is a repository setting that was not checked      |
| TR-DAT-01, TR-DAT-02                            | Built        | The repository holds no screenshot and only synthetic test data                                                                                     |
| TR-DAT-03                                       | Not checked  | Secret scanning is a repository setting                                                                                                             |
| TR-VAL-01, TR-VAL-04                            | Partly built | Forbidden values and ineffective names are rejected; the value grammar and unknown names are not checked (D11)                                      |
| TR-VAL-02, TR-VAL-03                            | Built        | The runtime check is stricter than the requirement (D11)                                                                                            |
| TR-VAL-05, TR-VAL-06                            | Open         | They apply to the generator, which does not exist                                                                                                   |
| TR-INT-02, TR-INT-03, TR-DOC-01                 | Partly built | The README covers installation by copying and the known limits; it has no Marketplace steps, screenshots, coverage table or accessibility statement |
| TR-DEP-01                                       | Partly built | Test tools are pinned by version and actions by commit, but packages are not pinned by hash                                                         |
| TR-DEP-02, TR-DEP-03                            | Built        | The integration has no runtime dependency of its own                                                                                                |
| TR-PRF-01, TR-PRF-04                            | Built        | `domain/limits.py` holds the size limits, and a test limits blur to 24 px                                                                           |
| TR-PRF-02                                       | Partly built | Validation and `tests/test_security.py` forbid remote content; no request log of a rendered page exists                                             |
| TR-PRF-03, TR-SCL-01 to TR-SCL-03               | Open         | They need the generator and the render harness                                                                                                      |
| TR-ERR-01                                       | Partly built | Every validation error has an identifier and a message; no separate list of fixes exists                                                            |
| TR-ERR-02, TR-TST-03                            | Open         | They need the render harness                                                                                                                        |
| TR-ERR-03                                       | Built        | The README explains how to return to the standard theme                                                                                             |
| TR-TST-01, TR-TST-04                            | Partly built | Tests cover the runtime rules and hostile values; no table maps every requirement to a test                                                         |
| TR-TST-02                                       | Built        | All tests use synthetic data                                                                                                                        |
| TR-A11Y-01, TR-A11Y-02, TR-A11Y-05              | Built        | `tests/test_theme_packs.py` checks the main pairs; the resting outline of fields departs from 3:1 (D-D16)                                           |
| TR-A11Y-03, TR-A11Y-04                          | Open         | No rendered review of state colours and no axe scan exist                                                                                           |
| TR-PRV-01, TR-PRV-02                            | Built        | The product has no telemetry, and the README says so                                                                                                |
| TR-PRV-03                                       | Open         | The repository has no issue templates                                                                                                               |
| TR-REL-01, TR-REL-03                            | Built        | `release.yml` builds from the tag, and the changelog follows Keep a Changelog                                                                       |
| TR-REL-02                                       | Partly built | The release notes state the minimum version but no tested versions, checksum or attestation reference                                               |
| TR-REL-04                                       | Not checked  | It is a service level, and no high-impact fault is recorded                                                                                         |

### Purpose and Alignment

The project exists so that a Home Assistant user can switch the entire interface (dashboards, sidebar, header, settings panels, dialogs, forms, energy, history, map, code editors, charts and browser chrome) to a coherent, accessible look by selecting one theme. Home Assistant defines themes as named maps of CSS custom properties under `frontend: themes:`, with optional `light` and `dark` sub-maps under a `modes` key (E01). The frontend adds the `--` prefix to every key and sets the variables on the page (E05). Technical choices therefore have to guarantee correct YAML, complete variable coverage and measurable accessibility.

| Business objective                          | User need                                                  | Technical choice family                                                                        | Requirement area |
| ------------------------------------------- | ---------------------------------------------------------- | ---------------------------------------------------------------------------------------------- | ---------------- |
| Full-interface theming, not only dashboards | One consistent look on every screen                        | Surface coverage manifest mapped to variables and visual tests                                 | TR-COV           |
| Always current with Home Assistant          | Theme keeps working after monthly upgrades                 | Compatibility matrix against stable and beta releases, drift detection against frontend source | TR-CMP           |
| Easy install and trust                      | Install from HACS or by copying one file                   | HACS theme layout, tagged releases, attested artefacts                                         | TR-REL, TR-SEC   |
| Readable and usable for everyone            | Sufficient contrast, visible focus, no colour-only meaning | WCAG 2.2 AA gates in CI, optional high-contrast variant                                        | TR-A11Y          |
| Low maintenance                             | Few hand-edited values, no regressions                     | Token files plus generator, committed generated output                                         | TR-GEN           |
| Privacy by default                          | Theme never contacts third parties                         | Value allow-list that forbids remote URLs, no JavaScript                                       | TR-SEC           |

**Security classification.** The application is a public, open-source artefact consisting of static YAML, documentation and test tooling. It processes no personal data and holds no secrets at runtime. The data classification is Public. The protection level that follows is integrity and availability of the published release (no tampering, no malicious value injection), plus protection of the maintainers' accounts and CI secrets. Confidentiality controls apply only to the repository's own credentials.

> Assumption A01: The project's working name is "Home Assistant Theme" and the first deliverable is a single theme family with light and dark modes. The final theme name and visual identity are not yet decided. (Closed: D9 sets the names, and release 1.0.0 set the visual identity.)

### Technical Hypothesis

**Problem.** Home Assistant exposes hundreds of undocumented or partially documented variables. The official page documents only `primary-color`, `accent-color`, the `state-*` patterns and three panel backgrounds, and warns that other variables in `color.globals.ts` may change between releases (E01). Over the last year the frontend introduced semantic design tokens and removed or neutralised many older variables (E08). A hand-maintained YAML file therefore tends to cover only dashboards and to break silently after upgrades.

**Approach.** Keep design intent in a small set of tokens, generate the final theme YAML deterministically, and verify the output against three independent oracles: the Home Assistant frontend source (variable names), WCAG 2.2 maths (contrast) and a real Home Assistant instance rendered in a browser (visual and accessibility results). Larger community themes already follow the template-and-generate pattern and commit the generated file (E26, E27).

**Rationale.** Home Assistant resolves a theme in layers: default theme variables, then the theme's top-level variables, then the selected mode's variables (E01). Colour palettes derive automatically from `primary-color` unless the theme defines its own `ha-color-primary-*` keys (E05). A generator can exploit both rules on purpose, and a validator can prove that every required variable is present.

**How each challenge is overcome.**

- Incomplete coverage is addressed by a surface coverage manifest (TR-COV-01) that fails CI when a surface has no variable or no screenshot test.
- Upgrade drift is addressed by a monthly compatibility job that compares the manifest with `src/resources/theme` in the frontend repository (E04) and runs the visual suite on the beta release.
- Accessibility regressions are addressed by computed contrast checks on every foreground and background pair plus axe-core scans of rendered pages (E14, E16).
- Supply-chain risk is addressed by pinned dependencies, read-only workflow tokens and attested releases (E17, E19).

**What will be validated.** The assumptions below are validated in the first implementation iteration.

> Assumption A02: The mapping of variables to surfaces in Appendix tables is derived from variable names and release notes, not from a trace of component source. Task TR-COV-02 confirms every mapping by inspection and by rendered tests.

> Assumption A03: Home Assistant's profile "Auto" theme choice and the exact variables read by the Android and iOS companion apps could not be confirmed from source and are validated empirically. A later source audit established that the login, onboarding and authorisation pages do not load user themes and that the neon map style cannot be themed.

## System Architecture

The system is a build-and-verify pipeline that turns design tokens into a Home Assistant theme file, plus the distribution and runtime path through HACS and the user's Home Assistant instance.

### High-Level Architecture

**Pattern.** A static generation pipeline with a verification gate (pipes-and-filters). Inputs are declarative token files. The generator is pure and deterministic. Validators are independent read-only filters. The only runtime artefact is a YAML file that Home Assistant already knows how to load, so no runtime component is added to the user's system.

```mermaid
flowchart TD
    subgraph CONTRIB["Contributor zone - untrusted input"]
        TOK["Token source files"]
        MAN["Surface coverage manifest"]
    end
    subgraph BUILD["Build zone - CI with read-only token"]
        GEN["Theme generator"]
        VAL["Static validators<br/>yamllint, value allow-list, variable check"]
        CON["Contrast checker<br/>WCAG 2.2"]
        VIS["Visual and accessibility harness<br/>Playwright and axe-core"]
    end
    subgraph REL["Release zone - protected tag and attestation"]
        PKG["Release packager"]
        GH["GitHub release and attestation"]
    end
    subgraph USER["User zone - Home Assistant instance"]
        HACS["HACS or manual copy"]
        HA["Home Assistant frontend integration"]
        FE["Browser frontend"]
    end
    TOK --> GEN
    MAN --> VAL
    GEN --> VAL
    VAL --> CON
    CON --> VIS
    VIS --> PKG
    PKG --> GH
    GH --> HACS
    HACS --> HA
    HA --> FE
```

The diagram shows contributor input flowing through generation and three verification gates into a release, then to the user's Home Assistant. Trust boundaries separate untrusted contributions, the CI build, the protected release step and the user's instance.

| Decision                                                  | Alternatives considered                                    | Rationale                                                                                                                                                           |
| --------------------------------------------------------- | ---------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Generate YAML from tokens                                 | Hand-edited YAML; JavaScript module via `extra_module_url` | Pure YAML needs no code execution on the user's system; generation removes duplication. JavaScript is excluded for privacy and supply-chain reasons (see TR-VAL-02) |
| Commit generated output                                   | Generate only at release time                              | Users and HACS read the file directly from the repository; reviews see exact diffs (E10, E26)                                                                       |
| One theme file per repository, several named themes in it | Several files                                              | HACS manages only the first theme file when more than one exists (E10)                                                                                              |
| `modes` with `light` and `dark` in each theme             | Separate light and dark theme names                        | Both modes let the user choose the mode in the profile, and a theme with only one mode forces that mode (E01, E05)                                                  |
| Real Home Assistant instance as test oracle               | Static checks only                                         | Variables are undocumented and change; only rendering proves coverage                                                                                               |
| Own palette or derived palette selectable per theme       | Always derived                                             | Defining any `ha-color-primary-*` key disables auto-generation, which gives exact control when needed (E05)                                                         |

**Requirements.**

| ID        | Requirement                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TR-ARC-01 | The deliverable theme shall be pure YAML containing only variable definitions; it shall not require `extra_module_url`, `extra_js_url_es5`, card-mod or any other custom frontend code. The optional scripts of the integration, the iframe bridge (D13), the font and component bridge (D17, D18) and the app theme (D19), are the only frontend scripts and are not part of the theme file; they carry no visual value of their own (D20) |
| TR-ARC-02 | The generator shall be deterministic: identical inputs produce byte-identical output on every supported platform                                                                                                                                                                                                                                                                                                                            |
| TR-ARC-03 | Each verification stage shall be runnable locally and in CI with the same command                                                                                                                                                                                                                                                                                                                                                           |
| TR-ARC-04 | The repository shall contain exactly one file under `themes/` and that file shall be directly usable via `!include_dir_merge_named` (E01, E10)                                                                                                                                                                                                                                                                                              |

### Technology Stack

Versions below are minimums or policies. Exact versions are fixed in lock files at implementation time and recorded in the release notes.

| Layer                            | Technology                                                                      | Version policy                                                                      | Licence                              | Justification linked to constraint                                                             |
| -------------------------------- | ------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- | ------------------------------------ | ---------------------------------------------------------------------------------------------- |
| Target platform                  | Home Assistant Core and its bundled frontend                                    | Tested on the latest stable (2026.12.x, E07) and the two preceding monthly releases | Apache-2.0 (frontend, E24)           | Themes must follow the current frontend; monthly cadence (E22)                                 |
| Theme format                     | YAML under `frontend: themes:`                                                  | As specified by E01                                                                 | Not applicable                       | Mandatory platform format                                                                      |
| Token and generator language     | Python                                                                          | A currently supported 3.x release, pinned in CI                                     | PSF                                  | Same ecosystem as Home Assistant Core tooling and the existing community generators (E26, E27) |
| Templating                       | Jinja2                                                                          | Latest stable, pinned by hash                                                       | BSD-3-Clause                         | Template-driven output used by existing themes (E26)                                           |
| YAML parsing and emitting        | PyYAML or a YAML 1.1 compatible equivalent                                      | Pinned by hash                                                                      | MIT                                  | Output must be YAML that Home Assistant's loader accepts                                       |
| Lint                             | yamllint                                                                        | Pinned                                                                              | GPL-3.0 (tool only, not distributed) | Same lint as the community template (E10)                                                      |
| Colour maths                     | Small internal module implementing sRGB relative luminance and OKLCH conversion | Internal                                                                            | Project licence                      | WCAG formula is normative (E14); avoids dependency                                             |
| Test runner (generator)          | pytest                                                                          | Pinned                                                                              | MIT                                  | Unit and property tests                                                                        |
| Visual and accessibility harness | Playwright and `@axe-core/playwright` on Node.js LTS                            | Pinned, browser build pinned by container image                                     | Apache-2.0 / MPL-2.0                 | Screenshot assertions and WCAG tag scans (E15, E16)                                            |
| Test instance                    | Official Home Assistant container with the `demo` integration                   | Matrix of tested versions                                                           | Apache-2.0                           | Realistic entities without real devices (E21)                                                  |
| Config validation                | `hass --script check_config`                                                    | Same version as the test instance                                                   | Apache-2.0                           | Official configuration check (E20)                                                             |
| CI and release                   | GitHub Actions, `hacs/action`, GitHub artifact attestations                     | Actions pinned to commit SHA                                                        | Service terms                        | HACS validation and provenance (E13, E17, E19)                                                 |
| Dependency updates               | Dependabot or Renovate                                                          | Weekly                                                                              | Not applicable                       | Keeps pins current (E13, E17)                                                                  |

> Assumption A04: Python and Node.js are chosen because the community generators and Playwright tooling use them. No source code exists yet in the repository, so the choice is not constrained by existing code. (Closed: Python 3.14 is in use for the integration and its tests, and Node.js is not used.)

**Third-party assessment.** Each dependency is reviewed for maintenance, advisories and licence before it is added (see Third-Party Dependencies). Anything with a viral licence is allowed only as a development tool that is not redistributed.

### Infrastructure Design

There is no hosted service. Infrastructure consists of the maintainer's workstation or dev container, GitHub (repository, Actions runners, releases), a throw-away Home Assistant test container used by CI, and the end user's own Home Assistant instance.

```mermaid
flowchart LR
    subgraph DEV["Developer workstation or dev container"]
        IDE["Editor and local pipeline"]
    end
    subgraph GHB["GitHub"]
        REPO["Repository with protected main branch"]
        RUN["Hosted runners"]
        REL["Releases and attestations"]
    end
    subgraph TEST["Ephemeral test network inside runner"]
        HAC["Home Assistant container<br/>demo integration"]
        PW["Playwright browser container"]
    end
    subgraph ENDU["End-user network"]
        HAI["Home Assistant instance"]
        HAC2["HACS"]
        BR["User browser or companion app"]
    end
    IDE -->|"push, pull request"| REPO
    REPO -->|"workflow trigger"| RUN
    RUN --> HAC
    PW -->|"HTTP on localhost"| HAC
    RUN -->|"publish"| REL
    REL -->|"download over HTTPS"| HAC2
    HAC2 --> HAI
    HAI -->|"theme variables"| BR
```

The diagram shows developers pushing to GitHub, runners starting an isolated Home Assistant and browser pair for tests, and releases flowing over HTTPS to HACS on the user's instance.

| Concern      | Decision                                                                                                               | Meets need                         |
| ------------ | ---------------------------------------------------------------------------------------------------------------------- | ---------------------------------- |
| Deployment   | Release = Git tag plus GitHub release; HACS installs the latest release and lets users pick one of the last five (E10) | Simple rollback and version choice |
| Network      | Test containers communicate only on the runner's loopback; no outbound access beyond image and package fetches         | Isolation, no secrets exposure     |
| Scalability  | Test matrix (Home Assistant versions × modes × viewports × surfaces) runs as parallel jobs                             | CI time within target              |
| Secrets      | None needed for tests; release job uses the workflow's short-lived token with only the permissions it needs (E17, E19) | Least privilege                    |
| Environments | Local, pull-request CI, beta-compatibility CI, release                                                                 | Clear promotion path               |

| ID        | Requirement                                                                                                                 |
| --------- | --------------------------------------------------------------------------------------------------------------------------- |
| TR-INF-01 | CI shall run the full verification in an ephemeral environment that is destroyed after the job                              |
| TR-INF-02 | CI jobs for pull requests shall run with a read-only `GITHUB_TOKEN` and no repository secrets (E17)                         |
| TR-INF-03 | The Home Assistant test container image shall be referenced by version tag per matrix entry and recorded in the test report |

## Technical Design

The design consists of build-time modules, the interface contracts with Home Assistant and HACS, and a file-based data model for tokens, themes and coverage.

### Module Specifications

| Module                              | Responsibility                                                                           | Functional requirement served | Interfaces and protocol                  | Data flows                                | Security controls                                                   | User experience contribution |
| ----------------------------------- | ---------------------------------------------------------------------------------------- | ----------------------------- | ---------------------------------------- | ----------------------------------------- | ------------------------------------------------------------------- | ---------------------------- |
| M1 Token sources                    | Hold palette, semantic roles, typography, radius, spacing, shadow and per-mode overrides | TR-GEN-01                     | YAML files read by M2                    | Files to M2                               | Schema-validated; allow-list of value types                         | Consistent look across modes |
| M2 Generator                        | Render tokens into `themes/<name>.yaml`                                                  | TR-GEN-02, TR-GEN-03          | CLI, file I/O                            | M1 and templates to theme file            | No network, no code evaluation of token values, pinned dependencies | Reproducible themes          |
| M3 Coverage manifest                | List every UI surface, its variables and its test                                        | TR-COV-01                     | Markdown or YAML table read by M4 and M6 | Manifest to M4, M6                        | Reviewed on every change                                            | Every screen themed          |
| M4 Validator                        | Lint, value allow-list, quoting, variable-name check against frontend source, size limit | TR-VAL-01 to TR-VAL-04        | CLI, exit codes, annotations             | Theme file and manifest to report         | Rejects remote URLs and unknown syntax                              | No broken or unsafe themes   |
| M5 Contrast checker                 | Compute WCAG ratios for declared text, UI and state pairs in each mode                   | TR-A11Y-01 to TR-A11Y-04      | CLI                                      | Theme file to ratio table                 | Pure computation                                                    | Readable interface           |
| M6 Visual and accessibility harness | Start Home Assistant, apply the theme, capture screenshots and run axe-core              | TR-TST-01 to TR-TST-04        | Playwright over HTTP on loopback         | Browser and HA to screenshots and reports | Isolated container, no credentials beyond a generated test user     | Verified rendering           |
| M7 Compatibility monitor            | Diff manifest against frontend `src/resources/theme` and run suite on beta               | TR-CMP-01, TR-CMP-02          | GitHub API read, scheduled workflow      | Frontend source to drift report           | Read-only token                                                     | Fast reaction to upgrades    |
| M8 Release packager                 | Version, changelog, attestation, HACS metadata                                           | TR-REL-01 to TR-REL-04        | GitHub release API                       | Verified artefacts to release             | Protected tag, attestation (E19)                                    | Simple install and rollback  |
| M9 Documentation and gallery        | README, screenshots, install guide, coverage table                                       | TR-DOC-01                     | Markdown, images                         | Test screenshots to docs                  | No external embeds                                                  | Trust and discoverability    |

```mermaid
flowchart LR
    M1["M1 Token sources"] --> M2["M2 Generator"]
    M2 --> M4["M4 Validator"]
    M3["M3 Coverage manifest"] --> M4
    M3 --> M6["M6 Visual and accessibility harness"]
    M4 --> M5["M5 Contrast checker"]
    M2 --> M5
    M5 --> M8["M8 Release packager"]
    M6 --> M8
    M7["M7 Compatibility monitor"] --> M3
    M6 --> M9["M9 Documentation and gallery"]
    M8 --> M9
```

The diagram shows tokens feeding the generator, the manifest feeding validation and tests, and the verified results feeding the release and documentation.

```mermaid
sequenceDiagram
    participant C as Contributor
    participant CI as CI workflow
    participant G as M2 Generator
    participant V as M4 Validator
    participant K as M5 Contrast checker
    participant H as M6 Harness
    C->>CI: open pull request
    CI->>G: generate theme from tokens
    G-->>CI: themes file
    CI->>V: validate file and manifest
    V-->>CI: report
    CI->>K: check contrast per mode
    K-->>CI: ratio table
    CI->>H: render surfaces on Home Assistant
    H-->>CI: screenshots and axe results
    CI-->>C: status checks and artefacts
```

The sequence shows how a pull request passes through generation, validation, contrast checking and rendering before the contributor receives results.

**Functional requirements.**

| ID        | Requirement                                                                                                                                                                                                                                                                                                                                                               |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TR-GEN-01 | Token files shall define every colour once and reference it by role; mode-specific values shall be declared per mode                                                                                                                                                                                                                                                      |
| TR-GEN-02 | The generator shall write variable keys without the `--` prefix and quote every value that begins with `#` (E01)                                                                                                                                                                                                                                                          |
| TR-GEN-03 | The generator shall emit a `modes` block with both `light` and `dark` for each theme so that the user can choose the mode (E01)                                                                                                                                                                                                                                           |
| TR-GEN-04 | The generator shall either omit all `ha-color-primary-*` keys (to use Home Assistant's derived palette) or emit the complete scale `05, 10, 20, 30, 40, 50, 60, 70, 80, 90, 95`, never a partial scale (E05)                                                                                                                                                              |
| TR-GEN-05 | Where a variable is a hex colour, the generator shall emit a matching `rgb-<name>` key only when the theme needs a value different from the automatic companion that Home Assistant derives (E05)                                                                                                                                                                         |
| TR-COV-01 | The coverage manifest shall list every surface in Appendix surface table, the variables that style it and at least one visual test per mode; CI shall fail when any surface lacks an entry                                                                                                                                                                                |
| TR-COV-02 | Every variable-to-surface mapping shall be confirmed by inspecting component source or by a rendered difference test before the first release                                                                                                                                                                                                                             |
| TR-COV-03 | The theme shall define the variable groups in the Appendix catalogue for: primary and accent, text, backgrounds, cards, borders and dividers, status, inputs, sidebar, header, panel backgrounds, tables, dialogs, switches and sliders, chips and buttons, energy, history, code editor, chart palette, state colours, typography, radius, spacing, shadow and animation |
| TR-COV-04 | The theme shall set `app-theme-color` for each mode so that the browser's theme colour matches the interface (E05)                                                                                                                                                                                                                                                        |
| TR-CMP-01 | A scheduled job shall compare variable names in the manifest with the frontend repository's `src/resources/theme` directory and open an issue on any addition, removal or rename (E04)                                                                                                                                                                                    |
| TR-CMP-02 | A scheduled job shall run the visual suite against the current beta release during each monthly beta period (E22)                                                                                                                                                                                                                                                         |
| TR-CMP-03 | The theme shall not depend on variables that Home Assistant has declared to have no effect; the list in the Appendix shall be updated each release (E08)                                                                                                                                                                                                                  |

### API Design

The system exposes no network API. Its interfaces are file and service contracts with Home Assistant and HACS.

| Interface                | Style                                            | Consumer                            | Contract                                                                                                                                                                     |
| ------------------------ | ------------------------------------------------ | ----------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Theme file               | Declarative YAML                                 | Home Assistant frontend integration | Map of theme name to variable map; optional `modes.light` and `modes.dark`; all values strings; hex quoted (E01)                                                             |
| `frontend.reload_themes` | Home Assistant action, no parameters, admin only | User or automation                  | Reloads themes from `configuration.yaml` without restart (E03)                                                                                                               |
| `frontend.set_theme`     | Home Assistant action, admin only                | User or automation                  | `name` for light, `name_dark` for dark; at least one required; omitted fields keep their value; `default` selects the standard theme, `none` removes the dark override (E02) |
| `hacs.json`              | JSON manifest                                    | HACS                                | `name` required; optional `homeassistant` minimum version (E11)                                                                                                              |
| Generator CLI            | Command line                                     | Maintainer, CI                      | `generate`, `validate`, `contrast`, `coverage`, exit code 0 on success, non-zero on any failure                                                                              |
| Report format            | Markdown and JUnit-style XML                     | CI, contributors                    | Stable names for checks; one line per failure                                                                                                                                |

```mermaid
sequenceDiagram
    participant A as Administrator
    participant HAC as Home Assistant Core frontend integration
    participant FE as Browser frontend
    participant YF as Theme file
    A->>HAC: frontend.reload_themes
    HAC->>YF: read themes from configuration
    YF-->>HAC: theme definitions
    A->>HAC: frontend.set_theme name and name_dark
    HAC-->>A: stored default theme names
    FE->>HAC: request available themes
    HAC-->>FE: theme variable maps
    FE->>FE: choose mode, layer variables, set --key on page
    FE-->>A: themed interface
```

The sequence shows an administrator reloading and selecting a theme, and the browser fetching the theme maps and applying them as CSS variables.

**Security measures and risk controls.** Because no network API is defined, the OWASP API Security Top 10 risks are mapped to the interfaces that exist.

| Risk                                                                | Control                                                                                               |
| ------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| Broken access control on actions                                    | Reliance on Home Assistant's admin-only actions; the project adds no endpoints (E02, E03)             |
| Unrestricted resource consumption                                   | Theme file size limit (TR-PRF-01); generator input size limit                                         |
| Server-side request forgery and unsafe consumption of external data | Generator and theme perform no network access; compatibility monitor reads only the public GitHub API |
| Security misconfiguration                                           | Pinned workflows, read-only tokens, protected branches (E17)                                          |
| Improper inventory management                                       | `hacs.json` minimum Home Assistant version and release notes list the tested versions                 |

| ID        | Requirement                                                                                                 |
| --------- | ----------------------------------------------------------------------------------------------------------- |
| TR-API-01 | Generator CLI commands shall be documented in the README and return deterministic exit codes                |
| TR-API-02 | Documentation of the YAML contract shall be kept in the repository and updated with every release           |
| TR-API-03 | `hacs.json` shall set `name` and shall set `homeassistant` to the oldest release in the tested matrix (E11) |

### Database Design

No database is used. The data model is a set of version-controlled files. Git provides history, access control and integrity.

```mermaid
erDiagram
    THEME_FAMILY ||--|{ THEME : "contains"
    THEME ||--|{ MODE : "has light and dark"
    TOKEN_SET ||--|{ TOKEN : "defines"
    TOKEN ||--o{ VARIABLE_BINDING : "feeds"
    THEME ||--|{ VARIABLE_BINDING : "emits"
    SURFACE ||--|{ COVERAGE_ENTRY : "tracked by"
    COVERAGE_ENTRY }o--|{ VARIABLE_BINDING : "references"
    COVERAGE_ENTRY ||--|{ TEST_EVIDENCE : "proved by"
    THEME_FAMILY {
        string name PK "Public"
        string version "Public"
    }
    THEME {
        string key PK "Public"
        string family FK "Public"
    }
    MODE {
        string theme FK "Public"
        string kind "light or dark"
    }
    TOKEN {
        string id PK "Public"
        string value "Public"
    }
    VARIABLE_BINDING {
        string name PK "Public"
        string mode "Public"
        string tokenRef FK "Public"
    }
    SURFACE {
        string id PK "Public"
        string title "Public"
    }
    COVERAGE_ENTRY {
        string surfaceId FK "Public"
        string variable FK "Public"
    }
    TEST_EVIDENCE {
        string testId PK "Public"
        string result "Public"
    }
```

The diagram shows families, themes and modes emitting variable bindings from tokens, with surfaces linked to bindings and test evidence through the coverage manifest.

| Aspect                      | Decision                                                                                                                                                              |
| --------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Technology                  | Plain YAML and Markdown files in Git; no server database is justified for a static artefact                                                                           |
| Classification              | All entities are Public; no personal data is stored                                                                                                                   |
| Encryption                  | Transport encryption by GitHub (HTTPS and SSH); no at-rest encryption beyond GitHub's own                                                                             |
| Access control              | Write access limited to maintainers; protected main branch; pull-request review required                                                                              |
| Backup and lifecycle        | Git history is the record; a second remote mirror is kept; releases are immutable once published; deprecated releases are marked in the changelog rather than deleted |
| Retention of test artefacts | Screenshots and reports retained 90 days in CI and attached to releases for the released version                                                                      |

> Assumption A05: Retention of 90 days for CI artefacts follows the default GitHub retention setting and is not a project requirement that has been confirmed with the owner.

## Security Implementation

The security objectives are integrity of the published theme, privacy of users (no third-party requests) and protection of the maintainers' accounts and pipeline. The baseline follows the NIST SSDF and OpenSSF Scorecard practices used for open-source repositories (E18) and the GitHub Actions hardening guidance (E17).

### Threat Model

**Method.** STRIDE applied to the data flow diagram below, with likelihood and impact rated Low, Medium or High. Assets are the theme file, the release artefacts, the maintainers' credentials, the CI configuration and users' browsers. The attack surface is pull requests, workflow files, dependencies, release assets, the theme value grammar and the HACS installation path.

```mermaid
flowchart LR
    subgraph TB1["Trust boundary 1 - Public contributors"]
        EXT["Contributor or attacker"]
    end
    subgraph TB2["Trust boundary 2 - GitHub and CI"]
        PR["Pull request and workflow files"]
        CIJ["CI jobs"]
        DEP["Package registries"]
        REL["Release artefacts"]
    end
    subgraph TB3["Trust boundary 3 - User instance"]
        HACS["HACS"]
        HA["Home Assistant"]
        BRW["Browser"]
    end
    EXT -->|"T01 malicious value, T02 workflow change"| PR
    PR --> CIJ
    DEP -->|"T03 compromised package"| CIJ
    CIJ -->|"T04 tampered artefact"| REL
    REL --> HACS
    HACS --> HA
    HA -->|"T01 remote URL request, T05 renamed variable"| BRW
    EXT -->|"T09 account takeover"| REL
```

The diagram shows where threats T01 to T09 enter: contributions, dependencies, release artefacts, the user's browser and maintainer accounts. T06, T07, T08 and T10 act on the content of the theme itself.

| ID  | Threat                                                                                                                     | STRIDE                                       | Business impact               | Likelihood | Risk   | Mitigation                                                                                                                               | Residual risk |
| --- | -------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------- | ----------------------------- | ---------- | ------ | ---------------------------------------------------------------------------------------------------------------------------------------- | ------------- |
| T01 | Theme value contains a remote `url()`, font or image that leaks the user's IP address and browser details to a third party | Information disclosure                       | Loss of user trust            | Medium     | Medium | Value allow-list forbids remote URLs; only inline `data:` images up to the size limit may appear; reviewer checklist                     | Low           |
| T02 | Pull request edits a workflow to read secrets or push to the repository                                                    | Elevation of privilege                       | Compromised releases          | Medium     | High   | Pull-request workflows use `pull_request`, read-only token, no secrets; workflow files require owner review; actions pinned to SHA (E17) | Low           |
| T03 | A generator dependency or action is compromised                                                                            | Tampering                                    | Malicious output in release   | Low        | Medium | Hash-pinned lock files, Dependabot, dependency review, output diff review of the generated file                                          | Low           |
| T04 | Release artefact differs from the reviewed source                                                                          | Tampering                                    | Users install altered theme   | Low        | High   | Release built only from a protected tag by CI; artifact attestation verified with `gh attestation verify` (E19)                          | Low           |
| T05 | Home Assistant removes or renames a variable                                                                               | Denial of service (loss of styling)          | Broken surfaces after upgrade | High       | Medium | TR-CMP-01 and TR-CMP-02; compatibility matrix; release notes list the tested versions                                                    | Medium        |
| T06 | A state or status colour is unreadable or relies on colour alone                                                           | Repudiation of safe use (accessibility harm) | Users miss alarms or states   | Medium     | High   | Contrast gates for text and non-text pairs, state colours included (E14); do not use colour alone                                        | Low           |
| T07 | Unquoted hex value is read as a YAML comment and silently dropped (E01)                                                    | Tampering (accidental)                       | Missing styling               | Medium     | Low    | Generator always quotes; validator parses output and checks every key                                                                    | Low           |
| T08 | Crafted value with unusual CSS syntax breaks styling                                                                       | Tampering                                    | Broken rendering              | Low        | Low    | Allow-list grammar; frontend applies values as style properties, so the impact is limited to styling                                     | Low           |
| T09 | Maintainer account takeover                                                                                                | Spoofing                                     | Malicious release             | Low        | High   | Two-factor authentication, branch and tag protection, release requires second maintainer when more than one exists                       | Medium        |
| T10 | Use of Home Assistant or third-party branding implies endorsement or violates a licence                                    | Repudiation (legal)                          | Takedown                      | Low        | Medium | Descriptive use only, no logos, licence file present, notices checked in CI                                                              | Low           |

> Assumption A06: Risk ratings are the author's estimates in the absence of project telemetry and need review by the owner.

### Authentication and Authorization

The theme has no runtime identity system. Access control exists in three places.

| Area           | Requirement                                                                                                                                                                                                                   |
| -------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Home Assistant | Selecting a system-wide theme uses the admin-only actions `frontend.set_theme` and `frontend.reload_themes` (E02, E03); each user may also select a theme in their own profile (E01). The project adds no authorization logic |
| Repository     | Maintainers use two-factor authentication; `main` is protected; pull-request review is required; direct pushes and force pushes are blocked; tags are protected                                                               |
| CI             | Workflows declare minimum `permissions`; release jobs request only `contents`, `id-token` and `attestations` write permissions needed for attestations (E19); no long-lived personal tokens                                   |

| ID        | Requirement                                                                    |
| --------- | ------------------------------------------------------------------------------ |
| TR-SEC-02 | No workflow shall use `pull_request_target` with checkout of untrusted code    |
| TR-SEC-03 | Every workflow shall set top-level `permissions` to the minimum required (E17) |
| TR-SEC-04 | Releases shall be created only by a workflow triggered from a protected tag    |

### Cryptography

The theme performs no encryption. Cryptography is used only for transport and for integrity of releases.

| Use               | Requirement                                                                                                                                                           |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Transport         | All fetches by CI, HACS and maintainers use HTTPS with TLS 1.2 or higher as provided by GitHub; no custom TLS code                                                    |
| Release integrity | Artifact attestations (Sigstore based) created in CI and verifiable with the GitHub CLI (E19); a SHA-256 checksum of the theme file is published in the release notes |
| Commit signing    | Maintainers sign commits and tags where their platform permits                                                                                                        |
| Key management    | No project-held private keys; signing identities are short-lived OIDC identities issued to the workflow (E19)                                                         |
| Random generation | Not required; the generator contains no random behaviour (TR-ARC-02)                                                                                                  |
| Crypto agility    | Checksums and attestations use whatever algorithms GitHub currently supports; the documentation names no deprecated algorithm                                         |

> Assumption A07: SLSA level claims are not made because the GitHub attestation documentation reviewed does not state a level (E19). A target level can be added after review.

### Data Protection

| Data class             | Examples                                                       | Protection                                                                             |
| ---------------------- | -------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| Public                 | Theme file, tokens, documentation, screenshots                 | Integrity by Git and attestation                                                       |
| Test credentials       | Generated test user for the temporary Home Assistant container | Created per run, never stored, never reused; no real Home Assistant data is used (E21) |
| Maintainer credentials | GitHub accounts, any release secrets                           | Two-factor authentication, no secrets in code, secret scanning enabled                 |
| User data              | None processed                                                 | The theme never reads entity data, states or attributes                                |

| ID        | Requirement                                                                                                                         |
| --------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| TR-DAT-01 | The repository shall contain no screenshots or fixtures that include real names, addresses, locations, tokens or device identifiers |
| TR-DAT-02 | Screenshots shall be produced only from the demo integration or synthetic entities (E21)                                            |
| TR-DAT-03 | Secret scanning and push protection shall be enabled on the repository                                                              |

### Input Validation and Output Encoding

The inputs are token files and contributor changes. The output is YAML read by Home Assistant. There is no user-facing web application hosted by the project, so Content Security Policy headers do not apply; the Home Assistant frontend controls its own CSP.

| ID        | Requirement                                                                                                                                                                                                                                                                                                                                                                                                                           |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TR-VAL-01 | Token files shall be validated against a schema with an allow-list of value types: quoted hex colours, `rgb()`, `rgba()`, `hsl()`, `hsla()`, `oklch()`, `var(--name)` references to existing variables, numbers with CSS length or time units, CSS keywords (such as `none` and `transparent`), `linear-gradient()` built only from permitted colours, `box-shadow` lists, and font family lists made of generic or system font names |
| TR-VAL-02 | The validator shall reject `url()` values except `data:image/svg+xml` and `data:image/png` payloads not larger than 16 KiB each, reject `@import`, `expression()`, `javascript:` and any value containing `;`, `{`, `}` or a newline                                                                                                                                                                                                  |
| TR-VAL-03 | The validator shall reject unquoted hex scalars, duplicate keys and keys that start with `--` (the frontend adds the prefix, E05)                                                                                                                                                                                                                                                                                                     |
| TR-VAL-04 | The validator shall warn on any variable name not present in the frontend's current theme source or in the manifest, and fail on names listed as having no effect (E04, E08)                                                                                                                                                                                                                                                          |
| TR-VAL-05 | The generator shall emit YAML through a YAML library with explicit string quoting, never by raw string concatenation of untrusted values                                                                                                                                                                                                                                                                                              |
| TR-VAL-06 | Documentation generated from tokens shall escape Markdown special characters                                                                                                                                                                                                                                                                                                                                                          |

> Assumption A08: The 16 KiB limit for inline images and the decision to allow only inline images are project policy chosen to keep the file small and offline; they are not Home Assistant requirements.

## Integration Implementation

The only integrations are Home Assistant itself, HACS, GitHub and the test tooling.

### External Systems Integration

| System                              | Direction                     | Protocol and format                              | Authentication                                | Rate limits and errors                                    | Fallback                      |
| ----------------------------------- | ----------------------------- | ------------------------------------------------ | --------------------------------------------- | --------------------------------------------------------- | ----------------------------- |
| Home Assistant frontend integration | Theme consumed by HA          | YAML under `frontend: themes:` (E01)             | None                                          | A malformed file fails `check_config` or is ignored       | Default theme remains active  |
| HACS                                | Distribution to users         | GitHub release assets and `hacs.json` (E10, E11) | None for public repository                    | GitHub API limits apply to HACS                           | Manual copy of the theme file |
| GitHub Actions and API              | Build and release             | HTTPS, JSON                                      | Workflow token with minimum permissions (E17) | Retries with backoff for read calls                       | Local pipeline run            |
| Frontend source repository          | Read by compatibility monitor | GitHub API, raw files (E04)                      | Unauthenticated or read-only token            | On failure the job reports a warning and retries next run | Previous drift report remains |
| Home Assistant test container       | Test oracle                   | HTTP on loopback, WebSocket                      | Generated test user                           | Start-up timeout 120 seconds                              | Job fails with logs attached  |

**Reliability.** Network calls use a timeout of 30 seconds and at most three retries with exponential backoff. The release job fails closed: it never publishes if any verification stage failed. The HACS validation action must pass without ignored checks except those that do not apply (E13).

| ID        | Requirement                                                                                                                                                                                               |
| --------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TR-INT-01 | The repository shall pass `hacs/action` with `category: theme` on every push, pull request and daily schedule (E13)                                                                                       |
| TR-INT-02 | The repository shall satisfy the HACS default-list criteria: public, not archived, description, topics, issues enabled, full release, OSI-approved licence detected by GitHub, images in the README (E12) |
| TR-INT-03 | The README shall document installation by HACS and by manual copy with `!include_dir_merge_named`, and the need to reload themes after changes (E01)                                                      |

### Third-Party Dependencies

| Component                                | Purpose                                      | Licence             | Security assessment                                           | Update policy                            |
| ---------------------------------------- | -------------------------------------------- | ------------------- | ------------------------------------------------------------- | ---------------------------------------- |
| Python packages (Jinja2, PyYAML, pytest) | Generation and unit tests                    | BSD, MIT            | Checked against advisory databases before adoption and weekly | Weekly automated pull requests, reviewed |
| yamllint                                 | Lint (E10)                                   | GPL-3.0             | Development tool only, not redistributed                      | Weekly                                   |
| Playwright and `@axe-core/playwright`    | Rendering and accessibility scans (E15, E16) | Apache-2.0, MPL-2.0 | Browser binaries come from the pinned container image         | Weekly                                   |
| Home Assistant container image           | Test oracle                                  | Apache-2.0          | Official image by version tag                                 | Matrix updated monthly                   |
| `hacs/action`                            | HACS validation (E13)                        | MIT                 | Pinned to a commit SHA; docs suggest pinning and Dependabot   | Dependabot                               |
| `actions/attest`                         | Artefact attestation (E19)                   | MIT                 | Pinned to a commit SHA                                        | Dependabot                               |
| Scorecard action                         | Repository posture (E18)                     | Apache-2.0          | Pinned to a commit SHA                                        | Dependabot                               |

**Supply-chain controls.** Lock files with hashes; GitHub Actions pinned to full commit SHAs, verified to come from the action's own repository (E17); Dependabot for packages and actions; dependency review on pull requests; OpenSSF Scorecard run weekly with results reviewed (E18); a Security Policy file with a reporting channel; release artefacts attested (E19). The theme itself has no runtime dependencies, so a software bill of materials covers only the development toolchain and is generated for the release as an optional attachment.

| ID        | Requirement                                                                                         |
| --------- | --------------------------------------------------------------------------------------------------- |
| TR-DEP-01 | Every dependency shall be pinned by version and hash and justified in the pull request that adds it |
| TR-DEP-02 | No dependency shall be added that performs network access at generation time                        |
| TR-DEP-03 | A new dependency shall have an OSI-approved licence compatible with the project licence             |

> Assumption A09: The project licence will be MIT or Apache-2.0, both OSI-approved as HACS requires (E12). The owner has not yet chosen. (Closed: the project uses the MIT licence.)

## Performance and Scalability Implementation

The targets are a small theme file, no network cost at runtime, short CI time and the ability to add themes and Home Assistant versions without redesign.

### Performance Implementation

A theme is parsed once by Home Assistant and applied as CSS custom properties, so runtime cost is dominated by the number and complexity of values.

| ID        | Target                                                                                                                   | Method                                                                                     |
| --------- | ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------ |
| TR-PRF-01 | The theme file is at most 256 KiB, and each theme definition at most 64 KiB                                              | File size check in the validator                                                           |
| TR-PRF-02 | The theme triggers zero external network requests when applied                                                           | Playwright request log must show no request to a host other than the Home Assistant origin |
| TR-PRF-03 | Switching theme or mode produces no visible layout shift and completes within 1 second on the reference browser in CI    | Playwright timing and screenshot comparison                                                |
| TR-PRF-04 | Heavy effects (large blurs, filters, animated gradients) are not used by default; any use is justified in the token file | Reviewer checklist and validator warning for `filter` and `backdrop-filter` values         |
| TR-PRF-05 | Full CI verification finishes within 20 minutes for a pull request                                                       | CI duration metric                                                                         |

> Assumption A10: The 256 KiB, 1 second and 20 minute figures are project targets chosen to be generous for a pure variable file; they should be revised after the first measurements.

Home Assistant also collapses its animation durations when the user prefers reduced motion (E04); the theme shall not override the animation duration variables in a way that disables this.

### Scalability Implementation

The scaling dimensions are the number of themes and accents, the number of tested Home Assistant versions, and the number of surfaces.

- **Scaling strategy.** The CI matrix runs jobs in parallel per Home Assistant version, mode and viewport; surfaces are split across shards.
- **Load balancing and caching.** Not applicable at runtime. In CI, package caches and container layers are cached by lock-file hash; screenshots baselines are stored per browser, platform and Home Assistant version because rendering differs across environments (E15).
- **Data scaling.** Token files grow linearly with the number of variables; adding an accent means adding a token set, not copying the theme.
- **Growth alignment.** HACS manages one theme file per repository (E10), so additional named themes are added inside the same file until it nears the size limit in TR-PRF-01; beyond that a second repository is created.

| ID        | Requirement                                                                                         |
| --------- | --------------------------------------------------------------------------------------------------- |
| TR-SCL-01 | Adding a new accent or variant shall require changing token files only, not generator code          |
| TR-SCL-02 | The test matrix shall be configured by a single list of Home Assistant versions                     |
| TR-SCL-03 | Screenshot baselines shall be keyed by Home Assistant version, browser, platform, mode and viewport |

## Error Handling and Observability

Failures must stop bad themes before release and give contributors and users clear, safe information.

### Error Handling

**Build time.** The pipeline fails closed. Each stage returns a non-zero exit code and a one-line, actionable message that names the file, key and rule. Errors are never swallowed. Partial output is deleted.

**Run time in Home Assistant.** Home Assistant's own behaviour defines the failure modes. A variable that a theme omits falls back to the default theme value, and many variables inherit from others (E26). A theme file with invalid YAML makes the configuration check fail (E20). If a selected theme no longer exists, the frontend returns to the default theme (E05).

| Situation                         | Behaviour required                                                          |
| --------------------------------- | --------------------------------------------------------------------------- |
| Unknown or removed variable       | Validator warns or fails per TR-VAL-04; theme still loads in Home Assistant |
| Home Assistant renames a variable | Compatibility job opens an issue; theme documents the supported range       |
| Theme file cannot be parsed       | Release is blocked; users never receive the file                            |
| Test instance does not start      | Job fails with container logs attached; no retries beyond one               |
| Flaky screenshot                  | One retry; a second failure is a failure; baseline updates require review   |

**Error messages.** Messages contain file paths relative to the repository, rule identifiers and a fix hint. They never include tokens, environment variables or absolute local paths. User-facing documentation explains how to revert to the default theme with `frontend.set_theme` set to `default` (E02).

| ID        | Requirement                                                                   |
| --------- | ----------------------------------------------------------------------------- |
| TR-ERR-01 | Every validator rule shall have an identifier, a message and a documented fix |
| TR-ERR-02 | CI shall attach failing screenshots, diffs and logs as artefacts              |
| TR-ERR-03 | The README shall describe how to recover from a broken theme                  |

### Logging and Monitoring

There is no server to monitor. Observability covers the pipeline, the release and the project's health.

| Area                 | Requirement                                                                                                                                                                          |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Logging architecture | Structured, line-based logs from every CLI command with level, rule ID and file; summary written to the job summary                                                                  |
| Security events      | Workflow changes, new dependencies, failed attestation verification, failed Scorecard checks and secret-scanning alerts are tracked through GitHub's native alerts and the audit log |
| Metrics              | Pass rate per matrix entry, contrast ratio minimums per mode, theme file size, CI duration, number of open compatibility issues                                                      |
| Alerting             | Failed scheduled jobs (daily HACS validation, weekly Scorecard, monthly compatibility) notify maintainers by GitHub notification or email                                            |
| Log protection       | Logs contain no secrets; GitHub masks registered secrets; retention follows repository settings                                                                                      |
| Browser diagnostics  | Test harness records console errors and failed network requests from the Home Assistant frontend and fails on external requests (TR-PRF-02)                                          |

> Assumption A11: No external SIEM is used because the project holds no sensitive data; GitHub audit and security alerts are the security monitoring channel.

## Testing Strategy

Test levels are unit, integration (Home Assistant instance), end-to-end visual and accessibility, and security checks. The quality gates are lint, validation, contrast, coverage, rendering and supply-chain checks, all required on pull requests.

### Functional Testing

| Level           | Scope                                                                                                                                   | Tools                                  | Target                                                              |
| --------------- | --------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------- | ------------------------------------------------------------------- |
| Unit            | Colour maths, token resolution, YAML emission, value grammar                                                                            | pytest                                 | 90 percent line and branch coverage of generator and validator code |
| Property tests  | Determinism and idempotence (generate twice gives identical bytes)                                                                      | pytest                                 | All generator entry points                                          |
| Integration     | `hass --script check_config` against the generated file; load through `!include_dir_merge_named` (E01, E20)                             | Home Assistant container               | Pass for each matrix version                                        |
| Selection tests | Apply theme with `frontend.set_theme` and `frontend.reload_themes`; verify mode behaviour for light only, dark only and both (E01, E02) | Playwright against the test instance   | Each case passes                                                    |
| End-to-end      | Every surface in the Appendix surface table in light and dark at desktop, tablet and phone viewports                                    | Playwright screenshot assertions (E15) | 100 percent of surfaces covered per TR-COV-01                       |
| Regression      | Existing screenshots compared against baselines with a documented threshold                                                             | `toHaveScreenshot` (E15)               | Differences reviewed before baseline update                         |

| ID        | Requirement                                                                                                       |
| --------- | ----------------------------------------------------------------------------------------------------------------- |
| TR-TST-01 | Each requirement with a TR identifier shall map to at least one automated test or documented manual inspection    |
| TR-TST-02 | Tests shall use only synthetic data from the demo integration (E21)                                               |
| TR-TST-03 | Baselines shall be generated and compared in the same pinned container environment (E15)                          |
| TR-TST-04 | The suite shall include a deliberately broken theme fixture proving that each validator rule fails when it should |

### Security Testing

| Method                          | Scope                                                                                                                                                           | Frequency                                |
| ------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------- |
| Static analysis of workflows    | Workflow permissions, untrusted input in expressions, unpinned actions (E17)                                                                                    | Every pull request                       |
| Dependency and licence scanning | Python and Node lock files, GitHub Actions                                                                                                                      | Every pull request and weekly            |
| Secret scanning                 | Entire repository and history                                                                                                                                   | Continuous                               |
| OpenSSF Scorecard               | Repository posture, including Token-Permissions, Pinned-Dependencies, Dangerous-Workflow, Security-Policy (E18)                                                 | Weekly                                   |
| Dynamic checks                  | Network request log of the rendered Home Assistant with the theme applied must contain no external host                                                         | Every pull request                       |
| Fuzzing                         | Property-based fuzzing of the value grammar and YAML emission with random strings to prove no unsafe value passes the validator                                 | Every pull request, bounded to 2 minutes |
| Penetration testing             | Not applicable to a static artefact; the release path (tag protection, workflow permissions) is reviewed by a second person before the first release and yearly | Yearly                                   |

Vulnerability triage: critical or high findings block release; medium findings are fixed within 30 days; low findings are tracked.

> Assumption A12: The 30-day fix time for medium findings is a proposed service level; the owner has not set one.

### Performance Testing

| Test                     | Method                                                                                                  | Pass criteria                                                                                     |
| ------------------------ | ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- |
| Load of themed interface | Playwright navigation timing on the dashboard, a settings panel and a dialog with and without the theme | No regression greater than 5 percent in load time against the default theme on the same container |
| Theme switch             | Repeated switches between light and dark and between themes, 50 iterations                              | Each switch finishes within 1 second; no console errors                                           |
| Endurance                | Leave the themed interface open for 30 minutes with simulated state changes from the demo integration   | No growth in memory beyond 10 percent and no external requests                                    |
| Size and parse           | Measure file size and `check_config` time                                                               | TR-PRF-01 satisfied                                                                               |
| Bottleneck analysis      | Browser performance traces captured on failure                                                          | Attached to the job                                                                               |

Stress and spike testing of a network service do not apply because the project operates none.

## Compliance Implementation

The applicable obligations are open-source licensing, accessibility (WCAG 2.2 and related European standards), privacy law (GDPR) and the platform's own requirements (HACS and Home Assistant). This section is not legal advice and requires legal review.

### Compliance Controls

| Requirement source                        | Requirement                                                                                                                              | Technical implementation                                                                                    | Evidence                        | Verification       |
| ----------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- | ------------------------------- | ------------------ |
| WCAG 2.2 SC 1.4.3 Contrast (Minimum), AA  | Text at least 4.5:1, large text at least 3:1 (E14)                                                                                       | Contrast checker over all declared text and background pairs in each mode                                   | Ratio table per release         | TR-A11Y-01         |
| WCAG 2.2 SC 1.4.11 Non-text Contrast, AA  | UI components, states and graphical objects at least 3:1 (E14)                                                                           | Checks for borders, focus, toggles, sliders and chart series                                                | Ratio table                     | TR-A11Y-02         |
| WCAG 2.2 SC 1.4.1 Use of Colour, A        | Colour is not the only means of conveying information (E14)                                                                              | State colours documented with icon or text counterparts; rendered review of state surfaces                  | Review checklist                | TR-A11Y-03         |
| WCAG 2.2 SC 2.4.11 Focus Not Obscured, AA | Focused items are not hidden by author-created content (E14)                                                                             | Theme does not add overlays; axe and keyboard walkthrough test                                              | Test report                     | TR-A11Y-04         |
| WCAG 2.2 SC 1.4.6 and 2.4.13, AAA         | Optional high-contrast variant: 7:1 text, 4.5:1 large text, focus indicator at least 2 CSS pixels with 3:1 change of contrast (E14)      | Separate named theme in the same file                                                                       | Ratio table                     | TR-A11Y-05         |
| EN 301 549 and European Accessibility Act | Presumption of conformity currently tied to EN 301 549 V3.2.1 (WCAG 2.1 AA); V4.1.1 aligned to WCAG 2.2 reported published in 2026 (E25) | Meeting WCAG 2.2 AA covers the web-content part; applicability to a free community theme is not established | Statement in README             | Legal review       |
| Licence terms                             | OSI-approved licence detected by GitHub (E12)                                                                                            | Licence file; dependency licence check                                                                      | Licence file, dependency report | TR-DEP-03          |
| HACS rules                                | Default-list criteria (E12) and theme layout (E10)                                                                                       | TR-INT-01 and TR-INT-02                                                                                     | Action result                   | Daily workflow     |
| Home Assistant frontend licence           | Apache-2.0 (E24); no use of Home Assistant logos                                                                                         | Notice in README; descriptive use of the name only                                                          | Review                          | Release checklist  |
| GDPR                                      | No personal data processed, no third-party requests                                                                                      | TR-VAL-02, TR-PRF-02                                                                                        | Network log                     | Every pull request |

| ID         | Requirement                                                                                                                                                                                                                   |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TR-A11Y-01 | Every text and background pair that the theme declares shall reach 4.5:1 (3:1 for large text) in each mode, and the checker shall list the pairs                                                                              |
| TR-A11Y-02 | Borders, focus indicators, toggles, slider tracks and chart series shall reach 3:1 against adjacent colours                                                                                                                   |
| TR-A11Y-03 | Active, inactive, unavailable, warning and error state colours shall be distinguishable by more than hue and shall be reviewed in the rendered history and dashboard views                                                    |
| TR-A11Y-04 | Automated axe scans with `wcag2a` and `wcag2aa` tags shall pass on the surfaces in the coverage manifest; automated scans do not prove full conformance, so a keyboard and zoom review is part of the release checklist (E16) |
| TR-A11Y-05 | A high-contrast theme variant shall be provided in the same file, targeting the AAA values above                                                                                                                              |
| TR-CMP-04  | Audit evidence (ratio tables, network logs, test reports, licence report) shall be attached to each release                                                                                                                   |

### Privacy Implementation

- **Data minimisation.** The theme and tooling process no personal data. The project does not collect analytics, telemetry or usage data.
- **Purpose limitation.** Test data is synthetic and used only for rendering tests (E21).
- **Consent management.** Not needed because no data is collected. If documentation pages or issue forms ever add analytics, consent shall be obtained before collection.
- **Data subject requests and erasure.** Contributor names and e-mail addresses appear in Git history under GitHub's terms; the project publishes a contact route and removes personal data from issues on request where Git history permits.
- **Third-party requests.** Remote fonts, images and scripts are prohibited in the theme (TR-VAL-02), which keeps users' network details private. Larger community themes offer locally hosted background variants for the same reason (E27).
- **Retention.** CI artefacts follow the retention in the Database Design section.

| ID        | Requirement                                                                                 |
| --------- | ------------------------------------------------------------------------------------------- |
| TR-PRV-01 | The project shall not add telemetry to the theme, the tooling or the documentation          |
| TR-PRV-02 | The README shall state that the theme makes no network requests and processes no data       |
| TR-PRV-03 | Issue templates shall instruct reporters not to attach screenshots containing personal data |

## Deployment and Operations

Releases are produced by a pipeline that verifies, packages and attests the theme. Operations consist of tracking Home Assistant's monthly releases, maintaining the project and responding to issues.

### Deployment Strategy

```mermaid
flowchart LR
    subgraph PRC["Pull request pipeline"]
        L["Lint and validate"]
        U["Unit tests"]
        C["Contrast gate"]
        R["Render and axe gate"]
    end
    subgraph MAIN["Main branch"]
        M["Merge after review"]
        D["Daily HACS validation"]
    end
    subgraph RELP["Release pipeline - protected tag"]
        T["Tag vX.Y.Z"]
        B["Build and re-verify"]
        A["Attest artefact"]
        P["Publish GitHub release"]
    end
    subgraph USR["Users"]
        H["HACS update"]
        RB["Rollback to previous release"]
    end
    L --> U --> C --> R --> M
    M --> D
    M --> T --> B --> A --> P --> H
    H -.->|"fault found"| RB
```

The diagram shows the pull request gates, merge, daily validation, the release pipeline from protected tag to attested publication, and the rollback path chosen by users.

**Pipeline stages and gates.** Lint and validate, unit tests, contrast gate, render and accessibility gate, HACS action, then merge. The release pipeline re-runs all gates on the tag, builds the file, creates the attestation, writes the checksum and changelog, and publishes a full GitHub release so that HACS reads the release version (E10, E11).

**Environment management.** Local, pull-request CI, scheduled compatibility CI and release. Configuration lives in the repository; there are no per-environment secrets.

**Release patterns.** Semantic versioning. Pre-releases are published for testing against Home Assistant betas and are marked as pre-release. A theme release has no server-side rollout, so canary and blue-green patterns do not apply. Controlled rollout uses pre-releases and the HACS option to install a specific version (E10).

**Feature flags.** Optional features (high-contrast variant, extra accents, optional inline background images) are separate named themes or token sets, so users opt in by selecting them. No runtime flags exist.

**Rollback.** Users can select one of the last five releases in HACS (E10) or copy the previous file. Maintainers withdraw a faulty release by marking it as pre-release or deleting it, publishing a fixed patch and recording the fault in the changelog.

| ID        | Requirement                                                                                                                                                  |
| --------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| TR-REL-01 | Releases shall be produced only from a protected tag by the release workflow                                                                                 |
| TR-REL-02 | Each release shall list the Home Assistant versions tested, the checksum of the theme file and the attestation reference                                     |
| TR-REL-03 | The changelog shall follow Keep a Changelog and Semantic Versioning                                                                                          |
| TR-REL-04 | A faulty release shall be superseded by a patch release within 7 days of confirmation of a high-impact fault, or withdrawn if no fix is available            |
| TR-DOC-01 | The README shall include install steps (E01, E10), screenshots of all surfaces, the tested version table, the coverage table and the accessibility statement |

> Assumption A13: The 7 day patch objective is a proposed service level for a volunteer project and needs the owner's confirmation.

### Operational Considerations

| Area                | Requirement                                                                                                                                                                                                                                                      |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Release tracking    | Home Assistant releases monthly, on the first Wednesday, with a beta in the preceding week (E22). The monthly compatibility job runs on the beta and the project publishes a compatible release or a documented known issue within 14 days of the stable release |
| Supported versions  | Latest stable and two preceding releases are tested. Security reports for Home Assistant itself are accepted only for the latest stable and development versions (E23), so older versions are best effort                                                        |
| Backup and recovery | Git is the source of truth; a mirror to a second Git host is updated daily. Recovery time objective is 24 hours to resume releases from the mirror; recovery point objective is the last push                                                                    |
| Monitoring          | Scheduled workflows (HACS validation, Scorecard, compatibility, dependency updates) and GitHub alerts                                                                                                                                                            |
| Incident response   | Security Policy file with reporting route. A suspected release compromise is handled by withdrawing the release, revoking and rotating credentials, publishing an advisory, verifying attestations of earlier releases and releasing a clean version             |
| Maintenance         | Quarterly review of the variable catalogue, the list of ineffective variables, dependencies and accessibility results                                                                                                                                            |
| Capacity            | CI minutes and artefact storage are checked quarterly against GitHub limits                                                                                                                                                                                      |
| Support             | Issue templates request Home Assistant version, browser, mode and screenshot of the affected surface; triage within 7 days                                                                                                                                       |

> Assumption A14: The 14 day compatibility target, the 24 hour recovery objective and the 7 day triage target are proposed service levels for a small open-source project.

## References

Access date for all online sources: 2026-12-08. Tier is the credibility tier from the research method (Tier 1 official specification or standards body, Tier 2 vendor or platform documentation, Tier 3 practitioner or community source).

| ID  | Title                                                                                            | Publisher                                   | Year | URL                                                                                                                                                       | Tier |
| --- | ------------------------------------------------------------------------------------------------ | ------------------------------------------- | ---- | --------------------------------------------------------------------------------------------------------------------------------------------------------- | ---- |
| E01 | Frontend integration, Defining themes                                                            | Home Assistant (Open Home Foundation)       | 2026 | https://www.home-assistant.io/integrations/frontend/                                                                                                      | 1    |
| E02 | frontend.set_theme action                                                                        | Home Assistant                              | 2026 | https://www.home-assistant.io/actions/frontend.set_theme/                                                                                                 | 1    |
| E03 | frontend.reload_themes action                                                                    | Home Assistant                              | 2026 | https://github.com/home-assistant/home-assistant.io/blob/current/source/_actions/frontend.reload_themes.markdown                                          | 1    |
| E04 | Frontend repository, src/resources/theme                                                         | Home Assistant                              | 2026 | https://github.com/home-assistant/frontend/tree/dev/src/resources/theme                                                                                   | 1    |
| E05 | apply_themes_on_element.ts, palette.ts, ws-themes.ts, themes-mixin.ts (theme application source) | Home Assistant                              | 2026 | https://raw.githubusercontent.com/home-assistant/frontend/dev/src/common/dom/apply_themes_on_element.ts                                                   | 1    |
| E06 | Contributors guide, Frontend development                                                         | Home Assistant                              | 2026 | https://contributors.home-assistant.io/frontend/development/                                                                                              | 1    |
| E07 | Release 2026.12 blog post                                                                        | Home Assistant                              | 2026 | https://www.home-assistant.io/blog/2026/12/02/release-202612/                                                                                             | 1    |
| E08 | Frontend component updates 2026.4 to 2026.12 (developer blog)                                    | Home Assistant                              | 2026 | https://contributors.home-assistant.io/blog/2026/10/28/frontend-component-updates-2026.11/                                                                | 1    |
| E09 | Supported Theming Variables (wiki, work in progress)                                             | Home Assistant                              | 2026 | https://github.com/home-assistant/frontend/wiki/[WIP]-Supported-Theming-Variables                                                                         | 2    |
| E10 | HACS Theme publishing                                                                            | HACS                                        | 2026 | https://www.hacs.xyz/docs/publish/theme/                                                                                                                  | 2    |
| E11 | HACS publish start (hacs.json)                                                                   | HACS                                        | 2026 | https://www.hacs.xyz/docs/publish/start/                                                                                                                  | 2    |
| E12 | HACS default repository inclusion                                                                | HACS                                        | 2026 | https://www.hacs.xyz/docs/publish/include/                                                                                                                | 2    |
| E13 | HACS Action                                                                                      | HACS                                        | 2026 | https://www.hacs.xyz/docs/publish/action/                                                                                                                 | 2    |
| E14 | Web Content Accessibility Guidelines 2.2                                                         | W3C                                         | 2024 | https://www.w3.org/TR/WCAG22/                                                                                                                             | 1    |
| E15 | Playwright visual comparisons                                                                    | Microsoft                                   | 2026 | https://playwright.dev/docs/test-snapshots                                                                                                                | 2    |
| E16 | Playwright accessibility testing                                                                 | Microsoft                                   | 2026 | https://playwright.dev/docs/accessibility-testing                                                                                                         | 2    |
| E17 | Security hardening for GitHub Actions                                                            | GitHub                                      | 2026 | https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions                                      | 2    |
| E18 | OpenSSF Scorecard                                                                                | OpenSSF                                     | 2026 | https://github.com/ossf/scorecard                                                                                                                         | 2    |
| E19 | Using artifact attestations to establish provenance                                              | GitHub                                      | 2026 | https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-to-establish-provenance-for-builds | 2    |
| E20 | check_config tool                                                                                | Home Assistant                              | 2026 | https://www.home-assistant.io/docs/tools/check_config/                                                                                                    | 1    |
| E21 | Demo integration                                                                                 | Home Assistant                              | 2026 | https://www.home-assistant.io/integrations/demo/                                                                                                          | 1    |
| E22 | Home Assistant release FAQ                                                                       | Home Assistant                              | 2026 | https://www.home-assistant.io/faq/release/                                                                                                                | 1    |
| E23 | Home Assistant security policy                                                                   | Home Assistant                              | 2026 | https://www.home-assistant.io/security/                                                                                                                   | 1    |
| E24 | Home Assistant frontend licence (Apache-2.0)                                                     | Home Assistant                              | 2026 | https://github.com/home-assistant/frontend/blob/dev/LICENSE.md                                                                                            | 1    |
| E25 | EN 301 549 v4.1.1 is final (secondary source, unverified against ETSI text)                      | Deque Systems                               | 2026 | https://www.deque.com/blog/en-301-549-v4-1-1-is-final-what-changed-what-it-means-and-what-you-should-do/                                                  | 3    |
| E26 | Community themes template and Catppuccin theme repository                                        | Home Assistant Community Themes; Catppuccin | 2026 | https://github.com/home-assistant-community-themes/template                                                                                               | 3    |
| E27 | iOS Themes and Graphite theme repositories                                                       | Community maintainers                       | 2026 | https://github.com/basnijholt/lovelace-ios-themes                                                                                                         | 3    |

Standards named in the text and confirmed online: WCAG 2.2 (E14), HACS publishing rules (E10 to E13), GitHub Actions hardening (E17), OpenSSF Scorecard (E18) and artifact attestations (E19). Standards referenced by name without a licensed copy being read: EN 301 549, the European Accessibility Act and GDPR; their normative text needs a legal review.

## Conclusion

The design turns theming of the whole Home Assistant interface into a repeatable engineering task: tokens define intent, a deterministic generator emits one HACS-ready YAML file, and automated gates prove variable coverage, contrast, privacy and rendering on a real Home Assistant instance. Because the deliverable is static YAML with no runtime code and no data collection, users gain a complete, accessible and private theme, and maintainers can follow Home Assistant's monthly frontend changes with a compatibility job rather than manual rework.

## Appendices

**Surface coverage table.** Each surface needs a manifest entry (TR-COV-01). Mappings are derived from variable names and release notes and are confirmed by TR-COV-02 (assumption A02).

| ID  | Surface                                                                         | Main variables                                                                                                                                                                                                                     | Evidence       |
| --- | ------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------- |
| S01 | Dashboards, cards, tiles, badges, gauges                                        | `ha-panel-background`, `card-background-color`, `ha-card-background`, `primary-text-color`, `secondary-text-color`, `state-*-color`, `success-color`, `warning-color`, `error-color`, `ha-border-radius-*`, `ha-box-shadow-*`      | E01, E08       |
| S02 | Sidebar                                                                         | `sidebar-background-color`, `sidebar-text-color`, `sidebar-icon-color`, `sidebar-selected-text-color`, `sidebar-selected-icon-color`, `ha-sidebar-width`                                                                           | E05, E08       |
| S03 | App header and toolbars                                                         | `app-header-background-color`, `app-header-text-color`, `app-header-border-bottom`, `ha-panel-toolbar-background`                                                                                                                  | E01, E05       |
| S04 | Settings, configuration panels and data tables                                  | `ha-panel-background`, `ha-data-table-background`, `data-table-background-color`, `table-header-background-color`, `table-row-background-color`, `table-row-alternative-background-color`                                          | E01, E08       |
| S05 | Dialogs and more-info, including the cover dialog and camera player             | `ha-color-surface-*`, `card-background-color`, `ha-dialog-surface-background`, `ha-dialog-scrim-backdrop-filter`, `mdc-dialog-*` (legacy)                                                                                          | E07, E08       |
| S06 | Forms, inputs, selectors, switches, checkboxes, radios, sliders, buttons, chips | `input-*`, `ha-color-form-background*`, `ha-switch-*`, `ha-checkbox-*`, `ha-radio-*`, `slider-*`, `ha-color-fill-*`, `ha-color-on-*`, `ha-button-*`, `ha-assist-chip-*`, `ha-input-chip-*`, `ha-filter-chip-*`                     | E08            |
| S07 | Energy                                                                          | `energy-grid-consumption-color`, `energy-grid-return-color`, `energy-solar-color`, `energy-non-fossil-color`, `energy-battery-in-color`, `energy-battery-out-color`, `energy-gas-color`, `energy-heat-color`, `energy-water-color` | E04            |
| S08 | History and logbook                                                             | `history-unavailable-color`, `history-unknown-color`, `state-*` pinning for timeline colours                                                                                                                                       | E04, E07       |
| S09 | Map (the neon map style uses a fixed palette and cannot be themed)              | `map-filter`                                                                                                                                                                                                                       | E04, E07       |
| S10 | Code editors                                                                    | `codemirror-*`                                                                                                                                                                                                                     | E04            |
| S11 | Charts                                                                          | `color-1` to `color-54`                                                                                                                                                                                                            | E04            |
| S12 | Typography, radius, spacing, shadow, animation                                  | `ha-font-*`, `ha-border-radius-*`, `ha-space-*`, `ha-box-shadow-*`, `ha-animation-duration-*`                                                                                                                                      | E08            |
| S13 | Login, onboarding and authorisation pages                                       | None: user themes load only after login, so these pages cannot be themed                                                                                                                                                           | Assumption A03 |
| S14 | Browser chrome                                                                  | `app-theme-color` (meta theme-color is read from this property); colour scheme meta is set from the mode logic                                                                                                                     | E05            |
| S15 | Companion apps                                                                  | Variables read by the apps not confirmed; to be tested                                                                                                                                                                             | Assumption A03 |

**Variable catalogue by group.** Only `primary-color`, `accent-color`, the `state-*` patterns and `ha-panel-background`, `ha-panel-toolbar-background`, `ha-data-table-background` and `ha-card-background` are documented officially. All others are read from source and may change (E01, E04).

| Group                            | Variables (source level)                                                                                                                                                                                                             |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Primary and accent               | `primary-color`, `dark-primary-color`, `darker-primary-color`, `light-primary-color`, `accent-color`, `text-primary-color`, `text-light-primary-color`                                                                               |
| Text                             | `primary-text-color`, `secondary-text-color`, `disabled-text-color`                                                                                                                                                                  |
| Background and card              | `primary-background-color`, `secondary-background-color`, `card-background-color`, `clear-background-color`, `divider-color`, `outline-color`, `outline-hover-color`, `shadow-color`                                                 |
| Status                           | `error-color`, `warning-color`, `success-color`, `info-color`                                                                                                                                                                        |
| Colour triplets                  | `rgb-primary-color`, `rgb-accent-color`, `rgb-primary-text-color`, `rgb-card-background-color`, `rgb-error-color`, `rgb-success-color`; Home Assistant adds `rgb-<name>` automatically for hex values unless the theme sets it (E05) |
| Semantic tokens                  | `ha-color-text-*`, `ha-color-focus`, `ha-color-border-{primary,neutral,danger,warning,success}-{quiet,normal,loud}`, `ha-color-fill-*`, `ha-color-on-*`, `ha-color-surface-*`, `ha-color-form-background*`                           |
| Palette                          | `ha-color-{primary,neutral,orange,red,green}-{05,10,20,30,40,50,60,70,80,90,95}`, `ha-color-black`, `ha-color-white` (components should not use these directly, per the source comment)                                              |
| Layout and type                  | `ha-border-width-*`, `ha-border-radius-*`, `ha-space-*`, `ha-content-width-*`, `ha-animation-duration-*`, `ha-box-shadow-{s,m,l}`, `ha-font-family-*`, `ha-font-size-*`, `ha-font-weight-*`, `ha-line-height-*`, `header-height`     |
| Web Awesome bridge               | `wa-color-*`, `wa-form-control-*`, `wa-focus-ring-*`, `wa-panel-border-radius`                                                                                                                                                       |
| Component tokens                 | `ha-switch-*`, `ha-checkbox-*`, `ha-progress-bar-*`, `ha-radio-*`, `ha-split-panel-*`, `ha-tile-info-*`, `ha-list-*`, `ha-row-item-*`, `ha-icon-button-size`                                                                         |
| Material mappings kept in source | `mdc-theme-primary`, `mdc-theme-secondary`, `mdc-theme-error`, `mdc-dialog-*`                                                                                                                                                        |

**Primary-colour behaviour.** When a theme sets `primary-color` and defines no `ha-color-primary-*` key, Home Assistant normalises its luminance, generates `light-primary-color`, `dark-primary-color`, `darker-primary-color` and the `ha-color-primary-05` to `ha-color-primary-95` scale with step 50 equal to the base colour; defining any `ha-color-primary-*` key disables this generation (E05). The 2026.12 release states that controls follow a custom theme's primary colour (E07); the mechanism is not confirmed (assumption A15).

**Variables reported as having no effect or removed (E08).** `--switch-checked-*` and `--switch-unchecked-*` (2026.5); `--ha-color-shadow-light`, `--ha-color-shadow-dark` and the `--ha-shadow-*` offset, blur and spread tokens (2026.5); `--mdc-drawer-width` (renamed `--ha-sidebar-width`) and `--mdc-top-app-bar-width` (renamed `--ha-top-app-bar-width`) (2026.6); `--mdc-typography-*`, `--md-list-item-*`, `--md-outlined-icon-button-*`, `--md-sys-color-outline`, and the `--md-assist-chip-*`, `--md-input-chip-*` and `--md-filter-chip-*` families (renamed `--ha-*-chip-*`) (2026.11); `--mdc-list-*` (use `--ha-list-*` and `--ha-row-item-*`) (2026.12). The `--paper-*` family has no definitions in the theme folder and is treated as obsolete (inference).

**Recent changes relevant to themes (E07, E08).** 2026.4 added `--ha-color-form-background*` and `ha-input` in place of `ha-textfield`. 2026.5 added `--ha-box-shadow-*` and the `ha-color-surface-*` tokens. 2026.6 added radio tokens and `--ha-sidebar-width`. 2026.8 added split panel and tile info tokens. 2026.11 added `--ha-panel-background`, `--ha-panel-toolbar-background` and `--ha-data-table-background` and replaced `--mdc-typography-*` with `--ha-font-*`. 2026.12 let controls follow the theme primary colour, let themes pin history timeline colours and added a neon map theme.

**Experimental components.** The frontend repository contains an experimental components package whose `hac-*` components read the existing component variables first and the semantic tokens last, and its README states that the legacy variables are a temporary bridge to be removed once themes move to semantic tokens (E09 and the package README at https://github.com/home-assistant/frontend/blob/dev/packages/components/README.md). The theme therefore sets both the semantic tokens and the legacy variables, and the compatibility job tracks the removal.

**Assumption register.**

> Assumption A01: Working name and single theme family. Closed by D9.

> Assumption A02: Surface-to-variable mappings are inferred and must be confirmed.

> Assumption A03: Profile "Auto" choice and companion app variables are unconfirmed; login and onboarding pages were confirmed as not themeable and the neon map as fixed-palette.

> Assumption A04: Python and Node.js toolchain. Closed: only Python is used.

> Assumption A05: 90 day retention of CI artefacts.

> Assumption A06: Risk ratings are estimates.

> Assumption A07: No SLSA level is claimed.

> Assumption A08: Inline images only, 16 KiB limit.

> Assumption A09: MIT or Apache-2.0 licence. Closed: MIT.

> Assumption A10: Performance targets of 256 KiB, 1 second, 20 minutes.

> Assumption A11: GitHub native alerts replace an external SIEM.

> Assumption A12: 30 day fix time for medium findings.

> Assumption A13: 7 day patch objective.

> Assumption A14: 14 day compatibility, 24 hour recovery and 7 day triage targets.

> Assumption A15: The mechanism by which 2026.12 controls follow the primary colour is not confirmed.

**Glossary.** HACS: Home Assistant Community Store. WCAG: Web Content Accessibility Guidelines. STRIDE: spoofing, tampering, repudiation, information disclosure, denial of service, elevation of privilege. SC: success criterion. CSP: Content Security Policy. SIEM: security information and event management. SLSA: Supply-chain Levels for Software Artifacts. OIDC: OpenID Connect. EAA: European Accessibility Act.

**Decision records.** D1 Pure YAML, no JavaScript (TR-ARC-01). D2 Generated and committed theme file (TR-ARC-02). D3 One file per repository (TR-ARC-04). D4 Both modes in each theme (TR-GEN-03). D5 Remote resources forbidden (TR-VAL-02). D6 Real Home Assistant instance as test oracle (TR-COV-01, TR-TST-01).

**Decision records, integration delivery (2026-12-15).**

- **D7 Delivery as a custom integration.** The owner asked for a Home Assistant custom integration that offers pre-defined themes and lets the user pick one, so themes are also delivered by `custom_components/home_assistant_themes/`. This deviates from TR-ARC-01 ("no runtime component"), TR-ARC-04 and D3 (one file under `themes/` at the repository root) and from the HACS category `theme` in TR-INT-01. The integration contained no frontend code at that time (D13, D17 and D19 added three scripts later): it validates the packaged theme files, copies them to `<config>/themes/home_assistant_themes/`, calls `frontend.reload_themes` and `frontend.set_theme`, and never edits `configuration.yaml`. Home Assistant has no public API to register themes, so the user's `frontend: themes: !include_dir_merge_named themes` include (the Home Assistant default) is required; a Repairs issue tells the user when it is missing. Each pack is one file in `custom_components/home_assistant_themes/themes/` and a new theme is added by adding a file there; the rules of `docs/instructions/theme.coding.instructions.md` that D11 lists as enforced are checked at runtime by `domain/validation.py` and the catalog, and the others are covered by the tests or remain open as D11 states.
- **D8 Manifest and security scope.** The manifest uses `integration_type: service`, `iot_class: calculated`, `single_config_entry: true` and `dependencies: ["frontend"]` (since D13 also `http`, which serves the scripts), because no manifest value for theme packs is documented. SR-001 to SR-006, SR-009, SR-020 and SR-021 are not applicable (no credentials, keys or network); the exceptions are listed in `SECURITY.md`. Device-specific units IU-02 to IU-08 and IU-11 (cipher, adapter, coordinator, TLS pinning) were not built.
- **D9 Theme names.** The theme names of `docs/samples/theme.yaml` contain a trademark that AD-004 forbids, so the packaged themes are named "NTHome Liquid Glass" and "NTHome Liquid Glass Contrast" and the pack file is `liquid_glass.yaml`. Descriptive references to Apple guidelines remain only in comments and documentation.
- **D10 Packaged sample.** At version 0.1.0 `themes/liquid_glass.yaml` was `docs/samples/theme.yaml` plus `app-theme-color` per mode (TH-012) and dark values for five keys that only light mode defined (TH-006). The generator, contrast report, coverage manifest, Playwright and axe harness (M2 to M7) are not built; the Python tests check the YAML rules, the Home Assistant theme schema and the contrast of the main text and state pairs, and the visual suite (TR-COV-01, TR-A11Y-04) remains unchecked. The packaged file has since moved on to theme v5.12 with more variables and other values, so the sample is a historical starting point and the packaged file is the reference.
- **D11 Validation scope and hardening (2026-12-15).** `domain/validation.py` and the catalog enforce TH-001 to TH-004, TH-006, TH-007, TH-010, TH-011, TH-012, TH-019, SEC-009, PF-001, PF-009 and TR-VAL-03 at runtime. TH-005, TH-008, TH-009, TH-013 to TH-018, TH-020, the value grammar of TR-VAL-01 and the name warnings of TR-VAL-04 are not enforced at runtime; the Python tests check the packaged pack instead and the coverage manifest (M4) remains unbuilt. Deviations from the documents: (a) `url()` accepts only percent-encoded `data:image/svg+xml`, which is stricter than TR-VAL-02 (`data:image/png` is rejected); (b) values are rejected when they contain a backslash, a form feed, `<`, `>`, `//` outside an accepted `url()`, or one of the functions `image-set()`, `image()`, `src()`, `cross-fade()`, `element()` and `paint()`, because CSS escapes and string-form image functions fetch remote files without the text `url(`; (c) YAML anchors, aliases and duplicate mapping keys are rejected before any value is built (TR-VAL-03) so that an alias bomb is never expanded; (d) the theme names `default` and `none`, padded names, and names repeated across packs are rejected because `frontend.set_theme` maps the first two to the standard theme; (e) `modes` may hold only `light` and `dark`; (f) the adapter timeout is 10 seconds, as `async-and-event-loop.md` requires; (g) the integration owns `<config>/themes/home_assistant_themes/` completely, so any `*.yaml` file placed there is deleted on install and removal, a symbolic link as that folder is refused, and a link in a parent folder is followed; (h) each selection sets the server default theme and clears the default dark theme (`name_dark: none`) so that the chosen theme applies in both modes; (i) values that contain a CSS comment (`/*`), `http:` or `https:` outside an accepted `url()`, or text that is not valid Unicode are rejected, because a comment can hide a remote image function from the check (2026-12-23).
- **D12 Profile themes outrank the server default (2026-12-15).** The frontend resolves the theme as `selectedTheme.theme || default_theme` (`src/state/themes-mixin.ts`), and since frontend PR 28965 it keeps `selectedTheme` per user in the frontend user store (key `theme` of `frontend.user_data_<user id>`, mirrored to browser `localStorage`). `frontend.set_theme` changes only the server default, so a user who ever chose a theme in the profile saw no change. Deviation from D7 and E02: before `frontend.set_theme`, `FrontendAdapter.async_sync_user_themes` writes the selected theme name as `theme` in the saved settings of every active, non-system user, as the profile picker does, dropping `primaryColor` and `accentColor` and keeping `dark`; subscribed browsers update live. The name is written instead of `""` ("use default theme") so that the profile page shows the selected theme and a valid theme mode (v0.2.2 wrote `""`, and the profile then showed "Use default theme"). It uses `homeassistant.components.frontend.storage.async_user_store`, which is not a documented API, so the adapter confines the dependency and the real-store tests guard it. The reset runs on a select-entity change and on an options or reconfigure change, not on a Home Assistant start and not on a reload that re-applies an unchanged server theme, so a profile choice made afterwards survives restarts, also when another action changed the server theme in between. The profiles are written first, so a failed write leaves the server theme unchanged and the setup retry repeats it (2026-12-23). Users can pick another theme in the profile again at any time.
- **D13 Iframe theme bridge (2026-12-15).** CSS variables stop at an iframe border, so add-on panels (`ha-panel-app`, ingress) and `panel_iframe` pages ignore the theme. The frontend gives them no theme data: `ha-panel-app` posts only `narrow`, `route` and safe-area insets, and `src/util/iframe.ts` sandboxes frames with `allow-same-origin allow-scripts`. The owner chose to deviate from the pure-YAML rule for the integration only. `frontend/iframe-theme.js` is served from the integration's own static path and loaded through `add_extra_js_url` (removed on unload). It copies only the active theme colour variables into each same-origin iframe (spacing, size, radius and typography variables are layout inputs of the framed page and broke the layout of an add-on when copied), maps them onto Material, Bootstrap 5 and daisyUI names, and re-applies them when the theme or mode changes. It makes no network request, evaluates no dynamic code and skips cross-origin or sandboxed frames; `tests/test_security.py` enforces this. Add-ons that style themselves without these variables, and cross-origin pages, are not themed. The theme YAML stays pure (TR-ARC-01). Alternatives rejected: card-mod or UI eXtension (third-party dependency), per-add-on CSS patches (unmaintainable).
- **D14 Tested and minimum Home Assistant version (2026-12-23).** The tests use the official `pytest-homeassistant`, which is released per Home Assistant version, because `pytest-homeassistant-custom-component` ended at Home Assistant 2026.10.4. The adapter imports the theme constants from `homeassistant.components.frontend.helpers`, which exists since 2026.11.0, so the minimum version in `hacs.json` is 2026.11.0. Deviation from the target platform row of the stack table: CI tests the pinned stable release and, without blocking, the beta, but not the two preceding monthly releases. The full suite passed once on 2026.11.0 on 2026-12-23, and 2026.10 is no longer supported.
- **D15 Support period (2026-12-23).** The documents require a support period in the release notes but defined none. The owner decided that only the latest version is supported, including security fixes, and that support for a version ends when the next version is published. `release.yml` adds this statement, the minimum Home Assistant version and the deletion behaviour to the notes of every release.
- **D16 Coverage of cards and pages outside the core frontend (2026-12-23).** The theme covers custom cards and integration pages only through variables, because TR-ARC-01 forbids card-mod and other custom frontend code. Bubble Card, button-card and mini-graph-card read the standard variables and need no extra keys. Mushroom reads its own colour set, so the theme sets `mush-rgb-*` to the `rgb-nth-*` triplets that Home Assistant derives from the hex palette; the `nth-*` colours that they use must therefore stay hex values. On 2026-12-28 the published main files of 18 popular cards were searched for variables that neither the theme nor Home Assistant defines; the one that led to a fixed colour, `paper-item-icon-color` (mini-media-player), is now set. Four surfaces cannot be themed: the login and onboarding pages, which load before a user theme; cross-origin iframes (D13); cards and add-ons with fixed colours; and the neon map. The surfaces were checked on 2026-12-23 in headless Chrome on Home Assistant 2026.12.2 with frontend 20260930.5, and the variable names against the source of frontend 20261125.7. This was a manual check, so the visual suite (TR-COV-01) remains unbuilt.
- **D17 Theme font bridge (2026-12-24).** Home Assistant names Roboto directly in two places that no variable reaches: the `body` rule of `index.html`, which dialog titles, large values, headings and the sidebar inherit, and the canvas text and tooltips of its charts (`_createTheme` in `ha-chart-base.ts`, `measureTextWidth` in `util/text.ts`). Under every theme these texts ignored `ha-font-family-body`. The owner asked for charts, buttons and gauges to take their style from the active theme, so the integration serves a second script, `frontend/theme-fonts.js`, from the same static path and through the same `add_extra_js_url` call as D13. It adds one `body` rule that reads the variable, replaces exactly the two stock canvas fonts (`Roboto, Noto, sans-serif` and the `12px sans-serif` default of the chart library) and sets the font of the chart theme. The measured and the drawn font change together, because the charts reserve label space by measuring. A theme without the variable keeps the stock font. `_createTheme` is private to Home Assistant: if a release renames it, chart tooltips return to Roboto and nothing else changes. The script makes no network request and evaluates no dynamic code (`tests/test_security.py`). Since theme v5.4 the script also adds one style sheet to the settings table (`ha-data-table.ts`), which fixes the size of its row text at `0.875rem` and widens its letters for Roboto. A theme sets both through `themes-table-font-size` and `themes-table-letter-spacing`, and without them the stock values apply. Since version 1.4.3 a theme without `themes-table-font-size` gets rows at 0.875 of its own `ha-font-size-m`, which equals the stock size under the standard theme, and the `body` rule also sets the text size to `ha-font-size-m`, because text without a size of its own inherited a fixed 14 px. The packaged themes set table rows to `ha-font-size-m` (D-D09). Since version 1.4.4 a theme also sets the least height of table rows and group headers through `themes-table-row-height` (D-D10); the larger of this value and the height of the page applies, and without the token the height of the page applies. All design values are declared in the theme file. The script holds only the stock values of Home Assistant, as the fallback for themes without the tokens. The sheet is added to the `elementStyles` list of the element class; if a release changes that list, the tables return to the stock text and nothing else changes. It is a separate file so that the iframe bridge can keep its rule of copying colours only. Alternatives rejected: card-mod (third-party dependency) and switching the theme to Roboto (drops the system font of AD-019). Checked on 2026-12-24 in headless Chrome on Home Assistant 2026.12.2 with frontend 20261125.6; this was a manual check.
- **D18 Component shape and custom panels (2026-12-28).** Home Assistant fixes the shape of its fields (`ha-input`, `ha-textarea`, `ha-picker-field`, `ha-base-time-input`), the background of the notification drawer, the corners of toasts and the look of the calendar page, and its documentation lists no variable for them. The owner asked for these parts, and for the panels of integrations from the Marketplace, to follow the theme. `frontend/theme-fonts.js` (D17) therefore adds rules to these components that read `--themes-field-*`, `--themes-notifications-*`, `--themes-toast-*` and `--themes-calendar-*` tokens. Every rule falls back to the stock value, and the outline of a field is an inset shadow, so no field changes its size. The rules join the last style sheet in `elementStyles`, which all instances share, so fields drawn before the script loaded change too; a component that stores its styles differently stays stock. In `ha-panel-custom` the script makes the panel transparent only when it paints the flat page colour, so that the wallpaper shows as on every other page, and adds one style sheet to the shadow root of the panel that sets the corner radius of plain fields and buttons and the accent colour of check boxes. That sheet is switched off while the active theme has no field tokens. It changes no size, spacing, text or behaviour, reads no panel data and does not reach components nested inside a panel. Alternative rejected: rules per integration (unmaintainable, as in D13). Checked on 2026-12-28 in the in-app browser on Home Assistant 2026.12.3 with frontend 20261125.7, in light, dark and Contrast and at phone width; the panels of BTR TTLock and WebAuthn MFA ran with made-up data. With the standard theme the computed styles with and without the script differed only in fully transparent values. This was a manual check. Since version 1.5.1 the same rules cover the components that draw a field box of their own: `ha-labels-picker`, `ha-entity-type-picker`, `ha-selector-select`, `ha-entity-name-picker`, `ha-entity-id-format-editor`, `ha-entity-state-content-picker`, `ha-clock-date-format-picker` and `ha-file-upload`. They were found by searching all style sheets of frontend 20261125.7 for the older field colours and for square lower corners. `ha-entity-type-picker` and `ha-entity-id-format-editor` were checked in source and unit tests only. Since version 1.6.0 the script also adds the padding of clickable rows (`ha-list-item-base`, `themes-row-padding-inline`) and the colours and text sizes of calendar events (`ha-full-calendar`, `themes-calendar-event-*` and related tokens). These rules sit in a CSS style query (`@container style(--token)`), so they apply only while the active theme declares the token; a fallback value could not serve here, because the calendar library uses different stock sizes on narrow screens. A browser without style queries shows the stock look. Rows that fill the `content` slot, as in the pickers, bring their own padding and are left out. Checked on 2026-12-28 in Chromium and WebKit on Home Assistant 2026.12.3 with frontend 20261125.7: with the standard theme the calendar views had identical computed styles and pixels with the scripts of 1.5.1 and 1.6.0, at 390 and 1100 px. This was a manual check. Since version 1.7.0 the script also draws the tabs of `ha-tab` (settings pages) and `ha-tab-group` (dashboards, Tools, dialogs) as a segmented control from the `themes-tab-*` tokens, in a style query like the rows. The track and the segment are pseudo-elements behind the tabs, because about 15 pages set the height and padding of their tabs themselves; each tab draws its part of the track, and the first and last visible ones round it off. Checked on 2026-12-28 in Chromium and WebKit: settings page, Tools, dashboard in normal and edit mode with a hidden view, and the dialog that adds a card, in light, dark and Contrast and at 390 and 1200 px; tabs differed in width by at most 5 px from the bold label. With the standard theme the pages looked the same pixel for pixel.
- **D19 Framed apps with the component library (2026-12-28).** Apps that Home Assistant shows in a frame can be built on its own component library, Web Awesome. They receive the colours of D13, but take their fonts, text sizes, corners and status colours from the defaults of the library, often draw bars in the accent colour, and take their light or dark mode from their own setting or the operating system. When that mode differed from the mode of Home Assistant, dark components appeared on light surfaces or the reverse. The owner asked for the theme to reach as many components as possible, without rules for single apps. `frontend/app-theme.js` therefore recognises the library by its variable `--wa-color-surface-default`, never an app by its name. It gives the library variables (`--wa-*`) the values that Home Assistant uses, and finds the rest by pattern in the shared style sheets of the components (`elementStyles`, as in D18): a rule for a header or toolbar filled with the accent colour, or with a variable of the app that refers to it, takes `app-header-*`, or no fill in a dialog; a card that takes its outline and radius straight from the library takes `ha-card-*`; a code editor (`.cm-editor`) takes the code font. A part that matches no pattern keeps its own look. The mode reaches an app through the `wa-dark` and `wa-light` classes of the library, through a declared `dark` property of its root element, and through its `prefers-color-scheme` queries. It replaces the display choice of the app while it is framed, because its surfaces come from Home Assistant either way; the stored choice is not changed and applies again outside Home Assistant. An app without the library gets nothing from this script, unless it has two palettes of its own (D24). All values come from the active theme, the standard one included; the script holds none. It is a separate file so that `iframe-theme.js` keeps its rule of copying colours only, which `tests/test_security.py` enforces: sizes broke other pages. `iframe-theme.js` announces each frame it themes with a window event. It also reads the mode from the `color-scheme` meta tag, because Home Assistant no longer sets the property on the page, and sets it on the frame element, from which Safari takes the dark mode preference of a framed page (measured; Chromium 161 does not). A bar has no blur: a backdrop filter would hold a fixed menu inside the bar and cut it off. Checked on 2026-12-28 in Home Assistant 2026.12.3, in Chromium and WebKit, in light, dark, Contrast and the standard theme: a released app with the library at 390 and 1300 px (overview, table, menu, settings, create dialog and editor), an invented app with the library, and an invented app without it, whose measured styles did not change. A local proxy stood in for the ingress of the Supervisor. This was a manual check. Alternative rejected: rules per app (unmaintainable, as in D13).
- **D20 No visual value in a script (2026-12-28).** The scripts of D13, D17, D18 and D19 held a few visual values of their own: the 1 px and 2 px widths of the field outline, and copies of stock values of Home Assistant (font, text size, letter spacing, row height, two colours, a border width, a letter case and the breakpoints of a toast) as fallbacks for themes without the token. The owner asked that every visual value comes from the theme file. The outline widths are now the tokens `themes-field-border-width` and `themes-field-focus-width`. Where Home Assistant fixes a value in a rule of a component, the script changes that rule to read the token first and keeps the value it finds there as the fallback, as `app-theme.js` already did for cards; where Home Assistant has a variable, the script refers to it. A stock value is therefore never copied and follows Home Assistant when it changes. A rule that a release renames is not found and keeps the stock look. The two stock canvas fonts stay in the script because it searches for them; it never sets them. Neutral values that switch a part off, such as `0px`, `none` or `transparent`, are allowed. `tests/test_theme_packs.py` rejects colours, lengths, fonts and letter cases in a script. Alternative rejected: style queries for every rule, because browsers without them would lose the field shape they have today. Checked on 2026-12-28 on Home Assistant 2026.12.3 with frontend 20261125.7: the computed styles of 12 pages in both themes and the standard theme, light and dark, before and after the change in Chrome, and the fields and toast in Chrome at 400 px width and in WebKit.
- **D21 Buttons and media browser (2026-12-29).** Buttons did not form one system: toggle groups joined a solid and a tinted blue button, some buttons had outlines, destructive buttons were solid red, and the player button of the Media page looked like the main action. The Media page also had a light blue of its own. The owner asked for buttons, colours and borders to be consistent on every page. `frontend/theme-fonts.js` (D17, D18) therefore adds rules to `ha-button`, `ha-button-toggle-group`, `ha-outlined-icon-button`, `ha-bar-media-player`, `ha-media-player-browse` and `ha-media-player-browse-list-item` that read `--themes-button-*`, `--themes-tab-*` and `--themes-media-*` tokens. They sit in style queries, so a theme without the tokens keeps the stock look, and they change no size, text or behaviour of a button. Home Assistant shows its own media sources, such as Camera, as pictures from its brands service, which no variable reaches. The script draws such a picture once on a canvas of 32 by 32 pixels in the browser. Only if every solid pixel has the colour that Home Assistant itself names for these icons does the picture become the mask of the theme colour, so logos of other products keep their colours. It reads pictures from the address of Home Assistant only, loads nothing else and stores nothing. In framed apps (D19) `app-theme.js` gives buttons that an app draws itself the capsule of Home Assistant if they use the corners of the library, and the secondary look if they are an outline in the line colour of the library; both are found by pattern. Alternatives rejected: a list of icon names (needs upkeep) and a colour filter (changes other logos).
- **D22 Lines in lists (2026-12-29).** Home Assistant builds the lists of Settings, Profile, the hardware pages and many dialogs from `ha-list-base`, `ha-list-nav` and `ha-list-item-base`, and draws no line between rows. The owner asked for the look of the Media list on every such list. `frontend/theme-fonts.js` (D17, D18) lets a list mark each of its rows except the last one, and a marked row draws the line from the `--themes-list-*` tokens. The rule sits in the shared base components, so new pages are covered without a list of pages. The reverse is a short list of components that must stay as they are, because they are navigation or menus or draw lines of their own; a renamed component would get lines but lose nothing else. The script also centres the position slider of the Media page while nothing plays, keeps a distance below buttons in card titles on six pages, and shows disabled buttons in the disabled colour only, which the component library dimmed a second time on some pages. All rules sit in style queries or fall back to the stock value.
- **D23 Scope of the platform documents (2026-12-31).** The layer, security, technical, coding and implementation documents were written for an integration that talks to a device. Each of them now starts with an applicability note that says which parts apply to this product, because it has no device library, coordinator, polling, credentials, TLS client or action of its own. The device parts stay in place as the baseline for a later product with a device, and they create no obligation here. Where a document and a project file named different values, the project file won: the line length is 120, Ruff is 0.17.7 and Pylint is 4.2.0. The links of the theme documents pointed to `technical.requirements.instructions.md`, which now holds the platform requirements, so they were changed to this document. The product requirements were added, and `CLAUDE.md` was replaced by `AGENTS.md`. The record describes the state of the code and changes no behaviour. The owner accepted it on 2026-12-31 and decided on the same day that dashboards belong to the product scope and are developed later, which reverses the closing note of pull request 32.
- **D24 Framed apps with their own palette (2026-12-31).** Some framed apps declare literal colours as root variables, once for light and once for dark, and select them with an attribute such as `data-theme` or with the preference of the browser. The colours of D13 never reached them, because they read names of their own, and the toolkit and code editor of such an app add fixed colours. The owner asked for the theme to reach these apps in the generic way of D19. `frontend/app-theme.js` therefore recognises an app by its two palettes and never by its name. The words in the name of a variable, such as text, border, surface, bar or accent, decide which value of the theme it takes; where a name states an area only, the two modes tell a text from a surface. A name that Home Assistant uses itself keeps its meaning. A name without a purpose, a tinted pair of a surface and its text, and a colour that is not computed as RGB keep the value of the app. A translucent surface of the theme is composed over the page colour, because a framed app has no wallpaper, and the card colour stands in for a surface that a theme leaves out or fills with a gradient. One fixed style sheet themes the parts that variables do not reach: Materialize up to version 1, which has no variables, is recognised by its script object, and the Ace editor takes the `codemirror-*` colours as a whole or, under a theme without them, keeps its own. Only the code font reaches the text of the editor, because it measures one character for all. The mode follows Home Assistant through the attribute and the `prefers-color-scheme` queries. The attribute changes only while the app would show the other mode, and the app gets its own value back before it hears of a change, so its saved choice is kept. While Home Assistant forces the mode, the display switch of the app has no visible effect. No new token was needed. Checked on 2026-12-31 in Home Assistant 2026.12.3 with frontend 20261125.7: a released app of this kind in both packaged themes and the standard theme, in light and dark, with an equal and an opposite preference of the browser, and after a live change of the mode, in Chromium at 390 and 1300 px and, for the packaged themes, in WebKit. Every measured text reaches 4.5:1 in the packaged themes. An invented app with palettes, a Bootstrap page, a page with colours in OKLCH and a page with one palette were compared with the previous version: the last two did not change, and the Bootstrap page now follows the mode of Home Assistant. A local proxy stood in for the ingress of the Supervisor. This was a manual check. Alternatives rejected: rules per app (as in D13), loading an unreadable style sheet again (a network request), and matching every root variable by its brightness (a colour scale would lose its meaning). The [feature requirements](./features/framed.app.palettes.feature.requirements.instructions.md) hold the acceptance criteria.
- **D25 Least text sizes in framed apps (2026-12-31).** An app of D24 wrote its timestamps at half its text size, about 7 px, and its code at 12 px. The owner found the timestamps unreadable and the code too small on a real installation. Apple states 11 pt as the smallest text, and the type scale of the [Apple Design instructions](../instructions/apple-design.instructions.md) gives timestamps the Caption 1 style of 12 px (AD-020). The packaged themes therefore declare two tokens: `themes-app-caption-size` with 12 px and `themes-app-code-size` with the body size of the theme, 15 px. `frontend/app-theme.js` uses them as least sizes. Each readable style rule of the app with a font size takes the larger of its own size and the token, so larger text and later rules stay in force. Text that was smaller also takes the regular weight, and the secondary text colour if it had the main one, because it is a detail. The editor keeps a larger size that the user picks, and measures its characters again so that the cursor stays in place. Rows of the toolkit lose their fixed height, because larger text can need a second line (AD-023). This departs from D13, which copies no size into a frame, only for apps with their own palettes and only through these tokens; a theme without them changes nothing. Text whose rule sits in a style sheet of another host, or in the markup, keeps its size. After a live change to a theme without the tokens, the weight and colour of raised text return when the page is loaded again. Checked on 2026-12-31 in Home Assistant 2026.12.3 with a released app in Chromium and WebKit, in both packaged themes and the standard theme. This was a manual check. Alternative rejected: a fixed size for all small text, because it would also shrink larger text.

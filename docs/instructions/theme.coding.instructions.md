## Overview

This document sets the coding standards for the Home Assistant Theme project, a deliverable that restyles every user-facing surface of Home Assistant and not only dashboards. It applies to everyone who writes, reviews or releases code, configuration and documentation for the project. It follows the technical requirements in [Technical Requirements — Home Assistant Theme](../requirements/theme.technical.requirements.instructions.md) and treats that document as the source of truth for scope, architecture, security and compliance. Rules use the identifiers TR-AREA-nn to refer to requirements of that document and short prefixes such as CD-001 for rules defined here.

> Assumption A-C01 (closed on 2026-12-31): the product, layer architecture and security architecture documents now exist in `docs/requirements/`. The layer model below describes the planned theme pipeline and not the integration.

**Applicability.** The theme is delivered by a custom integration (D7 of the technical requirements), and the pipeline of token files, generator, render harness and compatibility monitor is not built. The table states which rules are in force. A rule for a part that does not exist applies when that part is added.

| Rules                                                          | State in this repository                                                                                                                                                                             |
| -------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TH-001 to TH-020                                               | In force for every theme pack. D11 lists the rules that `domain/validation.py` and the catalog enforce at runtime. Tests and review cover the others. TH-020 waits for the coverage manifest.         |
| SEC-002, SEC-003, SEC-006, SEC-008 to SEC-013, SEC-015         | In force. Dependencies are pinned by version and not by hash, and no checksum is published, so SEC-012 and SEC-013 are met in part.                                                                 |
| CS-011 to CS-013, SEC-004, SEC-005, SEC-007, PF-006            | Wait for the generator. The test suite applies a budget of 2 seconds to loading the packs.                                                                                                          |
| Python style, types, line length, linting and coverage         | Set by `pyproject.toml` and the coding instructions: line length 120, Ruff 0.17.7, Pylint 4.2.0, strict mypy, and at least 95 percent coverage. They replace FM-001, LT-001 and the sample below. |
| Node.js, TypeScript, Playwright, Prettier, uv lock, pre-commit | Not used.                                                                                                                                                                                            |

## Architectural Foundation

The project is a build-and-verify pipeline. Declarative design inputs are turned into one distributable artefact by a deterministic generator, and independent verifiers prove that the artefact is complete, safe, accessible and renderable before a release is cut. The artefact is static data, so no runtime component is added to the user's system. Responsibilities are separated into layers with a one-way dependency direction, and each layer exposes a small public surface to the layer above it.

### Core Layers

- Token Sources layer holds the design intent as data (palette, roles, typography, radius, spacing and per-mode overrides) and has no behaviour, see [Module Specifications, M1](../requirements/theme.technical.requirements.instructions.md#module-specifications).
- Generation layer turns token data into the distributable artefact deterministically and has no network access, see [Module Specifications, M2](../requirements/theme.technical.requirements.instructions.md#module-specifications).
- Verification layer proves the artefact is valid, safe, accessible, fully covering and renderable through the validator, contrast checker, coverage manifest, render harness and compatibility monitor, see [Module Specifications, M3 to M7](../requirements/theme.technical.requirements.instructions.md#module-specifications).
- Release layer packages the verified artefact, writes release metadata and documentation and attests the result, see [Module Specifications, M8 and M9](../requirements/theme.technical.requirements.instructions.md#module-specifications).

Dependencies point from the Release layer down to the Verification layer, from the Verification layer down to the Generation and Token Sources layers, and from the Generation layer down to the Token Sources layer only, and no layer imports from a layer above it.

```mermaid
flowchart TD
    REL["Release layer"] --> VER["Verification layer"]
    VER --> GEN["Generation layer"]
    GEN --> TOK["Token Sources layer"]
    VER --> TOK
```

The diagram shows the allowed dependency direction from the Release layer down to the Token Sources layer.

> Assumption A-C02: The default architecture document path named in the template does not exist, so each layer links to the Module Specifications section of the technical requirements instead.

### Architectural Principles

- Separation of concerns keeps design data, generation, verification and release in distinct layers so that each can change without touching the others.
- Dependency direction is strictly downward so that lower layers can be tested and reused without the layers above them.
- Single source of truth means every design value is defined once and referenced by role everywhere else.
- Determinism means identical inputs always produce byte-identical outputs so that reviews and releases are reproducible.
- Fail closed means any invalid, unknown or unverifiable input stops the pipeline instead of producing a partial artefact.
- Least privilege means build jobs and tools receive only the permissions they need and no network access they do not use.
- Modularity means each module has one responsibility and a narrow public interface that tests and other modules rely on.
- Evolvability means new variants, accents and platform versions are added by data and configuration changes, not by new code paths.

## Core Development Principles

The principles below apply to every language in the project, and each is enforced by a tool or a review check named in its row. Code is written for the next maintainer, so clarity outranks cleverness.

| ID     | Priority | Principle                                                                                               | Rationale                                                               | Enforcement                             |
| ------ | -------- | ------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------- | --------------------------------------- |
| CD-001 | Must     | Every design value is defined once in a token file and referenced elsewhere by role.                    | Duplicated values drift apart between light and dark modes (TR-GEN-01). | Validator duplicate-value check, review |
| CD-002 | Must     | Functions that transform data are pure and do not read the clock, environment, network or global state. | Pure functions make the output deterministic (TR-ARC-02).               | Unit tests, review                      |
| CD-003 | Must     | The pipeline fails with a clear error on invalid input and never emits a partial or guessed artefact.   | A partial theme silently degrades user interfaces (TR-ERR-01).          | Tests with broken fixtures (TR-TST-04)  |
| CD-004 | Must     | Code states intent through names and types rather than comments that restate the code.                  | Self-explaining code stays correct when it changes.                     | Review, ruff naming rules               |
| CD-005 | Should   | Each function does one thing, fits on one screen and has at most four parameters.                       | Small functions are easy to test and review.                            | ruff complexity and argument rules      |
| CD-006 | Should   | Data structures are immutable after construction unless mutation is the stated purpose.                 | Immutability removes order-dependent defects.                           | mypy strict, review                     |
| CD-007 | Must     | Magic numbers and strings are named constants defined next to their rule.                               | Named constants document thresholds such as contrast ratios.            | ruff PLR2004                            |
| CD-008 | Should   | A change is the smallest one that satisfies the requirement and adds no speculative abstraction.        | Speculative code adds maintenance cost without value.                   | Review                                  |

The sample for CD-002 shows a pure alias resolver; a function that prints or reads settings fails the rule.

```python
from collections.abc import Mapping


def resolve_token(name: str, tokens: Mapping[str, str]) -> str:
    """Return the final value of a token, following `@alias` references."""
    seen: set[str] = set()
    value = tokens[name]
    while value.startswith("@"):
        if value in seen:
            raise ValueError(f"alias cycle at {value}")
        seen.add(value)
        value = tokens[value.removeprefix("@")]
    return value
```

```python
# Non-compliant: reads global state and prints instead of returning or raising.
TOKENS: dict[str, str] = {}


def resolve_token(name):
    print("resolving", name)
    return TOKENS[name]
```

## Key Technologies & Frameworks

The technologies below are the current baseline, resolved against the session date of 2026-12-08. Any item can be replaced through a recorded decision in the pull request that changes it, provided the replacement passes the same quality gates.

### Key Technologies

| Technology                         | Confirmed version                                                 | Role                                                          | Basis                 |
| ---------------------------------- | ----------------------------------------------------------------- | ------------------------------------------------------------- | --------------------- |
| Home Assistant Core and frontend   | 2026.12.3 in the pinned tests                                     | Target platform whose theme specification the project follows | TR stack table; [R13] |
| Home Assistant container image     | `ghcr.io/home-assistant/home-assistant:2026.12`, pinned by digest | Test oracle in CI                                             | TR-INF-03; [R14]      |
| YAML 1.1 as read by Home Assistant | Home Assistant loader (PyYAML rules)                              | Format of the theme file                                      | TR-ARC-01; [R01]      |
| Python                             | Floor 3.11, CI on 3.14                                            | Language of the generator, validator and tests                | TR stack table; [R14] |
| Node.js                            | v26.14.0 LTS                                                      | Runtime of the render and accessibility harness               | [R38]                 |
| TypeScript                         | Latest stable, pinned in the lock file                            | Language of the render harness tests                          | Assumption A-C03      |
| GitHub Actions                     | Hosted runners                                                    | CI and release automation                                     | TR-INF-01             |
| Git and GitHub                     | Current                                                           | Source control, review, releases and attestations             | TR-REL-01             |

Replacing an item requires updating this table, the lock files and the affected samples in the same pull request.

> Assumption A-C03: The TypeScript version was not researched, so it is pinned at the latest stable at implementation start and recorded in the lock file.

### Key Frameworks & Libraries

| Name                     | Confirmed version                          | Contribution                                                      | Integration rule                                                      |
| ------------------------ | ------------------------------------------ | ----------------------------------------------------------------- | --------------------------------------------------------------------- |
| PyYAML                   | 6.0.4                                      | Parses token files and emits the theme file                       | Use only `safe_load` and `safe_dump` (SEC-002).                       |
| Jinja2                   | 3.1.6                                      | Renders README and coverage tables from data                      | Use `StrictUndefined` and never render untrusted templates (SEC-005). |
| pytest                   | 9.2.0                                      | Unit and integration tests                                        | Run with strict markers and strict config.                            |
| hypothesis               | 6.170.33                                   | Property tests for colour maths and the value grammar             | Use the `ci` profile in CI.                                           |
| ruff                     | 0.17.6                                     | Linting and formatting of Python                                  | One configuration in `pyproject.toml`.                                |
| mypy                     | 2.4.1                                      | Static type checking of Python                                    | Strict mode on all packages.                                          |
| yamllint                 | 1.38.0                                     | Linting of YAML files                                             | One `.yamllint` file at the repository root.                          |
| pre-commit               | 4.7.0                                      | Runs hooks before commit                                          | Hook revisions are frozen to tags or hashes.                          |
| uv                       | 0.13.13                                    | Locked and hash-verified Python environments                      | `uv sync --frozen` in CI.                                             |
| Playwright Test          | 1.65.2                                     | Rendering, screenshots and request logging against Home Assistant | Baselines are created in the pinned CI container only.                |
| axe-core for Playwright  | 4.14.1                                     | Automated WCAG scans of rendered surfaces                         | Scan only after the theme is applied.                                 |
| Prettier                 | 3.10.2                                     | Formatting of TypeScript, JSON and Markdown                       | Theme files are excluded.                                             |
| markdownlint-cli2        | 0.24.2                                     | Linting of Markdown                                               | One `.markdownlint-cli2.yaml` file.                                   |
| actionlint               | 1.7.12                                     | Linting of workflow files                                         | Runs in pre-commit and CI.                                            |
| zizmor                   | 1.33.1                                     | Security audit of workflow files                                  | Fails CI at medium severity and above.                                |
| hacs/action              | Pinned by commit SHA of the default branch | HACS validation with `category: theme`                            | The last tagged release is from 2022, so the pin is reviewed monthly. |
| actions/attest           | v4.2.2                                     | Build provenance attestation                                      | Pinned by commit SHA with the release job's minimum permissions.      |
| OpenSSF Scorecard action | v2.6.0                                     | Weekly repository posture checks                                  | Results are reviewed in the maintenance review.                       |

Versions come from the registries and release pages cited in the references; hash-pinned lock files are the authority for installed versions.

The sample shows the agreed Python project configuration used by the linter, type checker and test runner.

```toml
[project]
name = "hatheme"
requires-python = ">=3.11"
dependencies = ["PyYAML>=6.0.4", "Jinja2>=3.1.6"]

[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "SIM", "S", "PT", "RUF", "C4", "PLR2004"]

[tool.ruff.lint.per-file-ignores]
"tests/**" = ["S101", "PLR2004"]

[tool.mypy]
strict = true
warn_unreachable = true
enable_error_code = ["ignore-without-code"]

[tool.pytest.ini_options]
addopts = "-ra --strict-markers --strict-config"
xfail_strict = true
```

The sample shows the agreed Playwright settings for deterministic screenshots.

```typescript
import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "e2e",
  workers: 1,
  expect: {
    toHaveScreenshot: {
      maxDiffPixelRatio: 0.01,
      animations: "disabled",
      caret: "hide",
    },
  },
  use: {
    baseURL: "http://localhost:8123",
    reducedMotion: "reduce",
    viewport: { width: 1280, height: 800 },
  },
});
```

## Technical Standards

The standards below are mandatory rules with an identifier and a priority of Must, Should or May in the meaning of RFC 2119 and RFC 8174. Tools enforce them wherever possible, and a reviewer checks the rest.

### Coding Standards

**Repository layout and layer boundaries.** The directory layout mirrors the layers so that a path shows its layer.

```text
tokens/            Token Sources layer: YAML token files and the token schema
src/hatheme/       Generation and Verification layers: Python package
e2e/               Verification layer: render and accessibility tests
themes/            Generated artefact: exactly one theme file
docs/              Requirements, instructions and generated documentation
```

| ID     | Priority | Rule                                                                                                       | Rationale                                                          | Enforcement                           |
| ------ | -------- | ---------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ | ------------------------------------- |
| CS-001 | Must     | Modules in `tokens` and `generate` never import from `verify` or `release`.                                | Upward imports break the dependency direction.                     | ruff banned-import rule, import tests |
| CS-002 | Must     | Each Python module exposes its public names through `__all__` and other modules import only those names.   | A narrow surface limits coupling.                                  | ruff F822, review                     |
| CS-003 | Must     | The generator writes only inside the configured output root and rejects any path that resolves outside it. | Path traversal is CWE-22 (TR-VAL-05).                              | Unit tests, review                    |
| CS-004 | Must     | Errors are raised as subclasses of one project exception and are never swallowed.                          | Swallowed errors hide broken themes (TR-ERR-01).                   | ruff BLE001 and S110                  |
| CS-005 | Must     | Every error message names the file and rule, and contains no absolute path, token or environment value.    | Messages are published in CI logs (TR-ERR-01).                     | Review, tests                         |
| CS-006 | Must     | Functions are typed and return values instead of mutating arguments.                                       | Typed pure functions are testable (CD-002).                        | mypy strict                           |
| CS-007 | Must     | Files are opened with an explicit UTF-8 encoding and closed by context managers or `Path` helpers.         | Platform defaults make output differ between machines (TR-ARC-02). | ruff PLW1514                          |
| CS-008 | Must     | Output is sorted or ordered by the token file order and never by hash or set order.                        | Set order is not stable between runs (TR-ARC-02).                  | Determinism test                      |
| CS-009 | Should   | A test exists for every rule identifier in the validator and for every public function.                    | Rules without tests rot (TR-TST-01).                               | Coverage gate of 90 percent           |
| CS-010 | Must     | Tests use only synthetic data from fixtures or the Home Assistant demo integration.                        | Real data would leak personal information (TR-TST-02).             | Review                                |

The sample for CS-004 and CS-005 shows a project exception and a loader that raises it without leaking paths.

```python
from pathlib import Path

import yaml


class ThemeError(Exception):
    """Base class for all expected project errors."""


def load_tokens(path: Path) -> dict[str, str]:
    """Load a token file and return a flat mapping of names to values."""
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as err:
        raise ThemeError(f"{path.name}: invalid YAML") from err
    if not isinstance(data, dict):
        raise ThemeError(f"{path.name}: top level must be a mapping")
    return {str(key): str(value) for key, value in data.items()}
```

The sample for CS-003 shows a safe output path.

```python
from pathlib import Path


def safe_output_path(root: Path, name: str) -> Path:
    """Return `root/name` or raise when the result escapes `root`."""
    target = (root / name).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError("output path escapes the output root")
    return target
```

**Theme authoring rules.** These rules govern the content of every generated theme file and come from the Home Assistant theme specification and the frontend source (R01, R05, R06). The source facts below were read from the frontend `dev` branch snapshot with package version 20261125.0 and are rechecked monthly by the compatibility job (TR-CMP-01).

| ID     | Priority | Rule                                                                                                                                                                                                         | Rationale                                                                                             | Enforcement                |
| ------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------- | -------------------------- |
| TH-001 | Must     | The theme file contains only theme names mapped to variable maps and is loadable with `!include_dir_merge_named`.                                                                                            | This is the documented split layout (TR-ARC-04).                                                      | Validator, `check_config`  |
| TH-002 | Must     | Variable keys are written without the `--` prefix because the frontend adds it.                                                                                                                              | A `--` prefix would create a variable named with four dashes (R05).                                   | Validator (TR-VAL-03)      |
| TH-003 | Must     | Every value is a string and every hex colour is quoted.                                                                                                                                                      | An unquoted `#` starts a YAML comment and drops the value (R01).                                      | Emitter, validator         |
| TH-004 | Must     | Every theme defines both `modes.light` and `modes.dark` so the user can choose the mode.                                                                                                                     | A theme with only one mode forces that mode (R06).                                                    | Validator (TR-GEN-03)      |
| TH-005 | Must     | Mode-independent values sit at the top level and mode values sit under `modes`, in that layering order.                                                                                                      | Home Assistant layers default, top level, then mode (R01).                                            | Validator                  |
| TH-006 | Must     | The dark mode defines every colour the light mode defines so no value falls through to the default dark base.                                                                                                | Missing dark values show the default look beside custom surfaces.                                     | Coverage check             |
| TH-007 | Must     | Either no `ha-color-primary-*` key is defined or the complete scale 05 to 95 is defined.                                                                                                                     | Defining any one key disables the generated palette (R05, TR-GEN-04).                                 | Validator                  |
| TH-008 | Must     | Colours that tint others (`primary-text-color`, `card-background-color`, `primary-color`, `accent-color`) are hex values or have an explicit `rgb-` twin.                                                    | Automatic `rgb-` twins exist only for hex values (R05, TR-GEN-05).                                    | Validator                  |
| TH-009 | Must     | Neutral, danger, warning and success palettes and form tokens are defined explicitly because they are not derived from `primary-color`.                                                                      | Only the primary palette is generated (R05).                                                          | Coverage check             |
| TH-010 | Must     | Variables listed as having no effect are never emitted.                                                                                                                                                      | Dead variables hide real coverage gaps (TR-CMP-03).                                                   | Validator (TR-VAL-04)      |
| TH-011 | Must     | State colours use the documented lookup names `state-{domain}-{device_class}-{state}-color`, `state-{domain}-{state}-color`, `state-{domain}-(active\|inactive)-color` and `state-(active\|inactive)-color`. | These are the only documented state patterns (R01).                                                   | Validator                  |
| TH-012 | Must     | The theme sets `app-theme-color` per mode so the browser theme colour matches the interface.                                                                                                                 | The frontend reads this property for the theme-color meta tag (R06).                                  | Coverage check (TR-COV-04) |
| TH-013 | Must     | Panel surfaces are set through `ha-panel-background`, `ha-panel-toolbar-background` and `ha-data-table-background`, and dashboards through `lovelace-background`.                                            | These are the documented panel properties and dashboards read `lovelace-background` first (R01, R15). | Coverage check             |
| TH-014 | Should   | Cards are set through `ha-card-background`, `ha-card-border-radius`, `ha-card-border-width`, `ha-card-border-color` and `ha-card-box-shadow` in addition to `card-background-color`.                         | `ha-card` reads the `ha-card-*` names first (R16).                                                    | Coverage check             |
| TH-015 | Must     | The theme sets both the legacy variables and the semantic `ha-color-*` tokens until the frontend removes the legacy set.                                                                                     | The shell reads legacy names and new controls read semantic tokens (R15).                             | Coverage check             |
| TH-016 | Must     | Sizes, radii, spacing, fonts and shadows use the `ha-*` layout tokens and not component-internal names.                                                                                                      | Layout tokens are the shared scale (R04, R09).                                                        | Validator                  |
| TH-017 | Must     | Fonts are system or generic families only and the theme never loads a remote font.                                                                                                                           | Remote fonts leak requests (TR-VAL-01, TR-VAL-02).                                                    | Validator                  |
| TH-018 | Must     | The animation duration variables are not overridden in a way that removes the reduced-motion collapse.                                                                                                       | Home Assistant sets them to 1ms for reduced motion (R04).                                             | Review                     |
| TH-019 | Must     | The theme name is unique, ASCII and at most 32 characters, and is quoted when used in `frontend.set_theme`.                                                                                                  | The name is displayed in the profile picker and used by the action (R02).                             | Validator                  |
| TH-020 | Must     | Every variable the theme defines appears in the coverage manifest with a surface, a mode and a test.                                                                                                         | Unmapped variables are untested (TR-COV-01).                                                          | Coverage check             |

The sample for TH-001 to TH-005 shows the file layout with mode-independent values at the top level and both modes.

```yaml
example:
  primary-color: "#2f7fd9"
  accent-color: "#ffa600"
  modes:
    light:
      primary-text-color: "#14181f"
      card-background-color: "#ffffff"
      primary-background-color: "#f4f6f9"
      app-theme-color: "#ffffff"
    dark:
      primary-text-color: "#e6e9ef"
      card-background-color: "#1b2028"
      primary-background-color: "#10141a"
      app-theme-color: "#1b2028"
```

The sample for TH-007 shows the complete primary scale form that disables the generated palette.

```yaml
example:
  ha-color-primary-05: "#071b33"
  ha-color-primary-10: "#0d2c52"
  ha-color-primary-20: "#144577"
  ha-color-primary-30: "#1c5fa3"
  ha-color-primary-40: "#2f7fd9"
  ha-color-primary-50: "#4d97ea"
  ha-color-primary-60: "#7ab2f0"
  ha-color-primary-70: "#a3cbf5"
  ha-color-primary-80: "#c6dffa"
  ha-color-primary-90: "#e1eefc"
  ha-color-primary-95: "#f0f6fe"
```

The sample for TH-013 and TH-014 shows the panel and card surfaces for one mode, with the card background partly transparent as the official page advises so a panel gradient shows through.

```yaml
example:
  modes:
    dark:
      ha-panel-background: "linear-gradient(135deg, #10141a, #1b2430) fixed"
      ha-panel-toolbar-background: "rgba(16, 20, 26, 0.6)"
      ha-data-table-background: "transparent"
      lovelace-background: "var(--ha-panel-background)"
      ha-card-background: "rgba(27, 32, 40, 0.8)"
      ha-card-border-radius: "var(--ha-border-radius-xl)"
      ha-card-border-width: "1px"
      ha-card-border-color: "rgba(230, 233, 239, 0.12)"
      ha-card-box-shadow: "var(--ha-box-shadow-s)"
```

The sample for TH-009 and TH-015 shows the form-control neutrals and focus ring that must be set explicitly in each mode.

```yaml
example:
  modes:
    dark:
      ha-color-form-background: "#262d38"
      ha-color-form-background-hover: "#2e3644"
      ha-color-border-neutral-quiet: "#2e3644"
      ha-color-border-neutral-normal: "#4a5568"
      ha-color-border-neutral-loud: "#8b97a9"
      ha-color-focus: "#7ab2f0"
      ha-color-text-secondary: "#a8b2c1"
      ha-color-surface-default: "#1b2028"
      ha-color-surface-low: "#10141a"
```

The sample for TH-011 shows one state colour per documented lookup pattern.

```yaml
example:
  state-active-color: "#ffa600"
  state-inactive-color: "#8b97a9"
  state-light-active-color: "#ffc247"
  state-cover-open-color: "#4d97ea"
  state-binary_sensor-door-on-color: "#ef6c4d"
```

```yaml
# Non-compliant: prefixed key, unquoted hex and a removed variable.
example:
  --primary-color: #2f7fd9
  mdc-typography-font-family: Roboto
```

The theme authoring surface table lists the variables a theme must define for each surface and the source facts that constrain it; it is the working form of the coverage manifest.

| Surface                                   | Variables to define                                                                                                                                                                                                                                            | Source fact                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| ----------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Dashboards, cards and tiles               | `lovelace-background`, `ha-card-*`, `card-background-color`, `primary-text-color`, `secondary-text-color`, `state-*-color`, `ha-picture-border-radius`                                                                                                         | Tile colours come from the `state-*` lookup and `tile-*` variables are set by the card.                                                                                                                                                                                                                                                                                                                                                                                                     |
| Badges and headings                       | `ha-card-*`, `badge-color` is set per badge, `ha-heading-card-title-color`, `ha-heading-card-subtitle-color`                                                                                                                                                   | Badges reuse the `ha-card-*` names.                                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| Sidebar                                   | `sidebar-background-color`, `sidebar-text-color`, `sidebar-icon-color`, `sidebar-selected-icon-color`, `sidebar-menu-button-text-color`                                                                                                                        | The sidebar component does not read `sidebar-selected-text-color`.                                                                                                                                                                                                                                                                                                                                                                                                                          |
| App bar and subpage headers               | `app-header-background-color`, `app-header-text-color`, `app-header-border-bottom`, `app-header-backdrop-filter`, `app-header-edit-background-color`, `app-header-edit-text-color`                                                                             | Headers fall back to `primary-color` and white when unset.                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| Settings and configuration panels         | `ha-panel-background`, `ha-card-*`, `divider-color`, `ha-color-fill-neutral-*`, `label-badge-grey`, `ha-help-tooltip-color`                                                                                                                                    | Configuration pages are built from `ha-card` and expansion panels. In dark mode the stock neutral fills equal the card colour.                                                                                                                                                                                                                                                                                                                                                              |
| Data tables                               | `ha-data-table-background`, `divider-color`, `ha-assist-chip-outline-color`, `ha-chip-label-size`, `themes-table-font-size`, `themes-table-letter-spacing`, `themes-table-row-height`; for the state and action tools `table-row-alternative-background-color` | The table also reads `primary-color` for selection tints. Row text size, spacing and height are fixed; `theme-fonts.js` (D17) replaces them. Every packaged theme declares all three `themes-table-*` tokens, and a script never carries a visual value of its own (D20); `tests/test_theme_packs.py` checks this and that both lists match. A page that needs higher rows keeps its own height. Without `themes-table-font-size` rows follow `ha-font-size-m` at the stock ratio of 0.875. |
| Dialogs and more-info                     | `ha-dialog-surface-background`, `ha-dialog-border-radius`, `ha-dialog-scrim-backdrop-filter`, `ha-dialog-header-title-color`, `dialog-box-shadow`                                                                                                              | The surface falls back to `card-background-color`. Titles and values inherit the body font (D17).                                                                                                                                                                                                                                                                                                                                                                                           |
| Buttons                                   | `ha-color-fill-{primary,neutral,danger,warning,success}-{quiet,normal,loud}-{resting,hover,active}`, `ha-color-on-*`, `ha-color-border-*`                                                                                                                      | Button variants resolve through the `wa-color-*` aliases.                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| Switches, checkboxes and radios           | `ha-color-fill-primary-*`, `ha-color-border-neutral-*`, `ha-color-on-primary-normal`, `ha-switch-*`                                                                                                                                                            | The old `switch-checked-*` variables were removed in 2026.5.                                                                                                                                                                                                                                                                                                                                                                                                                                |
| Inputs, selects and forms                 | `ha-color-form-background*`, `ha-color-border-neutral-*`, `ha-color-border-danger-normal`, `ha-color-text-secondary`, `input-fill-color`, `themes-field-*` with the outline widths `themes-field-border-width` and `themes-field-focus-width` (D18, D20)       | Some configuration pages still read the legacy `input-*` names.                                                                                                                                                                                                                                                                                                                                                                                                                             |
| Sliders                                   | `ha-slider-thumb-color`, `slider-color`, `slider-secondary-color`, `slider-track-color`                                                                                                                                                                        | Control sliders use the `slider-*` set.                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| Chips                                     | `ha-chip-container-color`, `ha-chip-label-color`, `ha-chip-outline-color`, `ha-chip-outline-width`                                                                                                                                                             | The `md-*-chip` names were renamed in 2026.11.                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| History and logbook                       | `state-*-color`, `history-unknown-color`, `history-unavailable-color`, `divider-color`                                                                                                                                                                         | The history timeline reads state colours and has no variables of its own.                                                                                                                                                                                                                                                                                                                                                                                                                   |
| Energy                                    | `energy-grid-consumption-color`, `energy-grid-return-color`, `energy-solar-color`, `energy-battery-in-color`, `energy-battery-out-color`, `energy-non-fossil-color`, `energy-gas-color`, `energy-water-color`, `energy-heat-color`                             | The energy graphs read these through computed styles.                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| Charts                                    | `color-1` to `color-54` or the overriding `graph-color-1` to `graph-color-54`                                                                                                                                                                                  | Series colours wrap after 54. The font is fixed to Roboto; `theme-fonts.js` (D17) replaces it.                                                                                                                                                                                                                                                                                                                                                                                              |
| Map                                       | `map-filter`, `ha-color-surface-default`, `primary-color`                                                                                                                                                                                                      | The neon map style uses a fixed dark palette and cannot be themed with variables.                                                                                                                                                                                                                                                                                                                                                                                                           |
| Code editors                              | `code-editor-background-color`, `code-editor-gutter-color`, `codemirror-*`                                                                                                                                                                                     | The `codemirror-*` set has fixed hex fallbacks. The background also fills popups, so it must be opaque.                                                                                                                                                                                                                                                                                                                                                                                     |
| Tabs                                      | `themes-tab-*` (D18)                                                                                                                                                                                                                                           | A theme that omits `themes-tab-track-background` keeps the underline. A theme that sets it declares all `themes-tab-*` tokens, with the colours per mode.                                                                                                                                                                                                                                                                                                                                   |
| Buttons and toggle groups                 | `themes-button-secondary-*`, `themes-button-destructive-*` (D21); toggle groups read `themes-tab-*`                                                                                                                                                            | A theme that omits `themes-button-secondary-background` or `themes-button-destructive-background` keeps the stock buttons. A theme that sets one declares all tokens of that group.                                                                                                                                                                                                                                                                                                         |
| Lists and card titles                     | `themes-list-*`, `themes-card-header-gap` (D22)                                                                                                                                                                                                                | A theme that omits `themes-list-separator-color` keeps lists without lines. A theme that sets it declares all `themes-list-*` tokens.                                                                                                                                                                                                                                                                                                                                                       |
| Media page                                | `themes-media-*` (D21)                                                                                                                                                                                                                                         | A theme that omits `themes-media-icon-color` or `themes-media-list-background` keeps the stock icons or list.                                                                                                                                                                                                                                                                                                                                                                               |
| Clickable list rows and calendar          | `themes-row-padding-inline`, `themes-calendar-*` (D18)                                                                                                                                                                                                         | `theme-fonts.js` reads them through a style query, so a theme that omits `themes-row-padding-inline` or `themes-calendar-event-tint` keeps the stock look. A theme that sets the tint declares all `themes-calendar-*` tokens.                                                                                                                                                                                                                                                              |
| Toasts and tooltips                       | `ha-color-neutral-10`, `ha-color-on-neutral-loud`, `ha-color-surface-default`, `ha-tooltip-box-shadow`, `themes-toast-*` (D18)                                                                                                                                 | The toast background is a neutral palette step.                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| Scrollbars and focus                      | `scrollbar-thumb-color`, `ha-color-focus`, `wa-focus-ring-width`, `wa-focus-ring-offset`                                                                                                                                                                       | The focus ring resolves to `ha-color-focus`.                                                                                                                                                                                                                                                                                                                                                                                                                                                |
| Typography and shape                      | `ha-font-family-*`, `ha-font-body`, `ha-font-body-l`, `ha-font-body-s`, `ha-font-size-*`, `ha-font-weight-*`, `ha-line-height-*`, `ha-border-radius-*`, `ha-space-*`                                                                                           | `mdc-typography-*` has no effect since 2026.11. The page body is fixed to Roboto and 14 px; see D17.                                                                                                                                                                                                                                                                                                                                                                                        |
| Browser chrome                            | `app-theme-color`                                                                                                                                                                                                                                              | The theme-color meta tag takes this computed value.                                                                                                                                                                                                                                                                                                                                                                                                                                         |
| Login, authorisation and onboarding pages | None                                                                                                                                                                                                                                                           | User themes are not loaded before login, so these pages cannot be themed.                                                                                                                                                                                                                                                                                                                                                                                                                   |
| Companion apps                            | Same as the web interface                                                                                                                                                                                                                                      | The variables read by the companion apps are not confirmed and are tested on devices.                                                                                                                                                                                                                                                                                                                                                                                                       |

> Assumption A-C04: Surface-to-variable mappings come from a grep of the frontend `dev` snapshot and not a release tag, and the tile, badge and heading components were read only in part, so TR-COV-02 confirms every mapping by a rendered test.

**Generator and validator code.** The next rules govern the Python code that writes and checks the theme file.

| ID     | Priority | Rule                                                                                                                                                 | Rationale                                                                 | Enforcement            |
| ------ | -------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- | ---------------------- |
| CS-011 | Must     | The theme file is written only through `yaml.safe_dump` with block style, unsorted keys, a width large enough to avoid wrapping and Unicode allowed. | Raw string building can emit unquoted hex or injected syntax (TR-VAL-05). | Unit tests, review     |
| CS-012 | Must     | The emitted file is read back with `yaml.safe_load` and compared with the input before it is written.                                                | A round trip proves the file means what the tokens say.                   | Unit tests             |
| CS-013 | Must     | Values are checked against the allow-list grammar before emission and the check never uses regular expressions with nested quantifiers.              | Nested quantifiers allow catastrophic backtracking.                       | Property tests, review |
| CS-014 | Must     | Hand-written YAML uses two-space indentation, double quotes for strings, lowercase `true` and `false` and no inline mappings.                        | This follows the Home Assistant documentation YAML style (R12).           | yamllint, review       |
| CS-015 | Must     | The strings `yes`, `no`, `on`, `off`, `y`, `n`, `null` and `~` are never used as unquoted values.                                                    | The Home Assistant loader reads them as booleans or null (R12).           | yamllint truthy rule   |

The sample for CS-011 and CS-012 shows the emitter with its round-trip check.

```python
import yaml

Theme = dict[str, dict[str, object]]


def dump_themes(themes: Theme) -> str:
    """Serialise themes as block-style YAML and prove the result round-trips."""
    text = yaml.safe_dump(
        themes, sort_keys=False, default_flow_style=False, allow_unicode=True, width=1000
    )
    if yaml.safe_load(text) != themes:
        raise ValueError("emitted YAML does not round-trip")
    return text
```

```python
# Non-compliant: string building emits an unquoted hex colour that is a YAML comment.
def dump_theme(name: str, color: str) -> str:
    return f"{name}:\n  primary-color: {color}\n"
```

The sample for TH-003, TH-010 and CS-013 shows the value allow-list check.

```python
import re

DATA_URL = re.compile(r"url\(\s*['\"]?data:image/(?:svg\+xml|png)[;,]", re.IGNORECASE)
FORBIDDEN = re.compile(r"@import|expression\(|javascript:|[;{}\n]", re.IGNORECASE)
MAX_VALUE_CHARS = 16 * 1024


def check_value(key: str, value: str) -> list[str]:
    """Return the rule violations of one theme variable."""
    problems: list[str] = []
    if key.startswith("--"):
        problems.append(f"{key}: remove the -- prefix")
    if "url(" in value.lower() and not DATA_URL.search(value):
        problems.append(f"{key}: remote url() is not allowed")
    if FORBIDDEN.search(value):
        problems.append(f"{key}: forbidden syntax in value")
    if len(value) > MAX_VALUE_CHARS:
        problems.append(f"{key}: value is longer than {MAX_VALUE_CHARS} characters")
    return problems
```

### Naming Conventions

| Construct                          | Convention                                                                 | Sample                                      |
| ---------------------------------- | -------------------------------------------------------------------------- | ------------------------------------------- |
| Python variables and functions     | `snake_case` verbs for functions                                           | `resolve_token`                             |
| Python classes and exceptions      | `PascalCase`, exceptions end with `Error`                                  | `ThemeError`                                |
| Python constants                   | `UPPER_SNAKE_CASE`                                                         | `MAX_VALUE_CHARS`                           |
| Python modules and packages        | Short lowercase, no hyphens                                                | `contrast.py`                               |
| TypeScript variables and functions | `camelCase`                                                                | `externalRequests`                          |
| TypeScript types                   | `PascalCase`                                                               | `SurfaceEntry`                              |
| Theme variable keys                | Lowercase kebab-case without the `--` prefix, as defined by Home Assistant | `ha-card-border-radius`                     |
| Theme names                        | Human-readable ASCII words, at most 32 characters                          | `Example`                                   |
| Token names                        | Lowercase kebab-case by role                                               | `surface-card`                              |
| Token aliases                      | Name prefixed with `@`                                                     | `@surface-card`                             |
| Files and directories              | Lowercase with hyphens, except Python modules                              | `coverage-manifest.yaml`                    |
| Test files                         | `test_<module>.py` and `<surface>.spec.ts`                                 | `test_contrast.py`                          |
| Test functions                     | Behaviour sentences with underscores                                       | `test_black_on_white_is_21`                 |
| Rule identifiers                   | Prefix and three digits                                                    | `TH-007`                                    |
| Branches                           | `type/short-description`                                                   | `fix/dark-focus-ring`                       |
| Commits                            | Conventional Commits type and scope                                        | `feat(generate): emit light and dark modes` |
| Release tags                       | `v` plus a Semantic Versioning number                                      | `v1.2.0`                                    |

| ID     | Priority | Rule                                                                                                                       | Rationale                                                         | Enforcement        |
| ------ | -------- | -------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- | ------------------ |
| NC-001 | Must     | Python names follow PEP 8 and the table above.                                                                             | PEP 8 is the community standard (R30).                            | ruff E and N rules |
| NC-002 | Must     | Names describe purpose and not type, and abbreviations are limited to those in the glossary of the technical requirements. | Readable names reduce comments.                                   | Review             |
| NC-003 | Must     | Theme variable keys equal the Home Assistant names exactly and are never renamed in token files.                           | Renamed keys break the one-to-one audit with the frontend source. | Validator          |
| NC-004 | Should   | Boolean names read as questions such as `is_dark`.                                                                         | Question names read naturally in conditions.                      | Review             |

### Comment and Documentation Standards

| ID     | Priority | Rule                                                                                                                         | Rationale                                       | Enforcement                     |
| ------ | -------- | ---------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------- | ------------------------------- |
| DC-001 | Must     | Every public Python module, class and function has a docstring whose first line is a summary sentence ending in a full stop. | PEP 257 defines docstring form (R31).           | ruff D rules for the public API |
| DC-002 | Must     | Comments explain why and never restate what, and each cites a requirement or source when a rule drives the code.             | Why-comments survive refactors.                 | Review                          |
| DC-003 | Must     | A source-derived constant, such as the contrast formula constants, cites its source in a comment.                            | Readers can verify the value.                   | Review                          |
| DC-004 | Must     | Each rule identifier used in code or tests appears in a comment or test name near the code that enforces it.                 | Traceability to requirements (TR-TST-01).       | Traceability script             |
| DC-005 | Should   | Architecture and design decisions are recorded as short decision records in `docs` and referenced from pull requests.        | Decisions outlive the people who made them.     | Review                          |
| DC-006 | Must     | The README states installation, supported Home Assistant versions, the coverage table and the accessibility statement.       | Users need these before installing (TR-DOC-01). | Release checklist               |

The sample for DC-001 and DC-003 shows a docstring and a source citation.

```python
def contrast_ratio(lighter: float, darker: float) -> float:
    """Return the WCAG 2.2 contrast ratio of two relative luminances.

    The formula and the 0.05 offset come from the WCAG 2.2 definition of
    contrast ratio.
    """
    return (lighter + 0.05) / (darker + 0.05)
```

### Performance Standards

| ID     | Target                                                                                                   | Unit     | Measurement method                          | Requirement      |
| ------ | -------------------------------------------------------------------------------------------------------- | -------- | ------------------------------------------- | ---------------- |
| PF-001 | The theme file is at most 256 KiB and one theme definition at most 64 KiB.                               | KiB      | Validator size check                        | TR-PRF-01        |
| PF-002 | The applied theme causes zero requests to hosts other than the Home Assistant origin.                    | requests | Playwright request log                      | TR-PRF-02        |
| PF-003 | A theme or mode switch completes within 1 second with no layout shift.                                   | seconds  | Playwright timing and screenshot comparison | TR-PRF-03        |
| PF-004 | Pull request verification completes within 20 minutes.                                                   | minutes  | CI duration metric                          | TR-PRF-05        |
| PF-005 | Page load with the theme regresses by at most 5 percent against the default theme on the same container. | percent  | Playwright navigation timing                | TR-PRF-04        |
| PF-006 | Generation of the theme file completes within 2 seconds on a CI runner.                                  | seconds  | Benchmark in pytest                         | Assumption A-C05 |

| ID     | Priority | Rule                                                                                                                                        | Rationale                                                           | Enforcement       |
| ------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- | ----------------- |
| PF-007 | Must     | Optimisation follows a measurement and the measurement is attached to the pull request.                                                     | Unmeasured optimisation adds complexity without proof.              | Review            |
| PF-008 | Should   | Large blurs, filters and animated gradients are avoided and any use of `filter` or `backdrop-filter` values is justified in the token file. | These effects cost rendering time on low-power devices (TR-PRF-04). | Validator warning |
| PF-009 | Should   | Inline images are used only where a variable requires one and each is at most 16 KiB.                                                       | Inline images inflate the file (TR-VAL-02).                         | Validator         |

The sample for PF-001 shows the size check and the sample for PF-006 shows a measurement.

```python
MAX_FILE_BYTES = 256 * 1024


def check_size(text: str) -> None:
    """Raise when the theme file is larger than the budget."""
    size = len(text.encode("utf-8"))
    if size > MAX_FILE_BYTES:
        raise ValueError(f"theme file is {size} bytes, budget is {MAX_FILE_BYTES}")
```

```python
import time
from collections.abc import Callable


def measure_seconds(func: Callable[[], object], repeat: int = 5) -> float:
    """Return the best wall-clock time of `repeat` runs of `func`."""
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        func()
        best = min(best, time.perf_counter() - start)
    return best
```

The sample for PF-002 shows the request log check in the render harness.

```typescript
import { expect, test } from "@playwright/test";

test("themed dashboard makes no external requests", async ({
  page,
  baseURL,
}) => {
  const origin = new URL(baseURL ?? "http://localhost:8123").origin;
  const external: string[] = [];
  page.on("request", (request) => {
    const url = new URL(request.url());
    const local =
      url.origin === origin || ["data:", "blob:"].includes(url.protocol);
    if (!local) external.push(request.url());
  });
  await page.goto("/lovelace/0");
  await page.waitForLoadState("networkidle");
  expect(external).toEqual([]);
});
```

## Quality Assurance Measures

Quality is ensured by automated gates that run in the editor, in pre-commit hooks and in CI, and by human review. The test levels are unit, property, integration against `check_config`, selection tests, and end-to-end rendering with accessibility scans, with coverage of 90 percent of generator and validator lines and branches and a pass rate of 100 percent for required checks (TR-TST-01).

### Software Design Principles

| ID     | Priority | Principle and implementation rule                                                                                          | Rationale                                         | Enforcement  |
| ------ | -------- | -------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------- | ------------ |
| SD-001 | Must     | Single responsibility means a module has one reason to change, such as emission, validation or contrast, and not a mix.    | Narrow modules are easy to test.                  | Review       |
| SD-002 | Should   | Open and closed means new validator rules are added by registering a rule object and not by editing a central conditional. | Registration avoids edits to tested code.         | Review       |
| SD-003 | Should   | Dependency inversion means higher layers depend on small protocols and receive implementations as arguments.               | Injection makes the layers testable in isolation. | mypy, review |
| SD-004 | Should   | Composition is preferred over inheritance and inheritance is limited to the exception hierarchy.                           | Deep hierarchies hide behaviour.                  | Review       |
| SD-005 | Must     | Keep it simple and avoid duplication means a second copy of a value or logic is replaced by a reference before merge.      | Duplicates drift apart (CD-001).                  | Review       |

The sample for SD-002 and SD-003 shows validator rules registered through a protocol.

```python
from collections.abc import Callable, Iterable

Rule = Callable[[str, str], list[str]]


def run_rules(rules: Iterable[Rule], key: str, value: str) -> list[str]:
    """Run every registered rule and collect all violations."""
    return [problem for rule in rules for problem in rule(key, value)]
```

### Code Quality Enforcement

The enforcement pipeline has four stages. Editor checks run ruff, mypy and yamllint on save, pre-commit hooks run the same checks plus secret scanning on staged files, CI runs the full gate set on every pull request, and branch protection blocks merge until the gates pass and a reviewer approves.

| ID     | Priority | Rule                                                                                                                                 | Rationale                                                     | Enforcement        |
| ------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------- | ------------------ |
| QE-001 | Must     | The default branch is protected, requires the status checks and blocks force pushes (D24).                                           | Protection keeps unreviewed code out of releases (TR-SEC-04). | Repository ruleset |
| QE-002 | Must     | A failing required check blocks merge and is never bypassed by an administrator without a recorded reason.                           | Gates are worthless if bypassed.                              | Ruleset            |
| QE-003 | Must     | CI uses the same commands as the local pipeline (TR-ARC-03).                                                                         | Identical commands give identical results.                    | Review             |
| QE-004 | Must     | Workflows declare minimum `permissions`, pin actions by full commit SHA and never use `pull_request_target` with untrusted checkout. | Hardened workflows resist injection (TR-SEC-02, TR-SEC-03).   | actionlint, zizmor |
| QE-005 | Must     | Coverage of at least 90 percent for generator and validator code is required to merge.                                               | Untested rules rot.                                           | pytest-cov gate    |
| QE-006 | Should   | Dependency and licence changes run a dependency review step on the pull request.                                                     | New dependencies are a supply chain risk (TR-DEP-01).         | CI                 |

The sample shows the main pull request gate with read-only permissions and a SHA-pinned action; the SHA is a placeholder to be replaced by the resolved commit of the pinned release.

```yaml
name: verify
on:
  pull_request:
permissions:
  contents: read
jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      # Replace the placeholder with the full commit SHA of the release in the comment.
      - uses: actions/checkout@0000000000000000000000000000000000000000 # v7.0.1
        with:
          persist-credentials: false
      - run: uv sync --frozen
      - run: uv run ruff check . && uv run ruff format --check . && uv run mypy src
      - run: uv run pytest
```

### Linting Standards

| ID     | Priority | Rule                                                                                              | Rationale                                       | Enforcement         |
| ------ | -------- | ------------------------------------------------------------------------------------------------- | ----------------------------------------------- | ------------------- |
| LT-001 | Must     | Python is linted with ruff 0.17.6 using the rule set in the sample of Key Frameworks & Libraries. | One rule set keeps results the same everywhere. | CI                  |
| LT-002 | Must     | YAML is linted with yamllint 1.38.0 using the repository `.yamllint` file.                        | Style errors in YAML cause silent failures.     | CI                  |
| LT-003 | Must     | Warnings are errors in CI and a suppression comment names the rule and a reason.                  | Unexplained suppressions hide defects.          | ruff PGH004, review |
| LT-004 | Must     | Markdown is linted with markdownlint-cli2 and workflows with actionlint and zizmor.               | Documentation and workflows are code.           | CI                  |
| LT-005 | Should   | New rules are added through a pull request that fixes all existing findings first.                | Rules with open findings are ignored.           | Review              |

The sample shows the yamllint configuration; key ordering is off because theme variables are grouped by surface and not alphabetically, and quotes are allowed anywhere because the emitter quotes only where needed while hand-written files quote every string.

```yaml
---
extends: default
yaml-files:
  - "*.yaml"
  - "*.yml"
  - ".yamllint"
rules:
  line-length:
    max: 120
    level: warning
    allow-non-breakable-words: true
  indentation:
    spaces: 2
    indent-sequences: true
  quoted-strings:
    quote-type: any
    required: false
  truthy:
    allowed-values: ["true", "false"]
  key-ordering: disable
  document-start: disable
```

### Formatting Standards

| ID     | Priority | Rule                                                                                                          | Rationale                                                   | Enforcement               |
| ------ | -------- | ------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- | ------------------------- |
| FM-001 | Must     | Python is formatted with `ruff format` at a line length of 100 and imports are ordered by the ruff `I` rules. | One formatter ends style debates.                           | pre-commit, CI            |
| FM-002 | Must     | TypeScript, JSON and Markdown are formatted with Prettier 3.10.2 with `proseWrap` set to `preserve`.          | One formatter for non-Python files.                         | pre-commit, CI            |
| FM-003 | Must     | Generated theme files are excluded from Prettier and formatted only by the emitter.                           | Prettier can reorder quoting and conflict with the emitter. | `.prettierignore`         |
| FM-004 | Must     | Files use UTF-8, Unix line endings, a final newline and no trailing spaces.                                   | Stable bytes give stable diffs (TR-ARC-02).                 | `.editorconfig`, yamllint |

The sample shows the Prettier configuration and the ignore file that keeps generated themes out of its scope.

```json
{
  "proseWrap": "preserve",
  "singleQuote": false
}
```

```text
# .prettierignore
themes/*.yaml
```

### Type-Checking Standards

| ID     | Priority | Rule                                                                                                      | Rationale                                                  | Enforcement                                  |
| ------ | -------- | --------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------- | -------------------------------------------- |
| TC-001 | Must     | mypy 2.4.1 runs in strict mode on `src` and `tests`.                                                      | Strict mode catches missing annotations and untyped calls. | CI                                           |
| TC-002 | Must     | Public functions annotate all parameters and return values and avoid `Any` unless a comment explains why. | Annotations document contracts.                            | mypy `disallow_any_explicit` where practical |
| TC-003 | Must     | Optional values are narrowed with explicit checks before use and `# type: ignore` names the error code.   | Hidden `None` values cause runtime errors.                 | mypy `ignore-without-code`                   |
| TC-004 | Must     | TypeScript runs with `strict` enabled and the compiler reports no errors.                                 | The harness code needs the same safety.                    | `tsc --noEmit` in CI                         |
| TC-005 | Should   | Data read from YAML is validated into typed structures at the boundary before it is used.                 | Untyped data should not travel inward.                     | Review, tests                                |

The sample shows the strict style: typed boundary, explicit narrowing and no implicit `Any`.

```python
from typing import TypedDict


class Surface(TypedDict):
    id: str
    variables: list[str]


def parse_surface(raw: object) -> Surface:
    """Validate one manifest entry read from YAML."""
    if not isinstance(raw, dict):
        raise TypeError("surface entry must be a mapping")
    surface_id, variables = raw.get("id"), raw.get("variables")
    if not isinstance(surface_id, str) or not isinstance(variables, list):
        raise TypeError("surface entry needs id and variables")
    return {"id": surface_id, "variables": [str(name) for name in variables]}
```

### Code Review Standards

| ID     | Priority | Rule                                                                                                                                        | Rationale                                             | Enforcement      |
| ------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------- | ---------------- |
| CR-001 | Must     | Every change is merged through a pull request that the maintainer reviewed (D24).                                                           | A review of the full diff finds defects.              | Ruleset          |
| CR-002 | Should   | A pull request changes at most 400 lines of non-generated code.                                                                             | Small changes receive better reviews.                 | Review           |
| CR-003 | Must     | A reviewer responds within 3 working days and a change that waits longer is escalated.                                                      | Slow reviews stall the project.                       | Maintainer rota  |
| CR-004 | Must     | Changes to workflows, validator rules, the value allow-list, dependencies or release steps need review by a maintainer named in CODEOWNERS. | These changes alter the security posture (TR-SEC-02). | CODEOWNERS       |
| CR-005 | Must     | Reviews are specific, respectful and explain the reason for each requested change.                                                          | Constructive review keeps contributors engaged.       | Review           |
| CR-006 | Must     | Generated theme file diffs are reviewed for added variables, removed variables and changed colours against the coverage manifest.           | The generated file is what users install.             | Review checklist |

The review checklist below is flat and each item is a single check.

- The change maps to a requirement or rule identifier named in the pull request.
- The pull request adds or updates tests for every changed rule.
- No variable in the generated diff is missing from the coverage manifest.
- No variable that Home Assistant lists as having no effect is added.
- Contrast results for every changed colour pair meet the thresholds in the Compliance Standards.
- No remote URL, remote font or script appears in any value.
- Workflow changes keep permissions minimal and actions pinned by commit SHA.
- New dependencies have an approved licence, a pinned hash and a stated reason.
- Documentation and the changelog are updated for user-visible changes.

## Security Standards

The project processes no personal data and holds no runtime secrets, so the security rules protect the integrity of the published theme, the privacy of its users and the build pipeline. Rules map to the technical requirements TR-SEC-01 to TR-SEC-04, TR-VAL-01 to TR-VAL-06, TR-DAT-01 to TR-DAT-03 and TR-DEP-01 to TR-DEP-03, to OWASP ASVS 5.0.0 chapters V1 Encoding and Sanitization, V2 Validation, V3 Web Frontend Security, V5 File Handling, V13 Configuration, V15 Secure Coding and V16 Logging and Error Handling, to the OWASP Top 10 2025 and to the CWE Top 25 2025 classes CWE-22, CWE-78, CWE-79 and CWE-94.

| ID      | Priority | Rule                                                                                                                                                                                                                              | Rationale                                                              | Enforcement             |
| ------- | -------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- | ----------------------- |
| SEC-001 | Must     | All inputs are validated against an allow-list for type, length and syntax before use, and rejected values stop the run.                                                                                                          | Allow-lists block injection (ASVS V2, TR-VAL-01).                      | Validator, tests        |
| SEC-002 | Must     | YAML is read only with `yaml.safe_load` and written only with `yaml.safe_dump`, and `yaml.load`, `full_load` and `unsafe_load` are never used.                                                                                    | Unsafe loaders can construct arbitrary objects (CWE-94).               | ruff S506               |
| SEC-003 | Must     | The code never calls `eval`, `exec`, `pickle` or dynamic imports on data from files or the network.                                                                                                                               | These execute attacker-chosen code (CWE-94).                           | ruff S102, S301, S307   |
| SEC-004 | Must     | Values are emitted only through the YAML emitter and documentation is escaped for its output context.                                                                                                                             | Context-specific encoding prevents injection (ASVS V1, TR-VAL-05).     | Tests, review           |
| SEC-005 | Must     | Jinja2 is configured with `StrictUndefined` and only project-owned templates are rendered.                                                                                                                                        | Untrusted templates can execute code.                                  | Review                  |
| SEC-006 | Must     | Paths are resolved and checked against a root before any read or write.                                                                                                                                                           | Path traversal is CWE-22 (ASVS V5).                                    | Tests, review           |
| SEC-007 | Must     | Subprocesses are started with an argument list, `shell=False`, a timeout and an executable located with `shutil.which`.                                                                                                           | Shell strings allow command injection (CWE-78).                        | ruff S602 and S603      |
| SEC-008 | Must     | Secrets are read from the environment or the CI secret store and never stored in the repository, logs or fixtures.                                                                                                                | Committed secrets are published (TR-DAT-03, ASVS V13).                 | Secret scanning, review |
| SEC-009 | Must     | The theme never contains a remote `url()`, remote font, script or `@import`.                                                                                                                                                      | Remote resources leak user requests and are a supply risk (TR-VAL-02). | Validator, PF-002 test  |
| SEC-010 | Must     | Logging uses lazy formatting, never records tokens or full environment dumps and writes errors with file and rule only.                                                                                                           | Logs are public in CI (ASVS V16, TR-ERR-01).                           | Review, tests           |
| SEC-011 | Must     | Exceptional conditions are handled explicitly and the pipeline stops on an unhandled one.                                                                                                                                         | Mishandled exceptions are Top 10 2025 A10.                             | ruff BLE001, tests      |
| SEC-012 | Must     | Dependencies are pinned by version and hash, reviewed before addition and updated through reviewed automated pull requests.                                                                                                       | Supply chain failures are Top 10 2025 A03 (TR-DEP-01).                 | uv lock, Dependabot     |
| SEC-013 | Must     | Release artefacts are built in CI from a protected tag and attested, and the checksum is published.                                                                                                                               | Provenance lets users verify the build (TR-REL-01, TR-REL-02).         | Release workflow        |
| SEC-014 | Must     | Security tests include fuzzing of the value grammar and a broken-theme fixture for each rule.                                                                                                                                     | Negative tests prove rules fail (TR-TST-04).                           | pytest, hypothesis      |
| SEC-015 | Should   | No third-party code runs in the user's Home Assistant, so card-mod and similar are not part of the deliverable. The theme file itself never depends on `extra_module_url`; the integration's own scripts (D13, D17) are separate. | Pure YAML has no code execution surface (TR-ARC-01).                   | Validator               |

The sample for SEC-002 shows the safe and unsafe YAML loaders.

```python
import yaml


def parse(text: str) -> object:
    """Parse YAML without constructing arbitrary objects."""
    return yaml.safe_load(text)
```

```python
# Non-compliant: yaml.load can construct arbitrary Python objects.
import yaml


def parse(text):
    return yaml.load(text, Loader=yaml.Loader)
```

The sample for SEC-007 shows a subprocess started without a shell.

```python
import shutil
import subprocess


def run_yamllint(path: str) -> None:
    """Run yamllint on one file and raise when it reports an error."""
    exe = shutil.which("yamllint")
    if exe is None:
        raise RuntimeError("yamllint is not installed")
    subprocess.run([exe, "--strict", path], check=True, timeout=60)  # noqa: S603
```

```python
# Non-compliant: a shell string built from input allows command injection.
import subprocess


def run_yamllint(path):
    subprocess.run(f"yamllint {path}", shell=True)
```

The sample for SEC-008 and SEC-010 shows a secret read from the environment and a log line that does not expose it.

```python
import logging
import os

log = logging.getLogger(__name__)


def release_token() -> str:
    """Return the release token from the environment."""
    token = os.environ.get("RELEASE_TOKEN")
    if not token:
        raise RuntimeError("RELEASE_TOKEN is not set")
    log.info("release token loaded (%d characters)", len(token))
    return token
```

```python
# Non-compliant: a literal secret and a log line that prints it.
TOKEN = "example-token-value"
print(f"using token {TOKEN}")
```

The sample for SEC-014 shows a property test that no value with forbidden syntax passes the validator.

```python
from hypothesis import given
from hypothesis import strategies as st

from hatheme.values import check_value


@given(st.text(max_size=40), st.sampled_from([";", "{", "}", "\n", "@import"]))
def test_forbidden_syntax_is_rejected(prefix: str, bad: str) -> None:
    assert check_value("primary-color", prefix + bad)
```

The sample for CWE-79 prevention in generated documentation shows escaping of table cell text.

```python
def escape_cell(text: str) -> str:
    """Escape a value for a Markdown table cell."""
    return text.replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ")
```

## Compliance Standards

This section is not legal advice and the legal rows need legal review before release. The coding practices below satisfy the obligations that apply to a free, open-source, static theme.

| Framework or regulation                    | Brief description                                                       | Coding practices that satisfy it                                                                                                                  | Evidence a reviewer checks                            |
| ------------------------------------------ | ----------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------- |
| WCAG 2.2 Level AA                          | W3C accessibility criteria 1.4.1, 1.4.3, 1.4.11 and 2.4.11              | Contrast gate with ratios 4.5 for text, 3 for large text and 3 for UI parts; state colours not by hue alone; axe scans (TR-A11Y-01 to TR-A11Y-04) | Contrast table and axe report attached to the release |
| WCAG 2.2 Level AAA options                 | 1.4.6 at 7 and 4.5, and 2.4.13 focus appearance                         | Separate high-contrast theme in the same file (TR-A11Y-05)                                                                                        | Contrast table for that theme                         |
| EN 301 549 and European Accessibility Act  | European accessibility standard and directive for products and services | Meeting WCAG 2.2 AA covers the web-content part; scope for a free community theme is not established                                              | README accessibility statement and legal review       |
| GDPR                                       | EU personal data regulation                                             | No personal data processed, no telemetry and no third-party requests (TR-PRV-01, PF-002)                                                          | Request log and README statement                      |
| OSI-approved licence and HACS rules        | Open-source licence detected by GitHub and the HACS theme layout        | One theme file under `themes/`, valid `hacs.json`, licence file and passing HACS action (TR-INT-01, TR-INT-02)                                    | HACS action result                                    |
| Apache-2.0 for the Home Assistant frontend | Licence of the frontend whose variable names are used                   | Names are used descriptively and no frontend code is copied                                                                                       | Review of diffs                                       |
| NIST SP 800-218 SSDF v1.1                  | Secure software development practices                                   | Reviewed changes, tested code, pinned dependencies, protected releases                                                                            | Ruleset and CI results                                |
| SLSA v1.2 Build track                      | Build provenance levels                                                 | Attested release built in CI (SEC-013)                                                                                                            | Attestation verified with `gh attestation verify`     |
| OWASP ASVS 5.0.0                           | Verifiable security requirements                                        | SEC rules above map to chapters V1, V2, V3, V5, V13, V15 and V16                                                                                  | Review checklist                                      |
| EU Cyber Resilience Act                    | Obligations for products with digital elements from 11 December 2027    | A free hobby theme is likely outside scope, but commercial use would change this                                                                  | Legal review (Assumption A-C06)                       |

> Assumption A-C06: The scope statements for the EU Cyber Resilience Act and the European Accessibility Act could not be confirmed on the primary legal text, and the EN 301 549 version 4.1.1 report comes from a secondary source.

## Style and Tone Standards

| ID     | Priority | Rule                                                                                                                                                    | Rationale                                                           | Enforcement          |
| ------ | -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- | -------------------- |
| ST-001 | Must     | Requirement keywords carry their RFC 2119 meaning only when written in capitals as RFC 8174 states, and rule tables use the words Must, Should and May. | One meaning for each keyword avoids disputes (R26).                 | Review               |
| ST-002 | Must     | Documents use plain present tense, active voice and second person for instructions, and define each acronym at first use.                               | Clear prose is read correctly (R33).                                | markdownlint, review |
| ST-003 | Must     | Terminology matches the technical requirements, such as token, surface, mode, generator and validator, and one term is used for one concept.            | Consistent terms prevent confusion.                                 | Review               |
| ST-004 | Must     | Commit messages follow Conventional Commits 1.0.0 with an imperative subject of at most 72 characters.                                                  | Structured commits drive the changelog (R27).                       | commit-msg hook      |
| ST-005 | Must     | Releases follow Semantic Versioning 2.0.0 and the changelog follows Keep a Changelog 1.1.0.                                                             | Users read versions and changes the same way everywhere (R28, R29). | Release checklist    |
| ST-006 | Must     | Pull request descriptions state the purpose, the requirement identifiers, the tests run and any assumption.                                             | Reviewers need context.                                             | PR template          |
| ST-007 | Should   | Code comments and documents are professional, free of jokes at others' expense and welcoming to new contributors.                                       | A respectful tone sustains the project.                             | Review               |
| ST-008 | Must     | Markdown uses one paragraph per line, hyphen bullets, tables with a header row and fenced code with a language tag.                                     | Consistent formatting gives clean diffs.                            | markdownlint         |

The sample shows a Conventional Commits message and a changelog entry.

```text
fix(generate): quote numeric-looking values in theme output

Refs TR-GEN-02
```

```markdown
## [1.2.0] - 2026-12-20

### Added

- High-contrast theme variant meeting WCAG 2.2 AAA contrast.

### Fixed

- Dark mode focus ring now reaches 3:1 contrast on form surfaces.
```

## References and Sources

Each entry lists title, publisher, year and URL, and every standard relied on appears here. The URLs were accessed on 2026-12-08.

**Home Assistant sources**

- R01 Frontend integration, defining themes, Home Assistant, 2026, https://www.home-assistant.io/integrations/frontend/
- R02 frontend.set_theme action, Home Assistant, 2026, https://www.home-assistant.io/actions/frontend.set_theme/
- R03 frontend.reload_themes action source, Home Assistant, 2026, https://github.com/home-assistant/home-assistant.io/blob/current/source/_actions/frontend.reload_themes.markdown
- R04 Frontend repository directory src/resources/theme, Home Assistant, 2026, https://github.com/home-assistant/frontend/tree/dev/src/resources/theme
- R05 apply_themes_on_element.ts, Home Assistant, 2026, https://raw.githubusercontent.com/home-assistant/frontend/dev/src/common/dom/apply_themes_on_element.ts
- R06 themes-mixin.ts, Home Assistant, 2026, https://raw.githubusercontent.com/home-assistant/frontend/dev/src/state/themes-mixin.ts
- R07 palette.ts, Home Assistant, 2026, https://raw.githubusercontent.com/home-assistant/frontend/dev/src/common/color/palette.ts
- R08 color.globals.ts, Home Assistant, 2026, https://raw.githubusercontent.com/home-assistant/frontend/dev/src/resources/theme/color/color.globals.ts
- R09 semantic.globals.ts, Home Assistant, 2026, https://raw.githubusercontent.com/home-assistant/frontend/dev/src/resources/theme/color/semantic.globals.ts
- R10 Frontend development, Home Assistant contributors, 2026, https://contributors.home-assistant.io/frontend/development/
- R11 Frontend component updates 2026.11 and 2026.12, Home Assistant contributors, 2026, https://contributors.home-assistant.io/blog/2026/10/28/frontend-component-updates-2026.11/ and https://contributors.home-assistant.io/blog/2026/11/25/frontend-component-updates-2026.12/
- R12 YAML style guide, Home Assistant contributors, 2026, https://contributors.home-assistant.io/writing/reference/yaml/
- R13 Release 2026.12, Home Assistant, 2026, https://www.home-assistant.io/blog/2026/12/02/release-202612/
- R14 Home Assistant Core pyproject.toml, Home Assistant, 2026, https://raw.githubusercontent.com/home-assistant/core/dev/pyproject.toml
- R15 Frontend source snapshot audit of surface variables, Home Assistant frontend dev branch, 2026, https://github.com/home-assistant/frontend/tree/dev/src
- R16 ha-card.ts, Home Assistant, 2026, https://github.com/home-assistant/frontend/blob/dev/src/components/ha-card.ts
- R17 HACS theme publishing and action, HACS, 2026, https://www.hacs.xyz/docs/publish/theme/ and https://www.hacs.xyz/docs/publish/action/
- R18 Community themes template, Home Assistant Community Themes, 2026, https://github.com/home-assistant-community-themes/template

**Standards**

- R19 WCAG 2.2, W3C, 2024, https://www.w3.org/TR/WCAG22/
- R20 OWASP ASVS 5.0.0, OWASP, 2025, https://asvs.owasp.org/
- R21 OWASP Top 10 2025, OWASP, 2025, https://top10.owasp.org/2025
- R22 CWE Top 25 2025, MITRE, 2025, https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html
- R23 OWASP Input Validation Cheat Sheet, OWASP, 2026, https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html
- R24 NIST SP 800-218 SSDF v1.1, NIST, 2022, https://csrc.nist.gov/pubs/sp/800/218/final
- R25 SLSA specification v1.2, OpenSSF, 2025, https://slsa.dev/spec/
- R26 RFC 8174 Ambiguity of Uppercase vs Lowercase in RFC 2119 Key Words, IETF, 2017, https://www.rfc-editor.org/info/rfc8174
- R27 Conventional Commits 1.0.0, Conventional Commits, 2019, https://www.conventionalcommits.org/en/v1.0.0/
- R28 Semantic Versioning 2.0.0, semver.org, 2013, https://semver.org/
- R29 Keep a Changelog 1.1.0, keepachangelog.com, 2019, https://keepachangelog.com/en/1.1.0/
- R30 PEP 8 Style Guide for Python Code, Python Software Foundation, 2001, https://peps.python.org/pep-0008/
- R31 PEP 257 Docstring Conventions, Python Software Foundation, 2001, https://peps.python.org/pep-0257/
- R32 CSS Color Module Level 4, W3C, 2026, https://www.w3.org/TR/css-color-4/
- R33 Google developer documentation style guide, Google, 2026, https://developers.google.com/style

**Tools and platform documentation**

- R34 Python subprocess security considerations, Python Software Foundation, 2026, https://docs.python.org/3/library/subprocess.html
- R35 Python pathlib, Python Software Foundation, 2026, https://docs.python.org/3/library/pathlib.html
- R36 Playwright visual comparisons, Microsoft, 2026, https://playwright.dev/docs/test-snapshots
- R37 Playwright accessibility testing, Microsoft, 2026, https://playwright.dev/docs/accessibility-testing
- R38 Node.js release index, OpenJS Foundation, 2026, https://nodejs.org/dist/index.json
- R39 Security hardening for GitHub Actions, GitHub, 2026, https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions
- R40 OpenSSF Scorecard, OpenSSF, 2026, https://github.com/ossf/scorecard
- R41 Artifact attestations, GitHub, 2026, https://docs.github.com/en/actions/security-for-github-actions/using-artifact-attestations/using-artifact-attestations-to-establish-provenance-for-builds
- R42 Dependabot options reference, GitHub, 2026, https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference
- R43 PyYAML, Python Package Index, 2026, https://pypi.org/project/PyYAML/
- R44 Jinja2, Python Package Index, 2025, https://pypi.org/project/Jinja2/
- R45 ruff, Python Package Index, 2026, https://pypi.org/project/ruff/
- R46 mypy, Python Package Index, 2026, https://pypi.org/project/mypy/
- R47 yamllint, Python Package Index, 2026, https://pypi.org/project/yamllint/
- R48 pytest, Python Package Index, 2026, https://pypi.org/project/pytest/
- R49 hypothesis, Python Package Index, 2026, https://pypi.org/project/hypothesis/
- R50 uv, Python Package Index, 2026, https://pypi.org/project/uv/
- R51 Playwright Test and axe-core for Playwright, npm, 2026, https://www.npmjs.com/package/@playwright/test and https://www.npmjs.com/package/@axe-core/playwright
- R52 actionlint, zizmor, actions/attest and OpenSSF Scorecard action release pages, GitHub, 2026, https://github.com/rhysd/actionlint/releases and https://pypi.org/project/zizmor/ and https://github.com/actions/attest/releases and https://github.com/ossf/scorecard-action/releases

The references are reviewed at each monthly Home Assistant release and at the quarterly maintenance review, and an entry is updated or replaced when a source changes edition or is superseded.

> Assumption A-C05: The 2-second generation budget in PF-006 is a project target set before the first measurement and is revised after it.

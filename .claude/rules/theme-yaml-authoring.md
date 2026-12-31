---
paths:
  - "custom_components/*/themes/**/*.yaml"
  - "docs/samples/**/*.yaml"
---

# Theme YAML Authoring Rules

The keywords MUST, MUST NOT, SHOULD and MAY follow BCP 14 (RFC 2119 and RFC 8174) and carry that meaning only in uppercase.

## Scope

- These rules apply to every Home Assistant theme file and token file, and they are independent of how the theme is packaged.

## Structure

- A theme file MUST contain only theme names mapped to variable maps and MUST load through !include_dir_merge_named.
- Variable keys MUST be lowercase kebab-case, MUST equal the Home Assistant names exactly and MUST NOT start with the -- prefix.
- Every theme value MUST be a string and every hex colour MUST be quoted.
- Every theme MUST define both modes.light and modes.dark, and dark mode MUST define every colour that light mode defines.
- Mode-independent values MUST sit at the top level and mode values under modes.
- A theme name MUST be unique, ASCII and at most 32 characters.
- Every design value MUST be defined once per theme and mode and referenced elsewhere by role.

## Variables

- A theme MUST define either no ha-color-primary key or the complete scale 05, 10, 20, 30, 40, 50, 60, 70, 80, 90 and 95.
- Tinting colours MUST be hex values or MUST have an explicit rgb twin.
- State colours MUST use only the four documented lookup patterns of state-domain-device_class-state, state-domain-state, state-domain-active or inactive and state-active or inactive.
- A theme MUST set app-theme-color in each mode.
- A theme MUST set both the legacy variables and the semantic ha-color tokens.
- Sizes, radii, spacing, fonts and shadows MUST use the ha layout tokens and MUST NOT use component-internal names.
- A theme MUST NOT emit a variable that Home Assistant lists as having no effect, including the mdc-typography variables and the removed switch-checked variables.
- A theme MUST NOT override animation duration variables in a way that removes the reduced-motion collapse.
- Every variable the theme defines MUST appear in the coverage manifest with a surface, a mode and a test.

## Value Safety

- A theme value MUST NOT contain a remote url, a remote font, a script, an @import, expression(, javascript:, a semicolon, a brace or a newline.
- Inline images MUST be percent-encoded data:image/svg+xml values of at most 16 KiB.
- A theme MUST NOT depend on extra_module_url, card-mod or other custom frontend code. The integration's own scripts (D13, D17 and D19) are the only exception and are not part of a theme.
- The theme file MUST be at most 256 KiB and one theme definition MUST be at most 64 KiB.
- Hand-written YAML MUST use 2-space indentation, lowercase true and false and no unquoted yes, no, on, off, y, n, null or tilde.

## Enforcement

- Validator rules TR-VAL-01 to TR-VAL-06, yamllint and the HACS validation in CI enforce this file, and it only explains the intent.

## Sources

- theme.coding.instructions.md, sections Theme authoring rules TH-001 to TH-020, Security Standards SEC-009 and Coding Standards CS-014 and CS-015.
- theme.technical.requirements.instructions.md, requirements TR-GEN-01 to TR-GEN-05, TR-VAL-01 to TR-VAL-05 and TR-PRF-01.
- Home Assistant frontend integration documentation, themes and modes.

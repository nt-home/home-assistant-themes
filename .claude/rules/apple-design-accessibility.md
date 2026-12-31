---
paths:
  - "custom_components/*/themes/**/*.yaml"
  - "docs/samples/**/*.yaml"
---

# Apple Design Accessibility Rules

The keywords MUST, MUST NOT, SHOULD and MAY follow BCP 14 (RFC 2119 and RFC 8174) and carry that meaning only in uppercase.

## Scope

- A recorded deviation D-D01 to D-D16 of the Apple Design instructions overrides the rule it names.
- These rules apply to contrast, target size, focus, zoom and state signalling in the Apple Design theme and in its high-contrast theme.

## Contrast

- Every declared text and background pair MUST reach 4.5:1, and 3:1 for large text, in light, dark and high-contrast modes.
- The resting outline of fields in the everyday theme MAY stay below 3:1 as deviation D-D16 states.
- Every other glyph, control boundary, focus indicator, slider track and chart series MUST reach 3:1 against adjacent colours.
- A glyph that carries meaning alone MUST use its state ink and reach 3:1 against its surface.
- The contrast checker MUST list every pair it tests.

## High-Contrast Theme

- The high-contrast theme MUST be a separate named theme in the same theme file.
- The high-contrast theme MUST start from Apple's increased-contrast colours.
- The high-contrast theme SHOULD reach 7:1 for text and MUST reach 4.5:1 for boundaries.
- The high-contrast theme MUST set separators to the control-boundary colour and MUST restore a 1 px card border in that colour.
- The high-contrast theme MUST use solid surfaces throughout.

## Targets, Focus and Zoom

- Every interactive target MUST be at least 44 by 44 px, and smaller glyphs MUST be padded to reach it.
- The focus ring MUST be a 2 px accent outline with a 2 px offset set through ha-color-focus.
- Layouts MUST stay usable at 200 percent text zoom.
- Rows MUST grow and wrap and MUST NOT truncate essential text.

## State Signalling

- Active and inactive states MUST differ by glyph shape or text as well as by hue.
- Rendered history and dashboard views MUST be reviewed for state distinguishability.

## Enforcement

- The contrast checker, the axe scans with the wcag2a and wcag2aa tags and the release checklist enforce this file, and it only explains the intent.

## Sources

- apple-design.instructions.md, sections Accessibility and Colour with AD-016, AD-027, AD-041 to AD-046.
- theme.technical.requirements.instructions.md, requirements TR-A11Y-01 to TR-A11Y-05.
- WCAG 2.2 success criteria 1.4.1, 1.4.3 and 1.4.11.

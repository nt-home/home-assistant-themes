---
paths:
  - "custom_components/*/themes/**/*.yaml"
  - "docs/samples/**/*.yaml"
---

# Apple Liquid Glass Materials Rules

The keywords MUST, MUST NOT, SHOULD and MAY follow BCP 14 (RFC 2119 and RFC 8174) and carry that meaning only in uppercase.

## Scope

- A recorded deviation D-D01 to D-D16 of the Apple Design instructions overrides the rule it names.
- These rules apply to every blur, translucency and glass approximation in the Apple Design theme.

## Where Glass Is Allowed

- Glass approximations MUST be used only on the header, the sidebar, toasts, dialogs, bottom sheets and their scrims.
- Glass MUST NOT be used on cards, tiles, tables or charts, because Apple reserves Liquid Glass for the navigation and control layer above content.
- Card and tile surfaces MUST be solid and ha-card-backdrop-filter MUST NOT be set.
- Dialog and bottom sheet surfaces MUST use the opacity of deviation D-D04 and a blur of at most 24 px as deviation D-D03 states.
- Content MUST extend under the translucent header, and the header MUST NOT add a solid background.

## Values

- Header glass MUST use the translucency and 24 px blur in the Materials table.
- The sidebar MUST use the near-opaque values and no blur stated in the Materials table and deviation D-D01.
- The dialog scrim MUST use the 8 px blur and brightness values in the Materials table.
- A blur radius MUST NOT exceed 24 px.
- Every backdrop-filter or filter value MUST be justified in the token file.
- Glass surfaces SHOULD get a 1 px highlight edge through the border variable, at 40 percent white in light mode and 12 percent white in dark mode.
- The Regular and Clear glass variants SHOULD NOT be mixed in one view and Clear SHOULD NOT be used.

## Legibility

- Text on a translucent surface MUST keep 4.5:1 contrast against the worst-case backdrop, tested on a white page and a black page.
- Glass surfaces MUST resolve to solid card colours in the high-contrast theme, because a theme cannot read the Reduce Transparency setting.

## Enforcement

- The validator warning on filter values, the contrast checker and the render tests enforce this file, and it only explains the intent.

## Sources

- apple-design.instructions.md, section Materials and Liquid Glass with AD-030 to AD-035 and AD-045.
- theme.technical.requirements.instructions.md, requirement TR-PRF-04.

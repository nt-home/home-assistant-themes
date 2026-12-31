---
paths:
  - "custom_components/*/themes/**/*.yaml"
  - "docs/samples/**/*.yaml"
---

# Apple Design Foundations Rules

The keywords MUST, MUST NOT, SHOULD and MAY follow BCP 14 (RFC 2119 and RFC 8174) and carry that meaning only in uppercase.

## Scope

- A recorded deviation D-D01 to D-D16 of the Apple Design instructions overrides the rule it names.
- These rules apply to colour, typography, shape, spacing and motion values of the Apple Design theme, and the exact values live in the Foundations section of the Apple Design instructions.

## Colour

- Page, card and elevated surfaces MUST use the AD-006 values in each mode.
- The accent for links and selection MUST use the AD-007 values in each mode.
- The prominent button fill MUST use the AD-008 values with white text at 4.5:1 or higher.
- Blue text on the dark elevated surface MUST use the AD-009 value.
- Secondary text MUST use the AD-010 values and MUST NOT use Apple's 60 percent label colours.
- Tertiary and quaternary label colours MUST NOT carry information.
- Control boundaries MUST use the AD-012 values.
- Every custom colour MUST define light, dark and high-contrast values, even when it is used in one mode only.
- Tint SHOULD be applied only to the background of the single primary action in a view.
- State glyphs MUST use the ink colour and the icon disc MUST use the same hue at 16 percent opacity.
- Device state ink values MUST match the Device State Colours table.
- Red MUST be reserved for danger and alarm states.
- The chart palette SHOULD start with blue, orange, green, indigo, cyan and pink.

## Typography

- Font families MUST be the system and generic stacks defined in AD-019 and MUST NOT include a remote font.
- No text MUST be smaller than 11 px.
- Font weights MUST be Regular, Medium, Semibold or Bold and MUST NOT be Ultralight, Thin or Light.
- Text sizes MUST use ha-font-size tokens.
- Layout MUST NOT rely on a fixed text height.
- The type scale MUST follow the iOS sizes in the Typography table with 1 pt equal to 1 px.
- Letter spacing SHOULD stay at the browser default.

## Shape and Spacing

- Controls that Apple draws as capsules MUST use var(--ha-border-radius-pill) and MUST NOT use a fixed radius.
- A nested element radius MUST equal the container radius minus the padding between them and MUST be at least 4 px.
- Every radius MUST be a var(--ha-border-radius-*) reference or a pixel value from the Home Assistant scale.
- Card, picture, dialog, input and tooltip radii MUST match the Shape and Radius table.
- Spacing MUST use ha-space tokens in multiples of 4 px, except the 11 px grouping margin that AD-028 allows.

## Motion

- Motion durations MUST be at most 350 ms and MUST animate only opacity, transform and colour.
- The theme MUST NOT add motion of its own and MUST leave animation duration variables to Home Assistant.
- No state change MUST depend on animation alone to be conveyed.
- Any transition the theme specifies MUST use the durations and curves of the Motion table.

## Iconography

- Dashboard guides SHOULD use outline icons for inactive states and filled icons for active states.

## Enforcement

- The theme validator, the contrast checker and the render tests enforce this file, and it only explains the intent.

## Sources

- apple-design.instructions.md, sections Colour, Primary Scale, Device State Colours, Typography, Shape and Radius, Spacing and Layout, Motion and Iconography.

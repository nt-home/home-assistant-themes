---
paths:
  - "custom_components/*/themes/**/*.yaml"
  - "docs/samples/**/*.yaml"
  - "docs/instructions/apple-design.instructions.md"
---

# Apple Home Patterns and Widgets Rules

The keywords MUST, MUST NOT, SHOULD and MAY follow BCP 14 (RFC 2119 and RFC 8174) and carry that meaning only in uppercase.

## Scope

- A recorded deviation D-D01 to D-D16 of the Apple Design instructions overrides the rule it names.
- These rules apply to the Apple Home app patterns, component styling and dashboard card guidance of the Apple Design theme.

## Home App Patterns

- Documentation and samples MUST use the Home app terms home, room, zone, accessory, scene and automation and MUST NOT use service or characteristic.
- Cards MUST have 0 px border width and no box shadow and MUST be separated by surface tone.
- The tile MUST show the accessory name in Subheadline at 15 px Semibold and the state in Footnote at 13 px in the secondary label colour, as deviation D-D05 states.
- Active tiles MUST use an ink glyph on a 16 percent tint disc.
- The theme MUST set no overlay colour on camera pictures.
- An unavailable tile SHOULD use the inactive colour and the text Unavailable.

## Components

- The switch MUST be a 51 by 31 px capsule with a 27 px white thumb, a green checked track and a grey unchecked track.
- The switch boundary MUST be 1 px in the AD-053 colours.
- A switch MUST be used only inside a list row and a toggle button MUST be used elsewhere.
- The slider MUST have a track at least 4 px thick filled in the accent colour up to a white capsule thumb.
- At most one prominent button MUST appear per view, as an accent-filled capsule that keeps the height Home Assistant gives it, as deviation D-D14 states.
- A destructive button MUST use red ink text and MUST NOT be the prominent button.
- Dialogs MUST have a title, an optional message and at most 3 buttons with verb labels.
- Sheet-style dialogs SHOULD show a grabber on narrow screens and MUST use the 28 px radius.
- Segmented controls MUST use a quaternary-fill trough and MAY hold more than 5 segments when Home Assistant sets their number, as deviation D-D13 states.
- List rows MUST be at least 44 px high with 1 px inset separators and no outer borders.
- Inputs MUST use the 12 px radius and a placeholder of at least 4.5:1 contrast.
- Section headers MUST use Footnote size in the secondary colour in title case.
- Sidebar selection MUST be an accent tint capsule with accent text and glyph.

## Cards and Widgets

- Card content margin MUST be 16 px, or 11 px when grouping buttons or shapes.
- A card MUST show one primary glanceable piece of information.
- A control card SHOULD offer a toggle or button only for simple actions and leave the rest to the more-info dialog.
- Locks and alarm panels MUST show locked and unlocked text.
- Numeric tile values SHOULD use tabular figures where the font allows.
- The theme MUST implement the full-colour widget appearance in light and dark and MUST offer the high-contrast theme as the nearest equivalent of the tinted and vibrant appearances.

## Enforcement

- The render tests and the review of the generated theme diff enforce this file, and it only explains the intent.

## Sources

- apple-design.instructions.md, sections Apple Home App Patterns, Component Specifications and Widgets and Dashboard Cards with AD-047 to AD-070.

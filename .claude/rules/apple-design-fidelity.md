---
paths:
  - "themes/**/*.yaml"
  - "tokens/**/*.yaml"
  - "docs/samples/**/*.yaml"
  - "docs/instructions/apple-design.instructions.md"
---

# Apple Design Fidelity Rules

The keywords MUST, MUST NOT, SHOULD and MAY follow BCP 14 (RFC 2119 and RFC 8174) and carry that meaning only in uppercase.

## Scope

- These rules apply to the Apple Design theme files, its token files, the sample theme and the Apple Design instructions.

## Source Hierarchy

- Design conflicts MUST be resolved in this order: project security and privacy requirements, then WCAG 2.2 AA, then the Apple Human Interface Guidelines text, then Apple Home app observations.
- Every numeric design value MUST carry exactly one provenance tag from Official, Secondary, Project choice and Computed.
- A departure from an Apple value MUST be recorded beside its token with the rule ID that required it.
- Project-choice values for tile size, tile radius, category colours and long-press layout MUST be compared with iOS 26 device or simulator screenshots before the first release.
- Apple system colour values copied as tokens MUST be rechecked at each major iOS release.
- Every Home Assistant variable name used MUST be rechecked by validator rule TR-VAL-04 before each release.

## Fidelity

- A colour that carries text, a lone glyph or a control boundary on a light surface MUST use Apple's increased-contrast value.
- Apple's standard colour value MUST be used only for large decorative fills whose meaning is repeated by an icon, a label or a position.
- Liquid Glass lensing, touch scaling, the floating tab bar and Siri flows MUST be recorded as not reproduced and MUST NOT be approximated in theme YAML.
- Claude MUST ask the user before resolving any item listed under Open Items and Assumptions in the Apple Design instructions.

## Licence and Trademark

- The theme MUST NOT embed, load or link Apple fonts, SF Symbols artwork, Apple logos or Apple Home icons.
- The theme MUST NOT replace Home Assistant icons with SF Symbols copies and MUST NOT ship an icon font.
- Documentation and screenshots MUST state only that the design is inspired by Apple's guidelines and MUST NOT use Apple logos.
- Documentation SHOULD name the Apple Home app as inspiration on first mention and Home app afterwards.

## Enforcement

- The theme validator, the contrast checker and the review of the generated theme diff enforce this file, and it only explains the intent.

## Sources

- apple-design.instructions.md, sections Overview, Fidelity Policy and Open Items and Assumptions.
- theme.technical.requirements.instructions.md, requirement TR-VAL-04.

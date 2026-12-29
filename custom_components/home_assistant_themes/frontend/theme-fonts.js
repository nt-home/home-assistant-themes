/**
 * Home Assistant Themes: theme font bridge.
 *
 * A theme sets its font in --ha-font-family-body, but Home Assistant names Roboto directly in two
 * places a CSS variable cannot reach: the body rule of the page, which dialog titles, large values
 * and headings inherit, and the canvas text of its charts. This module points both at the variable.
 * Home Assistant also fixes the base text size of the page and the text size of table rows, so the
 * module makes both follow --ha-font-size-m, the body text size of the active theme.
 * Every design value comes from the theme file: the --themes-table-* tokens set the text size, letter
 * spacing and row height of tables. A theme without a token keeps the value of Home Assistant, which is read
 * from its own rule or variable, so this module holds no size, colour or font of its own (D20).
 *
 * Home Assistant also fixes the shape of its fields, notifications, toasts and calendar (D18). The module
 * adds rules to those components that read --themes-* tokens, and lets custom panels, which integrations
 * from the Marketplace bring along, show the wallpaper of the theme and its field and button shape.
 * It draws lines between the rows of lists and tabs and toggle groups as a segmented control, gives bordered and destructive buttons and the media browser
 * the look of the theme, gives clickable rows without side padding a margin around their text and draws
 * calendar events in the text colour and sizes of the theme.
 * With the standard theme every value is the stock one, so nothing changes. It reads nothing from
 * the network and touches no colour or behaviour.
 */
(() => {
  const FONT_VARIABLE = "--ha-font-family-body";
  const SIZE_VARIABLE = "--ha-font-size-m";
  // The two fonts that Home Assistant and its chart library name for canvas text. They are only looked for, never set.
  const STOCK_FONT = "Roboto, Noto, sans-serif";
  const CHART_DEFAULT_FONT = "12px sans-serif";
  const GENERIC_FONT = "sans-serif";

  const themeFont = (style) => style.getPropertyValue(FONT_VARIABLE).trim();

  const sheet = document.createElement("style");
  sheet.id = "nth-theme-fonts";
  // Text without a size of its own inherits the root size, which stays the same under every theme.
  sheet.textContent = `body {
    font-family: var(${FONT_VARIABLE});
    font-size: var(${SIZE_VARIABLE});
  }`;
  document.head.appendChild(sheet);

  // Where Home Assistant fixes a value in a rule, that rule reads the token of the theme first and keeps its own value
  // as the fallback. Later rules stay in force, such as the square toast on phones, and a rule that a release renames
  // keeps its look. Each entry names a selector and, per property, how the token joins the value.
  const retheme = (tag, changes) => customElements.whenDefined(tag).then((component) => {
    const styles = component.elementStyles;
    if (!Array.isArray(styles)) return;
    for (const rule of styles.flatMap((style) => [...(style.styleSheet?.cssRules ?? [])])) {
      const selectors = rule.selectorText?.split(",").map((selector) => selector.trim()) ?? [];
      for (const [selector, properties] of Object.entries(changes)) {
        if (!selectors.includes(selector)) continue;
        for (const [property, join] of Object.entries(properties)) {
          const stock = rule.style.getPropertyValue(property).trim();
          if (stock) rule.style.setProperty(property, join(stock));
        }
      }
    }
  });
  const token = (name) => (stock) => `var(${name}, ${stock})`;

  // The rules join the last style sheet of the component, which all its instances share, so fields that were
  // drawn before this module loaded change too. A component that keeps its styles differently stays untouched.
  const extend = (tag, rules) => customElements.whenDefined(tag).then((component) => {
    const styles = component.elementStyles;
    if (!Array.isArray(styles) || !("replaceSync" in CSSStyleSheet.prototype)) return;
    const shared = styles.at(-1)?.styleSheet;
    if (shared) {
      for (const rule of rules) shared.insertRule(rule, shared.cssRules.length);
      return;
    }
    const added = new CSSStyleSheet();
    added.replaceSync(rules.join("\n"));
    styles.push(added);
  });

  // The settings tables fix the size and spacing of their text for Roboto. Without a table size of its own a theme
  // gets its body size at the stock ratio, which is exactly the stock size under the standard theme.
  // Pages fix the row height too. The theme sets the least height; a page that needs more, such as the three-line
  // rows on phones, keeps its own, so nothing is cut off.
  const rowText = {
    "font-size": (stock) => token("--themes-table-font-size")(
      stock.endsWith("rem") ? `calc(var(${SIZE_VARIABLE}) * ${parseFloat(stock)})` : stock,
    ),
    "letter-spacing": token("--themes-table-letter-spacing"),
  };
  const rowHeight = (stock) => `max(var(--themes-table-row-height, 0px), ${stock})`;
  retheme("ha-data-table", {
    ".mdc-data-table__content": rowText,
    ".mdc-data-table__cell": rowText,
    ".mdc-data-table__header-cell": { "letter-spacing": token("--themes-table-letter-spacing") },
    ".mdc-data-table__row": { height: rowHeight },
    ".group-header": { height: rowHeight },
    "lit-virtualizer.grouped": { "scroll-padding-top": rowHeight },
  });

  // Fields: Home Assistant draws a filled box with square lower corners and a line below it. The theme rounds all
  // corners, hides the line and draws an inset outline, which takes no room, so no field changes its size.
  const fieldShape = `
    border-radius: var(--themes-field-border-radius, var(--ha-border-radius-sm))
      var(--themes-field-border-radius, var(--ha-border-radius-sm))
      var(--themes-field-border-radius, var(--ha-border-radius-square))
      var(--themes-field-border-radius, var(--ha-border-radius-square));`;
  const outline = (width, colour) => `box-shadow: inset 0 0 0 ${width} ${colour};`;
  const EDGE = "var(--themes-field-border-width, 0px)";
  const FOCUS_EDGE = "var(--themes-field-focus-width, 0px)";
  const OUTLINE = outline(EDGE, "var(--themes-field-border-color, transparent)");
  const FOCUS = outline(FOCUS_EDGE, "var(--themes-field-focus-color, transparent)");
  const INVALID = outline(FOCUS_EDGE, "var(--themes-field-invalid-color, transparent)");
  const field = (base, focus, invalid) => [
    `${base} { ${fieldShape} ${OUTLINE} }`,
    `${base}::after { opacity: var(--themes-field-line-opacity, 1); }`,
    `${focus} { ${FOCUS} }`,
    `${invalid} { ${INVALID} }`,
  ];
  // The outlined look of the search fields has an outline of its own.
  extend("ha-input", field(
    ":host([appearance=material]) wa-input::part(base)",
    ":host([appearance=material]:focus-within) wa-input::part(base)",
    ":host([appearance=material]) wa-input.invalid:not([disabled])::part(base)",
  ));
  extend("ha-textarea", field(
    "wa-textarea.input::part(base)",
    ":host(:focus-within) wa-textarea.input::part(base)",
    "wa-textarea.input.invalid:not([disabled])::part(base)",
  ));
  extend("ha-picker-field", field(".field", ".field:focus-within", ":host([invalid]) .field"));
  // Fields that hold chips draw a box of their own, in the older field colour. The first group draws its line as a
  // bottom border, which an inset shadow would leave below the outline, so these use a real outline.
  const chipFill = (stock) => `background-color: var(--themes-field-group-background, ${stock});`;
  for (const [tag, box] of [
    ["ha-labels-picker", "ha-chip-set"],
    ["ha-entity-type-picker", "ha-chip-set"],
    ["ha-selector-select", "ha-sortable ha-chip-set"],
  ]) {
    extend(tag, [
      `${box} {
        ${fieldShape} ${chipFill("var(--mdc-text-field-fill-color)")}
        border-bottom-color: var(--themes-field-group-line-color, var(--ha-color-border-neutral-normal));
        outline: ${EDGE} solid var(--themes-field-border-color, transparent); outline-offset: calc(-1 * ${EDGE});
      }`,
      `${box}:focus-within {
        outline: ${FOCUS_EDGE} solid var(--themes-field-focus-color, transparent);
        outline-offset: calc(-1 * ${FOCUS_EDGE});
      }`,
    ]);
  }
  for (const [tag, box] of [
    ["ha-entity-name-picker", ".field"],
    ["ha-entity-id-format-editor", ".field"],
    ["ha-entity-state-content-picker", ".container"],
    ["ha-clock-date-format-picker", ".container"],
  ]) {
    extend(tag, [
      `${box} { ${fieldShape} ${OUTLINE} ${chipFill("var(--mdc-text-field-fill-color)")} }`,
      `${box}::after { opacity: var(--themes-field-line-opacity, 1); }`,
      `${box}:focus-within { ${FOCUS} }`,
    ]);
  }
  // The upload area keeps its dashed edge, which marks a place to drop a file.
  const dropRadius = "border-radius: var(--themes-field-border-radius, var(--mdc-shape-small, var(--ha-border-radius-sm)));";
  extend("ha-file-upload", [
    `.container, .dragged::before { ${dropRadius} }`,
    `label.container:not(.dragged) {
      border-color: var(--themes-field-border-color, var(--mdc-text-field-idle-line-color));
    }`,
  ]);
  // A time field joins several inputs, so the group has the shape and its inputs have none. A theme without group
  // tokens leaves the two redefined variables unset, which keeps the stock shape.
  extend("ha-base-time-input", [
    `.time-input-wrap { ${fieldShape} background-color: var(--themes-field-group-background, transparent); }`,
    `.time-input-wrap::after {
      content: ""; position: absolute; inset: 0; z-index: 1; border-radius: inherit; pointer-events: none;
      ${OUTLINE}
    }`,
    `.time-input-wrap:focus-within::after { ${FOCUS} }`,
    `.time-input-wrap ha-input, .time-input-wrap ha-select {
      --themes-field-border-radius: var(--themes-field-group-radius);
      --themes-field-border-color: var(--themes-field-group-line-color);
      --themes-field-focus-color: var(--themes-field-group-line-color);
    }`,
    `.sign, .sign-divider, .time-separator, .time-input-wrap ha-icon-button {
      border-bottom-color: var(--themes-field-group-line-color, var(--ha-color-border-neutral-loud));
    }`,
  ]);

  // Style queries read a token where a stock value cannot serve as the fallback: the rules apply only while the theme
  // declares it. A browser without style queries skips them and shows the stock look.
  const extendWhen = (tag, query, rules) => {
    if ("CSSContainerRule" in window) extend(tag, [`@container ${query} { ${rules.join("\n")} }`]);
  };

  // List rows: many pages remove the side padding of a clickable row, which leaves its text on the edge of the hover
  // and focus highlight. These rows get the padding of the theme back. It stays inside the row, because lists and
  // some rows cut off whatever is drawn outside them. Rows with content of their own, as in the pickers, have no
  // headline and bring their padding along, so they stay as they are.
  extendWhen("ha-list-item-base", "style(--ha-row-item-padding-inline: 0) and style(--themes-row-padding-inline)", [
    ":host([interactive]) .base:has(.headline) { padding-inline: var(--themes-row-padding-inline); }",
  ]);

  // Lines between rows: a list marks each of its rows except the last one, and a marked row draws the line. Options to
  // choose from are menus and get none, nor do rows with a gap between them. The lists of the components below are left
  // out as well: navigation, menus and rows that draw a line, a box or a highlight of their own.
  const LINE = "--nth-list-line";
  const ROW = "--nth-list-row";
  const PLAIN = "--nth-list-plain";
  const LISTS = `style(--themes-list-separator-color) and (not style(--ha-list-gap)) and (not style(${PLAIN}))`;
  for (const tag of [
    "ha-sidebar", "ha-config-integration-page", "modbus-config-dashboard", "serial-config-dashboard",
    "ha-domain-integrations", "dialog-add-integration", "ha-automation-add-from-target", "ha-automation-add-groups",
    "hui-map-overview", "ha-picker-combo-box", "dialog-areas-floors-order",
  ]) extend(tag, [`ha-list-base, ha-list-nav { ${PLAIN}: 1; }`]);
  extendWhen("ha-list-base", LISTS, [
    `::slotted([ha-list-item]:not([role=option])) { ${ROW}: 1; }`,
    `::slotted([ha-list-item]:not([role=option], :nth-last-child(1 of [ha-list-item]))) { ${LINE}: 1; }`,
  ]);
  // The line starts where the text starts, whatever stands before it. Without a start position it keeps its place in
  // the flow, which is the start of the text; the row cuts off the part that is too long. It takes no room.
  extendWhen("ha-list-item-base", `style(${LINE})`, [
    ".base { overflow-x: clip; }",
    `.content::after {
      content: ""; position: absolute; inset-block-end: 0; inline-size: 100%; pointer-events: none;
      border-block-end: var(--themes-list-separator-width) solid var(--themes-list-separator-color);
    }`,
  ]);
  // Some pages draw the arrow at the end of a row in the text colour and others in grey.
  extendWhen("ha-list-item-base", `style(${ROW}) and style(--themes-list-chevron-color)`, [
    "::slotted(ha-icon-next) { color: var(--themes-list-chevron-color); }",
  ]);

  // Card titles with a button: these pages leave no room between the button and the first row below it.
  for (const [tag, header] of [
    ["bluetooth-config-dashboard", ".network-card .card-header"],
    ["zwave_js-config-dashboard", ".network-card .card-header"],
    ["matter-config-dashboard", ".nav-card .card-header"],
    ["zha-config-dashboard", ".nav-card .card-header"],
    ["ha-config-device-page", ".card-header"],
    ["ha-scene-editor", ".card-header"],
  ]) retheme(tag, { [header]: { "padding-bottom": token("--themes-card-header-gap") } });

  // Tabs: Home Assistant underlines the selected tab. The theme draws a segmented control instead, a track with a
  // raised segment, behind the tabs. Nothing takes room, so every page keeps the size and click area of its tabs.
  // The tabs touch each other, so each one draws its part of the track, and the first and the last round it off.
  // Phones show the tabs of a page as a bar at the bottom, which stays as it is.
  const TABS = "style(--themes-tab-track-background)";
  const segments = (host, active) => [
    `${host} { position: relative; isolation: isolate; }`,
    `${host}::before {
      content: ""; position: absolute; z-index: -2; inset: var(--themes-tab-inset) 0;
      background: var(--themes-tab-track-background);
      border-start-start-radius: var(--nth-tab-start, 0); border-end-start-radius: var(--nth-tab-start, 0);
      border-start-end-radius: var(--nth-tab-end, 0); border-end-end-radius: var(--nth-tab-end, 0);
    }`,
    `${active}::after {
      content: ""; position: absolute; z-index: -1;
      inset: calc(var(--themes-tab-inset) + var(--themes-tab-gap)) var(--themes-tab-gap);
      background: var(--themes-tab-active-background); border-radius: var(--themes-tab-border-radius);
      box-shadow: var(--themes-tab-active-shadow);
    }`,
  ];
  extendWhen("ha-tab", TABS, [
    ...segments(":host(:not([narrow]))", ":host(:not([narrow])[active])"),
    ":host(:not([narrow])) { display: block; }",
    `:host(:not([narrow])[active]) {
      color: var(--themes-tab-active-color);
      font-weight: var(--themes-tab-active-weight);
    }`,
    ":host(:not([narrow])[active]) div { border-bottom: none; }",
    `:host(:not([narrow])) ha-ripple {
      inset: calc(var(--themes-tab-inset) + var(--themes-tab-gap)) var(--themes-tab-gap);
      border-radius: var(--themes-tab-border-radius);
    }`,
  ]);
  extendWhen("hass-tabs-subpage", TABS, [
    "#tabbar:not(.bottom-bar) > a:first-child { --nth-tab-start: var(--themes-tab-border-radius); }",
    "#tabbar:not(.bottom-bar) > a:last-child { --nth-tab-end: var(--themes-tab-border-radius); }",
    `#tabbar:not(.bottom-bar) > a:focus-visible {
      background: none; border-radius: var(--themes-tab-border-radius);
      outline-offset: calc(-1 * (var(--themes-tab-inset) + var(--themes-tab-gap)));
    }`,
  ]);
  extendWhen("ha-tab-group", TABS, [
    // The margin scrolls with the tabs and keeps the round ends off the side of a page or dialog.
    ".tab-group-top .tabs { border-bottom-color: transparent; margin-inline: var(--themes-tab-margin); }",
    ".tab-group-top ::slotted(ha-tab-group-tab[active]) { border-block-end: none; margin-block-end: 0; }",
  ]);
  // A dashboard hides the tabs of some views with a class, so the first tab that shows starts the track.
  extendWhen("ha-tab-group-tab", TABS, [
    ...segments(":host", ":host([active])"),
    ":host { opacity: 1; }",
    ":host(:nth-child(1 of ha-tab-group-tab:not(.hide-tab))) { --nth-tab-start: var(--themes-tab-border-radius); }",
    ":host(:nth-last-child(1 of ha-tab-group-tab:not(.hide-tab))) { --nth-tab-end: var(--themes-tab-border-radius); }",
    `:host([active]:not([disabled])) {
      --wa-color-brand-on-quiet: var(--themes-tab-active-color);
      font-weight: var(--themes-tab-active-weight);
    }`,
    ":host(:focus-visible) .tab { border-radius: var(--themes-tab-border-radius); }",
  ]);

  // Toggle groups, such as UI and YAML mode, are the same segmented control as the tabs. Home Assistant joins solid and
  // tinted buttons instead. The buttons keep their size and turn transparent, so the track and the segment show through.
  extendWhen("ha-button-toggle-group", TABS, [
    `wa-button-group::part(base) {
      background: var(--themes-tab-track-background); border-radius: var(--themes-tab-border-radius);
    }`,
    `ha-button {
      position: relative; isolation: isolate;
      --wa-color-fill-normal: transparent; --wa-color-on-normal: var(--primary-text-color);
      --wa-color-fill-loud: transparent; --wa-color-on-loud: var(--themes-tab-active-color);
      --button-color-fill-normal-hover: transparent; --button-color-fill-normal-active: transparent;
      --button-color-fill-loud-hover: transparent; --button-color-fill-loud-active: transparent;
      --ha-color-fill-disabled-normal-resting: transparent; --ha-color-fill-disabled-loud-resting: transparent;
      --ha-color-on-disabled-normal: var(--disabled-text-color); --ha-color-on-disabled-loud: var(--secondary-text-color);
    }`,
    "ha-button[appearance=accent] { --wa-font-weight-action: var(--themes-tab-active-weight); }",
    `ha-button::before {
      content: ""; position: absolute; z-index: -1; inset: var(--themes-tab-gap);
      border-radius: var(--themes-tab-border-radius);
    }`,
    `ha-button[appearance=accent]::before {
      background: var(--themes-tab-active-background); box-shadow: var(--themes-tab-active-shadow);
    }`,
    `@media (hover: hover) {
      ha-button[appearance=filled]:hover::before { background: var(--themes-tab-track-background); }
    }`,
  ]);
  // The icon groups of the light, cover and climate dialogs have the same track in a fixed grey.
  retheme("ha-icon-button-group", { ":host": { "background-color": token("--themes-tab-track-background") } });

  // Bordered buttons: Apple fills them in grey and draws no line. The Contrast theme declares a line.
  const SECONDARY = "style(--themes-button-secondary-background)";
  const secondaryEdge = "border-color: var(--themes-button-secondary-border-color);";
  extendWhen("ha-button", SECONDARY, [
    `:host([appearance~=outlined]) .button:not(.disabled) {
      color: var(--wa-color-on-normal); background-color: var(--themes-button-secondary-background); ${secondaryEdge}
    }`,
    // The library dims a disabled button a second time where a page sets the attribute instead of the property.
    ":host([disabled]) { opacity: 1; }",
    `:host([appearance~=outlined]) .button.disabled {
      background-color: var(--ha-color-fill-disabled-normal-resting); ${secondaryEdge}
    }`,
    `@media (hover: hover) {
      :host([appearance~=outlined]) .button:not(.disabled):not(.loading):hover {
        color: var(--wa-color-on-normal); background-color: var(--themes-button-secondary-hover-background);
      }
    }`,
  ]);
  extendWhen("ha-outlined-icon-button", SECONDARY, [
    `:host ha-button::part(base) { background-color: var(--themes-button-secondary-background); ${secondaryEdge} }`,
    `:host([disabled]) ha-button::part(base) { ${secondaryEdge} }`,
    `@media (hover: hover) {
      :host(:not([disabled])) ha-button:hover::part(base) {
        background-color: var(--themes-button-secondary-hover-background);
      }
    }`,
  ]);
  // A destructive button is never the prominent one of a view, so it loses its solid red fill but stays red.
  extendWhen("ha-button", "style(--themes-button-destructive-background)", [
    `:host([variant=danger][appearance~=accent]) {
      --wa-color-fill-loud: var(--themes-button-destructive-background);
      --wa-color-on-loud: var(--themes-button-destructive-color);
      --button-color-fill-loud-hover: var(--themes-button-destructive-hover-background);
      --button-color-fill-loud-active: var(--themes-button-destructive-background);
    }`,
  ]);

  // Media: the player picker opens a menu, so it is a secondary button and not the prominent action of the page.
  extendWhen("ha-bar-media-player", SECONDARY, [
    `.choose-player ha-button[slot=field] {
      --wa-color-fill-loud: var(--themes-button-secondary-background);
      --wa-color-on-loud: var(--themes-button-secondary-color);
      --button-color-fill-loud-hover: var(--themes-button-secondary-hover-background);
      --button-color-fill-loud-active: var(--themes-button-secondary-background);
    }`,
    `.choose-player ha-button[slot=field]::part(base) { ${secondaryEdge} }`,
  ]);
  // Home Assistant names the colour of its own media icons in this rule. It is kept to recognise the same icons where
  // they are pictures.
  let glyphColour = "";
  const MEDIA_ICON = "--themes-media-icon-color";
  retheme("ha-media-player-browse", {
    ".child .icon": { color: (stock) => token(MEDIA_ICON)(glyphColour = stock) },
    "ha-card .image": { "border-radius": token("--themes-media-image-border-radius") },
    ".header-content .img": { "border-radius": token("--themes-media-cover-border-radius") },
  });
  extend("ha-media-player-browse", [
    ".child ha-card .title { padding-inline-end: var(--themes-media-title-padding, 0px); }",
  ]);
  // The player bar keeps room for its buttons while nothing plays, which pushes the position slider off the middle.
  extendWhen("ha-bar-media-player", "style(--themes-media-idle-controls-display)", [
    ":host(:not([narrow])) .controls:not(:has(*)) { display: var(--themes-media-idle-controls-display); }",
    ":host(:not([narrow])) .info:not(:has(+ .controls-progress .controls > *)) hui-marquee { margin-block: 0; }",
  ]);
  // The list becomes one inset group, as in the settings: a card with round ends and lines between the rows.
  // The first and last rows that exist carry the round ends, because only the rows in view exist.
  const MEDIA_LIST = "style(--themes-media-list-background)";
  const ROWS = "of ha-media-player-browse-list-item";
  extendWhen("ha-media-player-browse", MEDIA_LIST, [
    "ha-list-virtualized { margin-inline: var(--themes-media-list-margin); }",
  ]);
  extendWhen("ha-media-player-browse-list-item", MEDIA_LIST, [
    ":host { background: var(--themes-media-list-background); }",
    `:host(:nth-child(1 ${ROWS})) {
      border-start-start-radius: var(--themes-media-list-border-radius);
      border-start-end-radius: var(--themes-media-list-border-radius);
    }`,
    `:host(:nth-last-child(1 ${ROWS})) {
      border-end-start-radius: var(--themes-media-list-border-radius);
      border-end-end-radius: var(--themes-media-list-border-radius);
    }`,
    `:host(:not(:nth-last-child(1 ${ROWS}))) { ${LINE}: 1; }`,
  ]);

  // The sources of Home Assistant itself, such as Camera, come as pictures in one flat colour, which no variable
  // reaches. Such a picture becomes the mask of the theme colour. Logos of other products keep their own colours: a
  // picture counts only if every solid pixel has the colour that Home Assistant names above. Nothing is loaded from
  // another server, and a picture that cannot be read stays as it is.
  const SAMPLE = 32;
  const TOLERANCE = 12;
  const glyphs = new Map();
  const pixels = (draw) => {
    const context = Object.assign(document.createElement("canvas"), { width: SAMPLE, height: SAMPLE }).getContext("2d");
    draw(context);
    return context.getImageData(0, 0, SAMPLE, SAMPLE).data;
  };
  const isGlyph = async (url) => {
    if (!glyphColour || new URL(url, location.href).origin !== location.origin) return false;
    try {
      const picture = Object.assign(new Image(), { src: url });
      await picture.decode();
      const wanted = pixels((context) => {
        context.fillStyle = glyphColour;
        context.fillRect(0, 0, SAMPLE, SAMPLE);
      });
      const found = pixels((context) => context.drawImage(picture, 0, 0, SAMPLE, SAMPLE));
      let solid = 0;
      for (let at = 0; at < found.length; at += 4) {
        if (found[at + 3] < 255) continue;
        solid += 1;
        for (let part = at; part < at + 3; part += 1) {
          if (Math.abs(found[part] - wanted[part]) > TOLERANCE) return false;
        }
      }
      return solid > 0;
    } catch {
      return false;
    }
  };
  extendWhen("ha-media-browser-thumbnail", `style(${MEDIA_ICON})`, [
    `.image.brand[style*="--nth-glyph"] {
      background-color: var(${MEDIA_ICON}); background-image: none !important;
      mask: var(--nth-glyph) center / var(--nth-glyph-size) no-repeat;
    }`,
  ]);
  customElements.whenDefined("ha-media-browser-thumbnail").then(({ prototype }) => {
    const nativeUpdated = prototype.updated;
    prototype.updated = function updated(changes) {
      nativeUpdated?.call(this, changes);
      const image = this.renderRoot?.querySelector?.(".image.brand");
      const source = image?.style.backgroundImage;
      const url = /^url\("(.+)"\)$/.exec(source ?? "")?.[1];
      if (!url) return;
      if (!glyphs.has(url)) glyphs.set(url, isGlyph(url));
      glyphs.get(url).then((glyph) => {
        if (!glyph || image.style.backgroundImage !== source) return;
        image.style.setProperty("--nth-glyph-size", getComputedStyle(image).backgroundSize);
        image.style.setProperty("--nth-glyph", source);
      });
    };
  });

  // Notifications: the drawer shows the wallpaper of the theme, and titles use its headline style.
  extend("notification-drawer", [
    `.notifications { background: var(--themes-notifications-background, var(--primary-background-color)); }`,
    `.empty { color: var(--themes-notifications-empty-color, inherit); }`,
  ]);
  retheme("notification-item-template", {
    "ha-card .header": {
      "font-size": token("--themes-notifications-title-size"),
      "font-weight": token("--themes-notifications-title-weight"),
    },
  });
  // On phones a toast fills the width of the screen and keeps its square corners.
  retheme("ha-toast", { ".toast": { "border-radius": token("--themes-toast-border-radius") } });
  extend("ha-toast", [
    // The button reads its label colour from the library name, which was resolved for the page and not for the toast.
    `.actions {
      --wa-color-brand-on-normal: var(--themes-toast-action-color, inherit);
      --ha-color-on-primary-quiet: var(--themes-toast-action-color, inherit);
      --ha-color-fill-primary-quiet-hover: var(--themes-toast-action-hover-color, inherit);
      --ha-color-fill-primary-quiet-resting: var(--themes-toast-action-hover-color, inherit);
      --ha-color-fill-primary-quiet-active: var(--themes-toast-action-hover-color, inherit);
    }`,
  ]);

  // Calendar: the calendar page draws the month as a card on the wallpaper, like every other page.
  retheme("ha-panel-calendar", {
    "ha-full-calendar": {
      "--calendar-border-radius": token("--themes-calendar-border-radius"),
      "--calendar-border-width": token("--themes-calendar-border-width"),
    },
  });
  extend("ha-panel-calendar", [`ha-full-calendar { --calendar-inset: var(--themes-calendar-margin); }`]);
  retheme("ha-full-calendar", {
    ".ha-fc-table-header": { background: token("--themes-calendar-header-background") },
    ".ha-fc-day-header-inner": { "text-transform": token("--themes-calendar-header-transform") },
  });
  extend("ha-full-calendar", [
    `#calendar { margin: var(--calendar-inset, 0); border-radius: var(--calendar-border-radius, 0); }`,
    `.ha-fc-day-header-inner { color: var(--themes-calendar-header-color, inherit); }`,
  ]);

  // Home Assistant fills an event with the colour of its calendar and picks black or white for the text. The theme
  // tints the event instead, marks its start with the full colour and uses its own text colour and sizes. Tentative
  // events keep their stripes. The tint is opaque, so the lines between the days stay behind an event. Narrow
  // calendars keep the smaller stock text, because their cells are too small.
  extendWhen("ha-full-calendar", "style(--themes-calendar-event-tint)", [
    `.ha-fc-row-event:not(.tentative) {
      background-color: color-mix(
        in srgb, var(--fc-event-color) var(--themes-calendar-event-tint), var(--fc-classic-background)
      );
      border-inline-start-width: var(--themes-calendar-event-bar-width);
      border-inline-start-color: var(--fc-event-color);
    }`,
    `.ha-fc-row-event-inner {
      color: var(--themes-calendar-event-color);
      padding-inline: var(--themes-calendar-event-padding);
    }`,
    `:host(:not([narrow])) :is(.ha-fc-row-event-inner, .ha-fc-dot-event-text, .ha-fc-more-link > *) {
      font-size: var(--themes-calendar-event-size);
      line-height: var(--ha-line-height-normal);
    }`,
    `.ha-fc-day-past :is(.ha-fc-event, .ha-fc-more-link) { opacity: var(--themes-calendar-past-opacity); }`,
    `.ha-fc-day-past .ha-fc-row-event:not(.tentative) { opacity: 1; }`,
    `.ha-fc-day-past .ha-fc-row-event:not(.tentative) .ha-fc-row-event-inner {
      opacity: var(--themes-calendar-past-opacity);
    }`,
    `.ha-fc-day-number { font-size: var(--themes-calendar-day-size); }`,
    `.ha-fc-day-header-inner { font-size: var(--themes-calendar-header-size); }`,
    `.header h1 { font-weight: var(--themes-calendar-title-weight); }`,
    `.ha-fc-popover {
      background-color: var(--themes-calendar-popover-background);
      border-radius: var(--themes-calendar-popover-border-radius);
      overflow: clip;
    }`,
    `.ha-fc-popover-header { padding-inline: var(--themes-calendar-popover-padding); }`,
  ]);

  // Custom panels bring their own markup. A panel that paints the flat page colour lets the wallpaper of the theme
  // through instead, as the pages of Home Assistant do; a panel with a background of its own keeps it.
  const controls = new CSSStyleSheet();
  controls.replaceSync(`
    input:not([type=checkbox], [type=radio], [type=range], [type=color], [type=file], [type=image],
      [type=button], [type=submit], [type=reset]), textarea, select {
      border-radius: var(--themes-field-border-radius) !important;
    }
    button { border-radius: var(--themes-panel-button-border-radius); }
    input, textarea, select { accent-color: var(--primary-color); }`);
  // Without the tokens these rules have no stock value to fall back to, so they are switched off as a whole.
  const root = getComputedStyle(document.documentElement);
  const switchControls = () => { controls.disabled = !root.getPropertyValue("--themes-field-border-radius").trim(); };
  switchControls();
  new MutationObserver(switchControls).observe(document.documentElement, { attributes: true, attributeFilter: ["style"] });

  const clearPageColour = (element, host) => {
    const page = document.createElement("span");
    page.style.cssText = "display: none; background-color: var(--primary-background-color)";
    host.append(page);
    const same = getComputedStyle(element).backgroundColor === getComputedStyle(page).backgroundColor;
    page.remove();
    if (same) element.style.setProperty("background", "none", "important");
  };
  const themePanel = (host, panel) => {
    if (panel.shadowRoot) panel.shadowRoot.adoptedStyleSheets.push(controls);
    clearPageColour(host, host);
    clearPageColour(panel, host);
    // Some panels write their style attribute only after their texts have loaded.
    new MutationObserver(() => clearPageColour(panel, host)).observe(panel, { attributes: true, attributeFilter: ["style"] });
  };
  customElements.whenDefined("ha-panel-custom").then((component) => {
    const nativeAppendChild = component.prototype.appendChild;
    component.prototype.appendChild = function appendChild(node) {
      const added = nativeAppendChild.call(this, node);
      if (node instanceof HTMLElement && node.localName.includes("-")) themePanel(this, node);
      return added;
    };
  });

  // Charts reserve room for a label by measuring it in the stock font, so the measured and the drawn
  // font must change together or long labels are cut off.
  const rootStyle = getComputedStyle(document.documentElement);
  const canvas = CanvasRenderingContext2D.prototype;
  const nativeFont = Object.getOwnPropertyDescriptor(canvas, "font");
  Object.defineProperty(canvas, "font", {
    ...nativeFont,
    set(value) {
      const family = themeFont(rootStyle);
      const stock = value === CHART_DEFAULT_FONT ? GENERIC_FONT : STOCK_FONT;
      const replace = family && String(value).endsWith(stock);
      nativeFont.set.call(this, replace ? String(value).slice(0, -stock.length) + family : value);
    },
  });

  // Naming the font in the chart theme also covers the tooltip, which is not drawn on the canvas.
  customElements.whenDefined("ha-chart-base").then((chart) => {
    const nativeCreateTheme = chart.prototype._createTheme;
    if (typeof nativeCreateTheme !== "function") return;
    chart.prototype._createTheme = function createTheme(style) {
      const theme = nativeCreateTheme.call(this, style);
      const family = themeFont(style);
      if (family && theme?.textStyle) theme.textStyle.fontFamily = family;
      return theme;
    };
  });
})();

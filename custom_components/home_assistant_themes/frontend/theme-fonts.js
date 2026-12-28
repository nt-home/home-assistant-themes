/**
 * Home Assistant Themes: theme font bridge.
 *
 * A theme sets its font in --ha-font-family-body, but Home Assistant names Roboto directly in two
 * places a CSS variable cannot reach: the body rule of the page, which dialog titles, large values
 * and headings inherit, and the canvas text of its charts. This module points both at the variable.
 * Home Assistant also fixes the base text size of the page and the text size of table rows, so the
 * module makes both follow --ha-font-size-m, the body text size of the active theme.
 * Every design value comes from the theme file: the --themes-table-* tokens set the text size, letter
 * spacing and row height of tables. STOCK holds the values of Home Assistant for themes without them.
 *
 * Home Assistant also fixes the shape of its fields, notifications, toasts and calendar (D18). The module
 * adds rules to those components that read --themes-* tokens, and lets custom panels, which integrations
 * from the Marketplace bring along, show the wallpaper of the theme and its field and button shape.
 * It draws tabs as a segmented control, gives clickable rows without side padding a margin around their text and draws
 * calendar events in the text colour and sizes of the theme.
 * With the standard theme every value is the stock one, so nothing changes. It reads nothing from
 * the network and touches no colour or behaviour.
 */
(() => {
  const FONT_VARIABLE = "--ha-font-family-body";
  const SIZE_VARIABLE = "--ha-font-size-m";
  const STOCK_FONT = "Roboto, Noto, sans-serif";
  // The chart library draws text without a font of its own, such as timeline labels, in this one.
  const CHART_DEFAULT_FONT = "12px sans-serif";

  const STOCK = {
    bodySize: "1rem",
    tableSizeRatio: 0.875,
    cellSpacing: "0.0178571429em",
    headerSpacing: "0.0071428571em",
    rowHeight: "52px",
    fieldRadius: "var(--ha-border-radius-sm)",
    fieldLine: "var(--ha-color-border-neutral-loud)",
  };

  const themeFont = (style) => style.getPropertyValue(FONT_VARIABLE).trim() || STOCK_FONT;

  const sheet = document.createElement("style");
  sheet.id = "nth-theme-fonts";
  // Text without a size of its own inherits the root size, which stays 14px under every theme.
  sheet.textContent = `body {
    font-family: var(${FONT_VARIABLE}, ${STOCK_FONT});
    font-size: var(${SIZE_VARIABLE}, ${STOCK.bodySize});
  }`;
  document.head.appendChild(sheet);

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
  // gets its body size at the stock ratio, which is exactly the stock 0.875rem under the standard theme.
  // Pages fix the row height too. The theme sets the least height; a page that needs more, such as the three-line
  // rows on phones, keeps its own, so nothing is cut off.
  const rowHeight = `max(var(--themes-table-row-height, 0px), var(--data-table-row-height, ${STOCK.rowHeight}))`;
  extend("ha-data-table", [
    `.mdc-data-table__content, .mdc-data-table__cell {
      font-size: var(--themes-table-font-size, calc(var(${SIZE_VARIABLE}, ${STOCK.bodySize}) * ${STOCK.tableSizeRatio}));
      letter-spacing: var(--themes-table-letter-spacing, ${STOCK.cellSpacing});
    }`,
    `.mdc-data-table__header-cell { letter-spacing: var(--themes-table-letter-spacing, ${STOCK.headerSpacing}); }`,
    `.mdc-data-table__row, .group-header { height: ${rowHeight}; }`,
    `lit-virtualizer.grouped { scroll-padding-top: ${rowHeight}; }`,
  ]);

  // Fields: Home Assistant draws a filled box with square lower corners and a line below it. The theme rounds all
  // corners, hides the line and draws an inset outline, which takes no room, so no field changes its size.
  const fieldShape = `
    border-radius: var(--themes-field-border-radius, ${STOCK.fieldRadius})
      var(--themes-field-border-radius, ${STOCK.fieldRadius})
      var(--themes-field-border-radius, var(--ha-border-radius-square))
      var(--themes-field-border-radius, var(--ha-border-radius-square));`;
  const outline = (width, colour) => `box-shadow: inset 0 0 0 ${width} ${colour};`;
  const OUTLINE = outline("1px", "var(--themes-field-border-color, transparent)");
  const FOCUS = outline("2px", "var(--themes-field-focus-color, transparent)");
  const INVALID = outline("2px", "var(--themes-field-invalid-color, transparent)");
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
        outline: 1px solid var(--themes-field-border-color, transparent); outline-offset: -1px;
      }`,
      `${box}:focus-within {
        outline: 2px solid var(--themes-field-focus-color, transparent); outline-offset: -2px;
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
      `${box} { ${fieldShape} ${OUTLINE} ${chipFill("var(--mdc-text-field-fill-color, whitesmoke)")} }`,
      `${box}::after { opacity: var(--themes-field-line-opacity, 1); }`,
      `${box}:focus-within { ${FOCUS} }`,
    ]);
  }
  // The upload area keeps its dashed edge, which marks a place to drop a file.
  const dropRadius = "border-radius: var(--themes-field-border-radius, var(--mdc-shape-small, var(--ha-border-radius-sm)));";
  extend("ha-file-upload", [
    `.container, .dragged::before { ${dropRadius} }`,
    `label.container:not(.dragged) {
      border-color: var(--themes-field-border-color, var(--mdc-text-field-idle-line-color, #0000006b));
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
      border-bottom-color: var(--themes-field-group-line-color, ${STOCK.fieldLine});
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

  // Notifications: the drawer shows the wallpaper of the theme, and titles use its headline style.
  extend("notification-drawer", [
    `.notifications { background: var(--themes-notifications-background, var(--primary-background-color)); }`,
    `.empty { color: var(--themes-notifications-empty-color, inherit); }`,
  ]);
  extend("notification-item-template", [
    `ha-card .header {
      font-size: var(--themes-notifications-title-size, var(--ha-font-size-2xl));
      font-weight: var(--themes-notifications-title-weight, var(--ha-font-weight-normal));
    }`,
  ]);
  // On phones a toast fills the width of the screen and keeps its square corners.
  extend("ha-toast", [
    `@media (width > 450px) and (height > 500px) {
      .toast { border-radius: var(--themes-toast-border-radius, ${STOCK.fieldRadius}); }
    }`,
    `.actions {
      --ha-color-on-primary-quiet: var(--themes-toast-action-color);
      --ha-color-fill-primary-quiet-hover: var(--themes-toast-action-hover-color);
      --ha-color-fill-primary-quiet-resting: var(--themes-toast-action-hover-color);
    }`,
  ]);

  // Calendar: the calendar page draws the month as a card on the wallpaper, like every other page.
  extend("ha-panel-calendar", [
    `ha-full-calendar {
      --calendar-border-radius: var(--themes-calendar-border-radius, var(--ha-border-radius-square));
      --calendar-border-width: var(--themes-calendar-border-width, 1px 0);
      --calendar-inset: var(--themes-calendar-margin);
    }`,
  ]);
  extend("ha-full-calendar", [
    `#calendar { margin: var(--calendar-inset, 0); border-radius: var(--calendar-border-radius, 0); }`,
    `.ha-fc-table-header { background: var(--themes-calendar-header-background, linear-gradient(
      var(--table-header-background-color), var(--table-header-background-color)) var(--fc-classic-background)); }`,
    `.ha-fc-day-header-inner {
      color: var(--themes-calendar-header-color, inherit);
      text-transform: var(--themes-calendar-header-transform, uppercase);
    }`,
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
      let font = value;
      if (value === CHART_DEFAULT_FONT) font = `12px ${themeFont(rootStyle)}`;
      else if (String(value).endsWith(STOCK_FONT)) {
        font = String(value).slice(0, -STOCK_FONT.length) + themeFont(rootStyle);
      }
      nativeFont.set.call(this, font);
    },
  });

  // Naming the font in the chart theme also covers the tooltip, which is not drawn on the canvas.
  customElements.whenDefined("ha-chart-base").then((chart) => {
    const nativeCreateTheme = chart.prototype._createTheme;
    if (typeof nativeCreateTheme !== "function") return;
    chart.prototype._createTheme = function createTheme(style) {
      const theme = nativeCreateTheme.call(this, style);
      if (theme?.textStyle) theme.textStyle.fontFamily = themeFont(style);
      return theme;
    };
  });
})();

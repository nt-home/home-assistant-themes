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

  // The settings tables fix the size and spacing of their text for Roboto. Without a table size of its own a theme
  // gets its body size at the stock ratio, which is exactly the stock 0.875rem under the standard theme.
  // Pages fix the row height too. The theme sets the least height; a page that needs more, such as the three-line
  // rows on phones, keeps its own, so nothing is cut off.
  customElements.whenDefined("ha-data-table").then((table) => {
    if (!Array.isArray(table.elementStyles) || !("replaceSync" in CSSStyleSheet.prototype)) return;
    const rowHeight = `max(var(--themes-table-row-height, 0px), var(--data-table-row-height, ${STOCK.rowHeight}))`;
    const rows = new CSSStyleSheet();
    rows.replaceSync(`
      .mdc-data-table__content, .mdc-data-table__cell {
        font-size: var(--themes-table-font-size, calc(var(${SIZE_VARIABLE}, ${STOCK.bodySize}) * ${STOCK.tableSizeRatio}));
        letter-spacing: var(--themes-table-letter-spacing, ${STOCK.cellSpacing});
      }
      .mdc-data-table__header-cell { letter-spacing: var(--themes-table-letter-spacing, ${STOCK.headerSpacing}); }
      .mdc-data-table__row, .group-header { height: ${rowHeight}; }
      lit-virtualizer.grouped { scroll-padding-top: ${rowHeight}; }`);
    table.elementStyles.push(rows);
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

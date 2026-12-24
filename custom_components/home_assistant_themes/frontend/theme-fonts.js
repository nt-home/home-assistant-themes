/**
 * Home Assistant Themes: theme font bridge.
 *
 * A theme sets its font in --ha-font-family-body, but Home Assistant names Roboto directly in two
 * places a CSS variable cannot reach: the body rule of the page, which dialog titles, large values
 * and headings inherit, and the canvas text of its charts. This module points both at the variable.
 * It also lets a theme set the text size and letter spacing of table rows, which are fixed as well.
 * With the standard theme every value is the stock one, so nothing changes. It reads nothing from
 * the network and touches no colour or behaviour.
 */
(() => {
  const FONT_VARIABLE = "--ha-font-family-body";
  const STOCK_FONT = "Roboto, Noto, sans-serif";
  // The chart library draws text without a font of its own, such as timeline labels, in this one.
  const CHART_DEFAULT_FONT = "12px sans-serif";

  const themeFont = (style) => style.getPropertyValue(FONT_VARIABLE).trim() || STOCK_FONT;

  const sheet = document.createElement("style");
  sheet.id = "nth-theme-fonts";
  sheet.textContent = `body { font-family: var(${FONT_VARIABLE}, ${STOCK_FONT}); }`;
  document.head.appendChild(sheet);

  // The settings tables fix the size and spacing of their text for Roboto. The stock values are the fallbacks.
  customElements.whenDefined("ha-data-table").then((table) => {
    if (!Array.isArray(table.elementStyles) || !("replaceSync" in CSSStyleSheet.prototype)) return;
    const rows = new CSSStyleSheet();
    rows.replaceSync(`
      .mdc-data-table__content, .mdc-data-table__cell {
        font-size: var(--themes-table-font-size, 0.875rem);
        letter-spacing: var(--themes-table-letter-spacing, 0.0178571429em);
      }
      .mdc-data-table__header-cell { letter-spacing: var(--themes-table-letter-spacing, 0.0071428571em); }`);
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

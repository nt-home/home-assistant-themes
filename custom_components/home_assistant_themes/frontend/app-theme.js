/**
 * Home Assistant Themes: app theme.
 *
 * Apps that Home Assistant shows in a frame get the theme colours from iframe-theme.js. Many use the component library
 * of Home Assistant, Web Awesome, with its default fonts, text sizes, corners and status colours, and take their light
 * or dark mode from the operating system. This module gives every such app the values and the mode of the active theme.
 * It knows no app by name: it finds the library by its variables, and bars, cards and code editors by their rules.
 * Every value is one that Home Assistant itself uses, so it follows any theme, the standard one included. It reads
 * nothing from the network, leaves the settings an app stores untouched, and does not touch apps without the library.
 */
(() => {
  // The names of the library on the left, the names of the theme on the right.
  const VARIABLES = {
    "--wa-font-family-body": "--ha-font-family-body",
    "--wa-font-family-heading": "--ha-font-family-heading",
    "--wa-font-family-code": "--ha-font-family-code",
    "--wa-font-family-mono": "--ha-font-family-code",
    "--wa-font-size-3xs": "--ha-font-size-xs",
    "--wa-font-size-2xs": "--ha-font-size-xs",
    "--wa-font-size-xs": "--ha-font-size-s",
    "--wa-font-size-s": "--ha-font-size-m",
    "--wa-font-size-m": "--ha-font-size-l",
    "--wa-font-size-l": "--ha-font-size-xl",
    "--wa-font-weight-normal": "--ha-font-weight-normal",
    "--wa-font-weight-semibold": "--ha-font-weight-medium",
    "--wa-font-weight-bold": "--ha-font-weight-bold",
    "--wa-border-radius-s": "--ha-border-radius-sm",
    "--wa-border-radius-m": "--ha-border-radius-md",
    "--wa-border-radius-l": "--ha-border-radius-lg",
    "--wa-panel-border-radius": "--ha-dialog-border-radius",
    "--wa-shadow-s": "--ha-box-shadow-s",
    "--wa-shadow-m": "--ha-box-shadow-m",
    "--wa-shadow-l": "--ha-box-shadow-l",
  };
  const SAME_NAME = [
    "--app-header-background-color", "--app-header-text-color", "--app-header-border-bottom",
    "--ha-card-border-radius", "--ha-card-border-color", "--ha-button-border-radius", "--ha-border-radius-pill",
    "--themes-button-secondary-background", "--themes-button-secondary-hover-background",
    "--themes-button-secondary-border-color",
  ];
  for (const role of ["brand", "neutral", "success", "warning", "danger"]) {
    for (const part of ["fill", "border", "on"]) {
      for (const level of ["loud", "normal", "quiet"]) SAME_NAME.push(`--wa-color-${role}-${part}-${level}`);
    }
  }
  for (const name of SAME_NAME) VARIABLES[name] = name;

  const LIBRARY_VARIABLE = "--wa-color-surface-default";
  const SCHEME_QUERY = /^\(\s*prefers-color-scheme\s*:\s*(dark|light)\s*\)$/;
  const BAR = /(header|toolbar|app-bar)\)?$/;
  const CARD = /^\.([\w-]+-)?card$/;
  const CARD_BORDER = "--wa-color-surface-border";
  const BADGE = /badge$/;
  const BUTTON = /^\.[\w-]*(btn|button)(--?[\w-]+)?(:hover)?$/;
  const MODE_PROPERTY = /^_?(is)?dark(mode)?$/i;
  const EDITOR_RULE =
    ".cm-editor :is(.cm-scroller, .cm-content, .cm-gutters) { font-family: var(--wa-font-family-code) !important; }";

  const windows = new WeakMap();

  // Home Assistant declares its mode in this tag; a theme without modes leaves the choice to the browser.
  const isDark = () => {
    const scheme = document.querySelector("meta[name=color-scheme]")?.content;
    return scheme === "dark" || (scheme !== "light" && matchMedia("(prefers-color-scheme: dark)").matches);
  };

  const usesLibrary = (view) => {
    const root = view.document?.documentElement;
    return Boolean(root && view.getComputedStyle(root).getPropertyValue(LIBRARY_VARIABLE).trim());
  };

  // A logo made for an accent bar is light, so it turns black where the bar of the theme has dark text.
  const logoFilter = () => {
    const probe = document.createElement("span");
    probe.style.cssText = "display: none; color: var(--app-header-text-color)";
    document.body.append(probe);
    const [red, green, blue] = getComputedStyle(probe).color.match(/[\d.]+/g)?.map(Number) ?? [255, 255, 255];
    probe.remove();
    return 0.299 * red + 0.587 * green + 0.114 * blue < 128 ? "brightness(0)" : "none";
  };

  // Apps wrap the theme colours in names of their own, such as --brand: var(--primary-color).
  const aliases = (doc, source) => {
    const names = [source];
    for (const sheet of doc.styleSheets) {
      for (const rule of sheet.cssRules) {
        if (!rule.selectorText?.includes(":root")) continue;
        for (const name of rule.style) {
          if (name.startsWith("--") && rule.style.getPropertyValue(name).includes(`var(${source}`)) names.push(name);
        }
      }
    }
    return names;
  };

  // A bar filled with the accent colour takes the bar of the theme, and the header of a dialog none. It gets no blur:
  // a menu inside a bar can be a fixed element, which a backdrop filter would trap and cut off. The page colour below
  // a translucent bar keeps scrolled content from showing through.
  const themeBar = (rule, onAccent) => {
    const dialog = rule.selectorText.includes("::part(");
    const text = `var(${dialog ? "--primary-text-color" : "--app-header-text-color"})`;
    for (const name of onAccent) rule.style.setProperty(name, text);
    if (dialog) {
      rule.style.setProperty("background", "none");
      return;
    }
    const colour = "var(--app-header-background-color)";
    const page = `var(${LIBRARY_VARIABLE}, var(--primary-background-color))`;
    rule.style.setProperty("background", `linear-gradient(${colour}, ${colour}), ${page}`);
    rule.style.setProperty("border-bottom", "var(--app-header-border-bottom, none)");
  };

  // Changing the rule itself keeps every later rule in force, such as the border of a selected card.
  const themeCard = ({ style }) => {
    style.setProperty("border-radius", `var(--ha-card-border-radius, ${style.getPropertyValue("border-radius")})`);
    style.setProperty("border-color", `var(--ha-card-border-color, var(${CARD_BORDER}))`);
  };

  // A button that an app draws itself takes the capsule of the buttons of Home Assistant if it has the corners of the
  // library. If it is only an outline in the line colour of the library, it becomes the secondary button of the theme.
  const themeButton = ({ style, selectorText }, outlined) => {
    const radius = style.getPropertyValue("border-radius");
    if (radius.startsWith("var(--wa-border-radius-")) {
      style.setProperty("border-radius", `var(--ha-button-border-radius, var(--ha-border-radius-pill, ${radius}))`);
    }
    const [name, hover] = selectorText.split(":");
    const line = style.getPropertyValue("border-color");
    if (!hover && line === `var(${CARD_BORDER})` && style.getPropertyValue("background") === "transparent") {
      outlined.add(name);
    }
    if (!outlined.has(name) || !line) return;
    style.setProperty("border-color", `var(--themes-button-secondary-border-color, ${line})`);
    const fill = hover ? "--themes-button-secondary-hover-background" : "--themes-button-secondary-background";
    style.setProperty("background", `var(${fill}, ${style.getPropertyValue("background")})`);
  };

  const restyle = (state, component) => {
    for (const { styleSheet: sheet } of component.elementStyles ?? []) {
      if (!sheet || state.sheets.has(sheet)) continue;
      state.sheets.add(sheet);
      const logos = [];
      const outlined = new Set();
      let editor = false;
      for (const rule of sheet.cssRules) {
        if (!rule.selectorText) continue;
        const selectors = rule.selectorText.split(",").map((selector) => selector.trim());
        const fill = rule.style.getPropertyValue("background") || rule.style.getPropertyValue("background-color");
        if (state.accent.some((name) => fill === `var(${name})`) && selectors.every((selector) => BAR.test(selector))) {
          themeBar(rule, state.onAccent);
          logos.push(...selectors.filter((selector) => !selector.includes("::part(")));
        } else if (selectors.every((selector) => CARD.test(selector))) {
          // A card takes its shape straight from the library. Panes that share the name wrap it in a setting.
          const shape = ["border", "border-radius"].map((name) => rule.style.getPropertyValue(name));
          if (shape.every((value) => value.startsWith("var(--wa-")) && shape[0].includes(CARD_BORDER)) themeCard(rule);
        } else if (selectors.every((selector) => BADGE.test(selector))) {
          // A ring in the accent colour lifts a badge off an accent bar, which the theme has replaced.
          const ring = rule.style.getPropertyValue("box-shadow");
          if (state.accent.some((name) => ring.includes(`var(${name})`))) rule.style.setProperty("box-shadow", "none");
        }
        if (selectors.length === 1 && BUTTON.test(selectors[0])) themeButton(rule, outlined);
        editor ||= rule.selectorText.includes(".cm-");
      }
      if (logos.length) {
        sheet.insertRule(`:is(${logos.join()}) img { filter: var(--nth-logo-filter, none); }`, sheet.cssRules.length);
      }
      if (editor) sheet.insertRule(EDITOR_RULE, sheet.cssRules.length);
    }
  };

  // The components that a page already shows; watchComponents() covers the later ones.
  const shownComponents = (view) => {
    const found = new Set();
    const collect = (root) => {
      for (const element of root.querySelectorAll("*")) {
        const component = element.localName.includes("-") && view.customElements.get(element.localName);
        if (component) found.add(component);
        if (element.shadowRoot) collect(element.shadowRoot);
      }
    };
    collect(view.document);
    return found;
  };

  // The library marks the mode with two classes on the page. The app may keep it in a property of its root element
  // too, for parts that draw their own colours, such as code editors. An app may set both again at any time.
  const followMode = (view) => {
    const { body, documentElement: { classList } } = view.document;
    const dark = isDark();
    if (!classList.contains("wa-dark") && !classList.contains("wa-light")) return;
    if (classList.contains("wa-dark") !== dark) classList.toggle("wa-dark", dark);
    if (classList.contains("wa-light") === dark) classList.toggle("wa-light", !dark);
    for (const app of body.children) {
      for (const name of app.constructor.elementProperties?.keys() ?? []) {
        if (MODE_PROPERTY.test(name) && app[name] === !dark) app[name] = dark;
      }
    }
  };

  // An app that asks for the preferred mode gets the one of Home Assistant. Only apps with the library do, because the
  // style rules of another app would still follow the browser.
  const themeQuery = (view, list, dark) => {
    const { get: nativeMatches } = Object.getOwnPropertyDescriptor(view.MediaQueryList.prototype, "matches");
    Object.defineProperty(list, "matches", {
      get: () => (usesLibrary(view) ? isDark() === dark : nativeMatches.call(list)),
    });
    // The first listener, so a change of the browser that Home Assistant does not follow never reaches the app.
    list.addEventListener("change", (event) => {
      if (event.matches !== list.matches) event.stopImmediatePropagation();
    });
  };

  // A component asks for its shadow root when it is first shown, before it applies its styles.
  const watchComponents = (view, state) => {
    const { prototype } = view.Element;
    const nativeAttachShadow = prototype.attachShadow;
    prototype.attachShadow = function attachShadow(init) {
      restyle(state, this.constructor);
      return nativeAttachShadow.call(this, init);
    };
  };

  // A frame keeps its first window when its page loads, so this runs before the scripts of the app.
  const prepare = (view) => {
    const known = windows.get(view);
    if (known) return known;
    const state = { active: false, sheets: new WeakSet(), lists: new Set(), dark: isDark() };
    windows.set(view, state);
    const nativeMatchMedia = view.matchMedia;
    view.matchMedia = function matchMedia(query) {
      const list = nativeMatchMedia.call(view, query);
      const [, scheme] = SCHEME_QUERY.exec(query) ?? [];
      if (scheme) {
        themeQuery(view, list, scheme === "dark");
        state.lists.add(list);
      }
      return list;
    };
    return state;
  };

  const activate = (view, state) => {
    state.active = true;
    state.accent = [...aliases(view.document, "--primary-color"), "--wa-color-brand-fill-loud"];
    state.onAccent = aliases(view.document, "--text-primary-color");
    for (const component of shownComponents(view)) restyle(state, component);
    watchComponents(view, state);
    new MutationObserver(() => followMode(view)).observe(view.document.documentElement, {
      attributes: true, attributeFilter: ["class"],
    });
  };

  addEventListener("nth-iframe-themed", ({ detail: { frame } }) => {
    const view = frame.contentWindow;
    const state = prepare(view);
    if (!usesLibrary(view)) return;
    const computed = getComputedStyle(document.documentElement);
    const { style } = view.document.documentElement;
    for (const [name, source] of Object.entries(VARIABLES)) {
      const value = computed.getPropertyValue(source).trim();
      if (value) style.setProperty(name, value);
      else style.removeProperty(name);
    }
    style.setProperty("--nth-logo-filter", logoFilter());
    view.document.body.style.fontFamily = "var(--wa-font-family-body)";
    if (!state.active) activate(view, state);
    followMode(view);
    const dark = isDark();
    if (state.dark !== dark) {
      state.dark = dark;
      for (const list of state.lists) {
        list.dispatchEvent(new view.MediaQueryListEvent("change", { matches: list.matches, media: list.media }));
      }
    }
  });
  // The scripts load in any order, so ask for the frames that were themed before this one.
  dispatchEvent(new CustomEvent("nth-iframe-theme-request"));
})();

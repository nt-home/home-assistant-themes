/**
 * Home Assistant Themes: app theme.
 *
 * Apps that Home Assistant shows in a frame get the theme colours from iframe-theme.js. Many use the component library
 * of Home Assistant, Web Awesome, with its default fonts, text sizes, corners and status colours, and take their light
 * or dark mode from the operating system. This module gives every such app the values and the mode of the active theme.
 * It knows no app by name: it finds the library by its variables, and bars, cards and code editors by their rules.
 * Other apps bring a light and a dark palette of their own. It finds these by their root variables, and gives them, the
 * component toolkit and the code editor of such an app the matching values of the theme.
 * Every value is one that Home Assistant itself uses, so it follows any theme, the standard one included. It reads
 * nothing from the network, leaves the settings an app stores untouched, and does not touch any other app.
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

  // What the words in the name of a palette variable say about its purpose.
  const WORDS = {
    ink: /^(text|foreground|fg|ink)$/,
    surface: /^(bg|background|surface|canvas)$/,
    line: /^(border|divider|outline|separator)$/,
    accent: /^(accent|primary|brand|link)$/,
    muted: /^(muted|secondary|tertiary|subtle|hint|faint|dim|placeholder|disabled)$/,
    other: /^(alt|hover|active|selected|secondary|muted|subtle)$/,
    page: /^(bg|background|body|page|main|app|base|primary)$/,
    tint: /^(emphasis|subtle|soft)$/,
    none: /^(shadow|scrim|overlay|backdrop)$/,
  };
  const AREAS = [
    [/^(sidebar|sidenav|drawer)$/, "--sidebar-background-color", "--sidebar-text-color"],
    [/^(nav|navbar|header|toolbar|topbar|appbar)$/, "--app-header-background-color", "--app-header-text-color"],
    [/^(modal|dialog)$/, "--ha-dialog-surface-background", "--primary-text-color"],
  ];
  const STATUS = [
    [/^(error|danger)$/, "--error-color"], [/^(warning|warn)$/, "--warning-color"],
    [/^success$/, "--success-color"], [/^info$/, "--info-color"],
  ];
  const ROOT = String.raw`(?::root|html)?`;
  const MODE_RULE = new RegExp(String.raw`^${ROOT}\[([\w-]+)=["']?(dark|light)["']?\]$`);
  const MODE_QUERY = /\(\s*prefers-color-scheme\s*:\s*(dark|light)\s*\)/;

  // The parts of an app with a palette that its variables do not reach. Each row names a part, and for its properties
  // the variable of the theme; of several variables, the first one that the theme sets is used. OFF and AUTO
  // lift a fixed look or height.
  const SHEET_ID = "nth-app-theme";
  const OFF = "none";
  const AUTO = "auto";
  const FILL = ["--ha-color-fill-primary-loud-resting", "--primary-color"];
  const CAPSULE = ["--ha-button-border-radius", "--ha-border-radius-pill"];
  const ENABLED = ":not(.disabled, [disabled])";
  const SOLID_BUTTON = `:is(.btn, .btn-large, .btn-small, .btn-floating)${ENABLED}`;
  const BASE_PARTS = [["body", { "font-family": ["--ha-font-family-body"] }]];
  // Materialize up to version 1, whose colours are fixed. Helper classes such as .red carry a meaning, so a control
  // with one takes the matching status colour.
  const TOOLKIT_PARTS = [
    ["nav", { "border-bottom": ["--app-header-border-bottom"], "box-shadow": [OFF] }],
    ["nav ul a:hover", { "background-color": ["--ha-color-fill-neutral-normal-hover"] }],
    [":is(.btn, .btn-large, .btn-small, .btn-flat)", { "border-radius": CAPSULE, "text-transform": [OFF] }],
    [SOLID_BUTTON, { "background-color": FILL, color: ["--ha-color-on-primary-loud", "--text-primary-color"] }],
    [`${SOLID_BUTTON}:hover`, { "background-color": ["--ha-color-fill-primary-loud-hover", "--primary-color"] }],
    [`.btn-flat${ENABLED}`, { color: ["--primary-color"] }],
    [`.btn-flat${ENABLED}:hover`, { "background-color": ["--ha-color-fill-neutral-normal-hover"] }],
    [`:is(.btn, .btn-large, .btn-small).red:not(.btn-floating)${ENABLED}`, {
      "background-color": ["--themes-button-destructive-background"], color: ["--themes-button-destructive-color"],
    }],
    [".red-text", { color: ["--error-color"] }],
    [".green-text", { color: ["--success-color"] }],
    [":is(.light-blue-text, .blue-text)", { color: ["--primary-color"] }],
    [".grey-text", { color: ["--secondary-text-color"] }],
    [".grey-text:is(.text-darken-3, .text-darken-4)", { color: ["--primary-text-color"] }],
    [".modal:not(.bottom-sheet)", {
      "border-radius": ["--ha-dialog-border-radius"], "box-shadow": ["--dialog-box-shadow"],
    }],
    [".dropdown-content", { "border-radius": ["--ha-border-radius-md"] }],
    [":is(.card, .card-panel, .collapsible)", { "border-radius": ["--ha-card-border-radius"] }],
    [".toast", { "border-radius": ["--themes-toast-border-radius"] }],
    [":is([type=checkbox], [type=radio]):not(:checked) + :is(label, span)::before", {
      "border-color": ["--secondary-text-color"],
    }],
    [".switch :checked + .lever::after", { "background-color": ["--primary-color"] }],
    [".progress > *", { "background-color": ["--primary-color"] }],
    [".spinner-layer", { "border-color": ["--primary-color"] }],
  ];
  // Rows with a fixed height would cut off text that has grown to the size of a caption.
  const ROW_PARTS = [
    [":is(.side-nav, .sidenav) li > a", { height: [AUTO], "padding-bottom": ["--ha-space-2"] }],
  ];
  // Ace adds its palette while it runs. Its parts and code colours follow the code editor of Home Assistant, but only
  // as a whole: a theme without code colours leaves the editor its own palette.
  const EDITOR_VARIABLE = "--codemirror-keyword";
  const EDITOR_PARTS = [
    [".ace_editor", {
      "background-color": ["--code-editor-background-color", "--card-background-color"],
      color: ["--primary-text-color"],
    }],
    [".ace_gutter", {
      "background-color": ["--code-editor-gutter-color", "--secondary-background-color"],
      color: ["--secondary-text-color"],
    }],
    [":is(.ace_active-line, .ace_gutter-active-line)", {
      "background-color": ["--ha-color-fill-neutral-normal-resting"],
    }],
    [".ace_selection", { "background-color": ["--ha-color-fill-primary-normal-hover"] }],
    [".ace_selected-word", { "border-color": ["--divider-color"] }],
    [".ace_print-margin", { "background-color": ["--divider-color"] }],
    [".ace_cursor", { color: ["--primary-color"] }],
    [":is(.ace_keyword, .ace_storage)", { color: [EDITOR_VARIABLE] }],
    [".ace_operator", { color: ["--codemirror-operator", EDITOR_VARIABLE] }],
    [".ace_constant", { color: ["--codemirror-atom"] }],
    [".ace_constant.ace_numeric", { color: ["--codemirror-number"] }],
    [".ace_string", { color: ["--codemirror-string"] }],
    [".ace_comment", { color: ["--codemirror-comment"] }],
    [":is(.ace_variable, .ace_identifier)", { color: ["--codemirror-variable"] }],
    [":is(.ace_support, .ace_entity)", { color: ["--codemirror-property"] }],
    [".ace_meta", { color: ["--codemirror-meta"] }],
    [".ace_tag", { color: ["--codemirror-def"] }],
    [".ace_invalid", { color: ["--error-color"] }],
  ];
  const EDITOR_CONTROLS = [
    // The editor measures one character for all, so only the code font may reach its text.
    [".ace_editor", { "font-family": ["--ha-font-family-code"] }],
    [".ace_search", { "background-color": ["--card-background-color"], color: ["--primary-text-color"] }],
    [".ace_search *", { "font-family": ["--ha-font-family-body"] }],
    [":is(.ace_searchbtn, .ace_button)", {
      "background-color": ["--themes-button-secondary-background", "--secondary-background-color"],
      color: ["--primary-text-color"], "border-color": ["--divider-color"],
    }],
    [":is(.ace_searchbtn, .ace_button):hover", {
      "background-color": ["--themes-button-secondary-hover-background", "--secondary-background-color"],
    }],
  ];

  // The least sizes of small text and of code. A theme without them leaves every size to the app.
  const CAPTION_SIZE = "--themes-app-caption-size";
  const CODE_SIZE = "--themes-app-code-size";
  const CAPTION_WEIGHT = "--ha-font-weight-normal";
  const FONT_SIZE = /^([\d.]+)(px|rem|em|%)$/;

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

  // A colour as Home Assistant computes it, or an empty text for a value that is no colour.
  const colourOf = (value) => {
    const probe = document.createElement("span");
    probe.style.display = "none";
    probe.style.color = value;
    if (!probe.style.color) return "";
    document.body.append(probe);
    const { color } = getComputedStyle(probe);
    probe.remove();
    return color;
  };

  const channels = (colour) => (colour.startsWith("rgb") ? colour.match(/[\d.]+/g).map(Number) : null);

  const brightness = ([red, green, blue]) => 0.299 * red + 0.587 * green + 0.114 * blue;

  // A logo made for an accent bar is light, so it turns black where the bar of the theme has dark text.
  const logoFilter = () => {
    const text = channels(colourOf("var(--app-header-text-color)"));
    return text && brightness(text) < 128 ? "brightness(0)" : "none";
  };

  // A browser refuses to show the rules of a style sheet from another host.
  const rulesOf = (sheet) => {
    try {
      return [...sheet.cssRules];
    } catch {
      return [];
    }
  };

  // Apps wrap the theme colours in names of their own, such as --brand: var(--primary-color).
  const aliases = (doc, source) => {
    const names = [source];
    for (const sheet of doc.styleSheets) {
      for (const rule of rulesOf(sheet)) {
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

  // The variable of the theme for a variable of a palette. The words of the name decide; where they name an area only,
  // the two modes tell a text, which is darker in the light mode, from a surface. An unclear name has no counterpart.
  const counterpart = (name, light, dark) => {
    // An app that uses a name of Home Assistant means the same value.
    if (getComputedStyle(document.documentElement).getPropertyValue(name).trim()) return name;
    const words = name.toLowerCase().split(/[-_]+/).filter(Boolean);
    const find = (pattern) => words.findIndex((word) => pattern.test(word));
    const has = (kind) => find(WORDS[kind]) >= 0;
    if (has("none")) return null;
    const [, status] = STATUS.find(([pattern]) => find(pattern) >= 0) ?? [];
    // A status with a surface, text or line of its own, such as --danger-bg, is a pair that belongs together.
    if (status) return words.length === 1 || words.at(-1) === "color" ? status : null;
    if (has("line")) return "--divider-color";
    const [, areaSurface, areaInk] = AREAS.find(([pattern]) => find(pattern) >= 0) ?? [];
    const plain = !has("ink") && !has("surface");
    if (plain && !areaSurface && has("accent")) return "--primary-color";
    const trend = brightness(light) - brightness(dark);
    if (has("ink") || (plain && areaInk && trend < 0)) {
      // --accent-text is the text on the accent colour. --text-primary is the main text, and so is --primary-text if it
      // is dark in the light mode and light in the dark one.
      const accent = find(WORDS.accent);
      const paired = accent >= 0 && accent < find(WORDS.ink);
      if (paired && has("tint")) return null;
      if (words.includes("on") || (paired && trend >= 0)) return "--text-primary-color";
      return areaInk ?? (has("muted") ? "--secondary-text-color" : "--primary-text-color");
    }
    if (!has("surface") && !(plain && areaSurface && trend > 0)) return null;
    const page = !words.includes("surface") && words.every((word) => WORDS.page.test(word));
    if (has("accent") && !page) return null;
    if (has("other")) return "--secondary-background-color";
    if (areaSurface) return areaSurface;
    return page ? "--primary-background-color" : "--card-background-color";
  };

  // An app has a palette if it declares literal colours on its root and declares them again for its other mode, with an
  // attribute such as [data-theme="dark"] or with the preference of the browser.
  const readPalette = (doc) => {
    const modes = { base: new Map(), light: new Map(), dark: new Map() };
    // A variable that refers to another one follows it already, as those of the iframe bridge do.
    const aliased = new Set();
    let attribute = null;
    let queried = false;
    const read = (rules, query) => {
      for (const rule of rules) {
        const [, preferred] = MODE_QUERY.exec(rule.media?.mediaText ?? "") ?? [];
        if (preferred) read(rulesOf(rule), preferred);
        queried ||= Boolean(preferred);
        for (const selector of rule.selectorText?.split(",").map((part) => part.trim()) ?? []) {
          const [, name, mode] = MODE_RULE.exec(selector) ?? [];
          if (!name && !/^(:root|html)(:not\([^()]*\))*$/.test(selector)) continue;
          attribute ??= name ?? null;
          const target = modes[mode ?? query ?? "base"];
          for (const key of rule.style) {
            const value = rule.style.getPropertyValue(key).trim();
            if (!key.startsWith("--") || !value) continue;
            if (value.includes("var(")) aliased.add(key);
            else target.set(key, value);
          }
        }
      }
    };
    for (const sheet of doc.styleSheets) read(rulesOf(sheet));
    const { base, light, dark } = modes;
    const names = new Map();
    for (const name of new Set([...light.keys(), ...dark.keys()])) {
      if (aliased.has(name)) continue;
      const pair = [light.get(name) ?? base.get(name), dark.get(name) ?? base.get(name)];
      const [bright, dim] = pair.map((value) => channels(colourOf(value ?? "")));
      const source = bright && dim && counterpart(name, bright, dim);
      if (source) names.set(name, source);
    }
    const sources = [...names.values()];
    const complete = ["-background", "-text-color"].every((kind) => sources.some((source) => source.includes(kind)));
    // Without its attribute an app shows its base palette, unless it asks for the preference of the browser.
    const plain = light.size && !dark.size ? "dark" : "light";
    return complete ? { names, attribute, plain: queried ? null : plain } : null;
  };

  // The style sheets of an app are complete before its first script runs, but not when its frame is still empty.
  // A complete page without a palette is searched again only when the theme or the mode changes.
  const paletteOf = (view, state, again = false) => {
    const { document: doc } = view;
    if (state.palette || !doc || usesLibrary(view) || (state.searched === doc && !again)) return state.palette;
    state.palette = readPalette(doc);
    if (doc.readyState === "complete") state.searched = doc;
    return state.palette;
  };

  // Surfaces of a theme can be translucent over its wallpaper, which a framed app does not have. Such a colour is laid
  // over the page colour, because the app draws its content below the surface.
  const solid = (computed, source) => {
    const colour = colourOf(computed.getPropertyValue(source).trim());
    const page = colourOf("var(--primary-background-color)");
    const [top, below] = [channels(colour), channels(page)];
    const alpha = top?.[3] ?? 1;
    if (alpha === 1 || !below) return colour;
    const mixed = below.slice(0, 3).map((channel, index) => Math.round(top[index] * alpha + channel * (1 - alpha)));
    return page.replace(/[\d.]+/g, (channel) => mixed.shift() ?? channel);
  };

  // A theme can leave out a surface or fill it with a gradient, which is no colour. The card and its text stand in.
  const themed = (computed, source) => {
    const standIn = source.includes("-text") ? "--primary-text-color" : "--card-background-color";
    return solid(computed, source) || solid(computed, standIn);
  };

  const paletteSheet = (view, computed) => {
    const read = (source) => computed.getPropertyValue(source).trim();
    const { Materialize, M } = view;
    const parts = [...BASE_PARTS, ...EDITOR_CONTROLS];
    if (Materialize || M?.Sidenav) parts.push(...TOOLKIT_PARTS, ...(read(CAPTION_SIZE) ? ROW_PARTS : []));
    if (read(EDITOR_VARIABLE)) parts.push(...EDITOR_PARTS);
    return parts.map(([selector, properties]) => {
      const declarations = Object.entries(properties).flatMap(([property, sources]) => {
        const value = sources.map((source) => ([OFF, AUTO].includes(source) ? source : read(source))).find(Boolean);
        return value ? [`${property}: ${value} !important;`] : [];
      });
      // Apps mark their own rules as important too, so an unused id lifts these above them.
      return declarations.length ? `html:not(#${SHEET_ID}) ${selector} { ${declarations.join(" ")} }` : "";
    }).join("\n");
  };

  // The app keeps its attribute as long as it shows the mode of Home Assistant anyway.
  const followAttribute = (view, state) => {
    const { attribute, plain } = state.palette;
    if (!attribute) return;
    const root = view.document.documentElement;
    const own = root.getAttribute(attribute);
    const wanted = isDark() ? "dark" : "light";
    const shown = own === "dark" || own === "light" ? own : plain ?? (state.prefersDark().matches ? "dark" : "light");
    if (shown === wanted) {
      // Another value than the one set here is a new choice of the app.
      if (own !== state.forced) delete state.own;
      return;
    }
    state.own = own;
    state.forced = wanted;
    root.setAttribute(attribute, wanted);
  };

  const atLeast = (name, size) => `max(${size}, var(${name}, ${size}))`;

  // Text that an app makes smaller than a caption grows to one. The rule itself changes, so larger text keeps its size
  // and later rules stay in force. Such text is a detail, so it takes the weight and colour of secondary text too.
  const raiseText = (view, state, rules) => {
    for (const rule of rules) {
      if (rule.cssRules?.length) raiseText(view, state, rulesOf(rule));
      const { style } = rule;
      const size = style?.getPropertyValue("font-size") ?? "";
      const [, amount, unit] = FONT_SIZE.exec(size) ?? [];
      if (!Number(amount)) continue;
      style.setProperty("font-size", atLeast(CAPTION_SIZE, size), style.getPropertyPriority("font-size"));
      const ink = /^var\((--[\w-]+)\)$/.exec(style.getPropertyValue("color"))?.[1];
      const base = unit === "px" ? 1 : parseFloat(view.getComputedStyle(view.document.body).fontSize);
      const pixels = Number(amount) * base / (unit === "%" ? 100 : 1);
      if (pixels >= state.caption) continue;
      style.setProperty("font-weight", `var(${CAPTION_WEIGHT})`, style.getPropertyPriority("font-weight"));
      if (state.palette.names.get(ink) !== "--primary-text-color") continue;
      style.setProperty("color", "var(--secondary-text-color)", style.getPropertyPriority("color"));
    }
  };

  // The editor writes a size that the user picks to its own style attribute, and has a fixed one before. It measures
  // its characters when it writes a size, so it has to measure them again to place the cursor.
  const raiseCode = (view, state) => {
    for (const editor of view.document.querySelectorAll(".ace_editor")) {
      if (state.editors.has(editor)) continue;
      state.editors.add(editor);
      const raise = () => {
        const size = editor.style.fontSize || view.getComputedStyle(editor).fontSize;
        if (!FONT_SIZE.test(size)) return;
        editor.style.fontSize = atLeast(CODE_SIZE, size);
        editor.env?.editor?.renderer?.updateFontSize?.();
      };
      raise();
      new MutationObserver(raise).observe(editor, { attributes: true, attributeFilter: ["style"] });
    }
  };

  // The size of a token in pixels, because the token is a calculation in the theme file.
  const pixelsOf = (computed, name) => {
    if (!computed.getPropertyValue(name).trim()) return 0;
    const probe = document.createElement("span");
    probe.style.display = "none";
    probe.style.fontSize = `var(${name})`;
    document.body.append(probe);
    const size = parseFloat(getComputedStyle(probe).fontSize);
    probe.remove();
    return size;
  };

  const themeSizes = (view, state, computed) => {
    const { documentElement: { style }, styleSheets, readyState } = view.document;
    const [caption, code] = [CAPTION_SIZE, CODE_SIZE].map((name) => {
      const size = pixelsOf(computed, name);
      if (size) style.setProperty(name, `${size}px`);
      else style.removeProperty(name);
      return size;
    });
    if (caption) style.setProperty(CAPTION_WEIGHT, computed.getPropertyValue(CAPTION_WEIGHT).trim());
    // The parts and the style sheets of the page are complete only now.
    if (readyState !== "complete") return;
    if (code) raiseCode(view, state);
    if (!caption || state.raised) return;
    state.raised = true;
    state.caption = caption;
    for (const sheet of styleSheets) if (sheet.ownerNode?.id !== SHEET_ID) raiseText(view, state, rulesOf(sheet));
  };

  const themePalette = (view, state) => {
    const { documentElement: root, head } = view.document;
    const computed = getComputedStyle(document.documentElement);
    for (const [name, source] of state.palette.names) {
      const value = themed(computed, source);
      if (value) root.style.setProperty(name, value);
      else root.style.removeProperty(name);
    }
    let sheet = view.document.getElementById(SHEET_ID);
    if (!sheet) {
      sheet = view.document.createElement("style");
      sheet.id = SHEET_ID;
      (head ?? root).append(sheet);
    }
    sheet.textContent = paletteSheet(view, computed);
    themeSizes(view, state, computed);
    if (state.active) return;
    state.active = true;
    if (!state.palette.attribute) return;
    state.scheme = state.prefersDark();
    state.scheme.addEventListener("change", () => followAttribute(view, state));
    new MutationObserver(() => followAttribute(view, state)).observe(root, {
      attributes: true, attributeFilter: [state.palette.attribute],
    });
  };

  // An app that asks for the preferred mode gets the one of Home Assistant. Only recognised apps do, because the
  // style rules of another app would still follow the browser.
  const themeQuery = (view, state, list, dark) => {
    const { get: nativeMatches } = Object.getOwnPropertyDescriptor(view.MediaQueryList.prototype, "matches");
    Object.defineProperty(list, "matches", {
      get: () => (usesLibrary(view) || paletteOf(view, state) ? isDark() === dark : nativeMatches.call(list)),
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
    const nativeMatchMedia = view.matchMedia;
    const state = {
      active: false, sheets: new WeakSet(), lists: new Set(), dark: isDark(), palette: null,
      searched: null, scheme: null, raised: false, editors: new WeakSet(),
      // Asked anew each time, because a list made in the empty frame does not follow the page that loads into it.
      prefersDark: () => nativeMatchMedia.call(view, "(prefers-color-scheme: dark)"),
    };
    windows.set(view, state);
    view.matchMedia = function matchMedia(query) {
      const list = nativeMatchMedia.call(view, query);
      const [, scheme] = SCHEME_QUERY.exec(query) ?? [];
      if (scheme) {
        themeQuery(view, state, list, scheme === "dark");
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

  const themeLibrary = (view, state) => {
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
  };

  const announceMode = (view, state) => {
    const dark = isDark();
    if (state.dark === dark) return;
    state.dark = dark;
    for (const list of state.lists) {
      list.dispatchEvent(new view.MediaQueryListEvent("change", { matches: list.matches, media: list.media }));
    }
  };

  // An app reads its own attribute when the mode changes, so it gets its own value back before it hears of the change.
  const restoreAttribute = ({ document: { documentElement: root } }, state) => {
    const { palette: { attribute }, own, dark } = state;
    if (own === undefined || dark === isDark()) return;
    if (own === null) root.removeAttribute(attribute);
    else root.setAttribute(attribute, own);
    delete state.own;
  };

  addEventListener("nth-iframe-themed", ({ detail: { frame } }) => {
    const view = frame.contentWindow;
    const state = prepare(view);
    if (usesLibrary(view)) {
      themeLibrary(view, state);
      announceMode(view, state);
    } else if (paletteOf(view, state, true)) {
      themePalette(view, state);
      restoreAttribute(view, state);
      announceMode(view, state);
      followAttribute(view, state);
    }
  });
  // The scripts load in any order, so ask for the frames that were themed before this one.
  dispatchEvent(new CustomEvent("nth-iframe-theme-request"));
})();

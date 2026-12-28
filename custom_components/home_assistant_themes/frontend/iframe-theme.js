/**
 * Home Assistant Themes: iframe theme bridge.
 *
 * Home Assistant themes are CSS custom properties set on the page, so they stop at the border of an
 * iframe. Add-on panels (ingress) and panel_iframe pages are same-origin iframes that Home Assistant
 * itself sandboxes with allow-same-origin. This module copies the active theme variables into each
 * such iframe and maps them onto the variable names common UI toolkits read. It reads nothing from
 * the network, writes only custom properties and one fixed stylesheet, and skips cross-origin frames.
 */
(() => {
  const STYLE_ID = "nth-iframe-theme";
  const KEY_VARIABLES = [
    "primary-color", "accent-color", "primary-background-color", "secondary-background-color",
    "card-background-color", "primary-text-color", "secondary-text-color", "text-primary-color",
    "disabled-text-color", "divider-color", "outline-color", "error-color", "warning-color",
    "success-color", "info-color", "state-active-color",
  ];
  // Only colour tokens cross the border: every other theme variable is a layout input of the page's
  // own components, and copying it breaks that page's layout.
  const COLOUR_VARIABLE = /^--(primary|accent|secondary|card|text|disabled|divider|outline|error|warning|success|info|state-active)[a-z0-9-]*-color$/;
  const BRIDGE_CSS = `
    :root {
      --mdc-theme-primary: var(--primary-color);
      --mdc-theme-secondary: var(--accent-color);
      --mdc-theme-background: var(--primary-background-color);
      --mdc-theme-surface: var(--card-background-color);
      --mdc-theme-on-surface: var(--primary-text-color);
      --mdc-theme-on-primary: var(--text-primary-color);
      --mdc-theme-text-primary-on-background: var(--primary-text-color);
      --mdc-theme-text-secondary-on-background: var(--secondary-text-color);
      --bs-body-bg: var(--primary-background-color);
      --bs-body-color: var(--primary-text-color);
      --bs-primary: var(--primary-color);
      --bs-secondary: var(--accent-color);
      --bs-border-color: var(--divider-color);
      --bs-link-color: var(--primary-color);
      --bs-danger: var(--error-color);
      --bs-warning: var(--warning-color);
      --bs-success: var(--success-color);
      --color-base-100: var(--card-background-color);
      --color-base-200: var(--primary-background-color);
      --color-base-300: var(--divider-color);
      --color-base-content: var(--primary-text-color);
      --color-primary: var(--primary-color);
      --color-primary-content: var(--text-primary-color);
      --color-secondary: var(--accent-color);
      --color-error: var(--error-color);
      --color-warning: var(--warning-color);
      --color-success: var(--success-color);
      --color-info: var(--info-color);
    }
    html, body {
      background-color: var(--primary-background-color) !important;
      color: var(--primary-text-color) !important;
    }
  `;

  const known = new WeakSet();
  const frames = new Set();
  const applied = new WeakMap();
  const observed = new WeakSet();
  let pending = false;

  const themeVariables = () => {
    const root = document.documentElement;
    const computed = getComputedStyle(root);
    const values = new Map();
    for (const name of KEY_VARIABLES) {
      const value = computed.getPropertyValue(`--${name}`).trim();
      if (value) values.set(`--${name}`, value);
    }
    for (const name of root.style) {
      if (COLOUR_VARIABLE.test(name)) values.set(name, root.style.getPropertyValue(name));
    }
    return values;
  };

  const sameOriginDocument = (frame) => {
    try {
      return frame.contentDocument?.documentElement ? frame.contentDocument : null;
    } catch {
      return null;
    }
  };

  const apply = (frame) => {
    const doc = sameOriginDocument(frame);
    if (!doc) return;
    const style = doc.documentElement.style;
    const values = themeVariables();
    for (const name of applied.get(frame) ?? []) {
      if (!values.has(name)) style.removeProperty(name);
    }
    for (const [name, value] of values) style.setProperty(name, value);
    // Home Assistant declares its mode in a meta tag. The frame element carries it too, because browsers may take the
    // dark mode preference of a framed page from there.
    const scheme = document.querySelector("meta[name=color-scheme]")?.content || "normal";
    style.setProperty("color-scheme", scheme);
    frame.style.colorScheme = scheme;
    applied.set(frame, new Set(values.keys()));
    let sheet = doc.getElementById(STYLE_ID);
    if (!sheet) {
      sheet = doc.createElement("style");
      sheet.id = STYLE_ID;
      sheet.textContent = BRIDGE_CSS;
      (doc.head ?? doc.documentElement).appendChild(sheet);
    }
    dispatchEvent(new CustomEvent("nth-iframe-themed", { detail: { frame } }));
  };

  const syncAll = () => {
    pending = false;
    for (const frame of frames) {
      if (frame.isConnected) apply(frame);
      else frames.delete(frame);
    }
  };

  const scheduleSync = () => {
    if (pending) return;
    pending = true;
    requestAnimationFrame(syncAll);
  };

  // Dropping detached frames here keeps closed add-on pages from piling up until the next theme change.
  const attach = (frame) => {
    for (const other of frames) if (!other.isConnected) frames.delete(other);
    frames.add(frame);
    apply(frame);
  };

  const track = (frame) => {
    if (known.has(frame)) return;
    known.add(frame);
    // A re-attached frame loads again, so its load event puts it back on the list.
    frame.addEventListener("load", () => attach(frame));
    attach(frame);
  };

  const collect = (node) => {
    if (node.nodeType === Node.DOCUMENT_NODE) return collect(node.documentElement);
    if (node.nodeType !== Node.ELEMENT_NODE && node.nodeType !== Node.DOCUMENT_FRAGMENT_NODE) return;
    if (node instanceof HTMLIFrameElement) track(node);
    if (node.shadowRoot) watch(node.shadowRoot);
    for (const child of node.querySelectorAll("*")) {
      if (child instanceof HTMLIFrameElement) track(child);
      if (child.shadowRoot) watch(child.shadowRoot);
    }
  };

  const watch = (root) => {
    if (observed.has(root)) return;
    observed.add(root);
    new MutationObserver((records) => {
      for (const record of records) record.addedNodes.forEach(collect);
    }).observe(root, { childList: true, subtree: true });
    collect(root);
  };

  const nativeAttachShadow = Element.prototype.attachShadow;
  Element.prototype.attachShadow = function attachShadow(init) {
    const shadow = nativeAttachShadow.call(this, init);
    watch(shadow);
    return shadow;
  };

  new MutationObserver(scheduleSync).observe(document.documentElement, {
    attributes: true,
    attributeFilter: ["style", "class"],
  });
  addEventListener("nth-iframe-theme-request", syncAll);
  watch(document);
})();

/**
 * Home Assistant Themes: view strategy of the optional Security dashboard.
 *
 * The view is the one that Home Assistant generates for its own Security dashboard, with its
 * favourites, active alerts, areas and activity. This module adds what that view lacks: the latest
 * alert images and live pictures of the cameras, motion and other security sensors, and everything
 * that carries a label chosen in the options. It only builds card configurations from the entities
 * that the page already knows; every card it uses ships with Home Assistant. The module only
 * defines two elements, which nothing uses while the dashboard is switched off.
 */
(() => {
  const VIEW_STRATEGY = "ll-strategy-view-nthome-security";
  const ALERTS_CARD = "nthome-latest-alerts";
  const NATIVE_STRATEGY = "security-view-strategy";
  // Loaded again after an update or a reload of the integration: an element can be defined only once.
  if (customElements.get(VIEW_STRATEGY)) return;

  const TRANSLATIONS = "component.home_assistant_themes.selector.security_dashboard.options";
  const NATIVE_TIMEOUT_MS = 5000;
  const MAX_ALERTS = 6;
  const HOURS_TO_SHOW = 24;
  // Kinds of entity that the native dashboard leaves out; null accepts every device class.
  const EXTRA_KINDS = new Map([
    ["binary_sensor", ["motion", "occupancy", "sound", "vibration"]],
    ["event", ["doorbell", "motion"]],
    ["siren", null],
  ]);
  // A device with one of these takes pictures because something happened, so its images are alerts.
  const CAMERA_SIGNS = new Map([
    ["binary_sensor", ["motion", "occupancy"]],
    ["camera", null],
    ["event", ["doorbell", "motion"]],
  ]);

  let helpers;

  const domainOf = (entityId) => entityId.split(".", 1)[0];

  const isKind = (kinds, stateObj) => {
    const classes = kinds.get(domainOf(stateObj.entity_id));
    return classes === null || Boolean(classes?.includes(stateObj.attributes.device_class));
  };

  const byName = (a, b) =>
    (a.attributes.friendly_name ?? a.entity_id).localeCompare(b.attributes.friendly_name ?? b.entity_id);

  /** Sort the visible entities of the home into cameras, alert images and other security entities. */
  const discover = (hass, labels) => {
    const chosen = new Set(labels);
    const hasLabel = (entry) => Boolean(entry?.labels?.some((label) => chosen.has(label)));
    const visible = Object.values(hass.states).filter((stateObj) => !hass.entities[stateObj.entity_id]?.hidden);
    const deviceOf = (stateObj) => hass.entities[stateObj.entity_id]?.device_id;
    const cameraDevices = new Set(visible.filter((stateObj) => isKind(CAMERA_SIGNS, stateObj)).map(deviceOf));
    cameraDevices.delete(undefined);
    cameraDevices.delete(null);

    const found = { cameras: [], images: [], others: [] };
    for (const stateObj of visible.sort(byName)) {
      const entity = hass.entities[stateObj.entity_id];
      const device = hass.devices[entity?.device_id];
      const area = hass.areas[entity?.area_id ?? device?.area_id];
      // Settings and diagnostics of a labelled device or area stay out unless they carry the label themselves.
      if (entity?.entity_category && !hasLabel(entity)) continue;
      const labelled = hasLabel(entity) || hasLabel(device) || hasLabel(area);
      const domain = domainOf(stateObj.entity_id);
      if (domain === "camera") found.cameras.push(stateObj.entity_id);
      else if (domain === "image") {
        if (labelled || cameraDevices.has(entity?.device_id)) found.images.push(stateObj.entity_id);
      } else if (labelled || isKind(EXTRA_KINDS, stateObj)) found.others.push(stateObj.entity_id);
    }
    return found;
  };

  /** Return the native strategy, or undefined if this Home Assistant version no longer offers it. */
  const loadNativeStrategy = () => {
    // The strategy comes with the summary card of the Home dashboard, so asking for that card loads it.
    helpers.createCardElement({ type: "home-summary", summary: "security" });
    return Promise.race([
      customElements.whenDefined(NATIVE_STRATEGY),
      new Promise((resolve) => {
        setTimeout(resolve, NATIVE_TIMEOUT_MS);
      }),
    ]);
  };

  /** Generate the native Security view with the favourites and alerts saved in its own editor. */
  const generateNativeView = async (hass) => {
    const [strategy, saved] = await Promise.all([
      loadNativeStrategy(),
      hass.callWS({ type: "frontend/get_system_data", key: "security" }).catch(() => undefined),
    ]);
    if (!strategy) {
      console.warn("Home Assistant Themes: the native Security view is not available, showing the additions only");
      return {};
    }
    return strategy.generate(
      {
        type: "security",
        alert_entities: saved?.value?.alert_entities,
        favorite_entities: saved?.value?.favorite_entities,
      },
      hass,
    );
  };

  const section = (heading, icon, cards) => ({
    type: "grid",
    column_span: 2,
    cards: [{ type: "heading", heading, heading_style: "title", icon }, ...cards],
  });

  const cameraCard = (entity) => ({
    type: "picture-entity",
    entity,
    camera_view: "auto",
    show_state: false,
    grid_options: { columns: 6, rows: 3 },
  });

  const tileCard = (entity) => ({ type: "tile", entity, state_content: ["state", "area_name"] });

  /** An image without a caption, and a tile below it that names the camera and says how long ago it was. */
  const alertCard = (entity) => ({
    type: "vertical-stack",
    cards: [
      { type: "picture-entity", entity, aspect_ratio: "16:9", show_name: false, show_state: false },
      { type: "tile", entity, state_content: ["state", "area_name"] },
    ],
  });

  /** Drop the cameras of the native sections, which have a section of their own, and headings left without cards. */
  const withoutCameras = (sections) =>
    sections
      .map((item) => ({
        ...item,
        cards: (item.cards ?? [])
          .filter((card) => !card.entity || domainOf(card.entity) !== "camera")
          .filter((card, index, cards) => {
            const next = cards[index + 1];
            return index === 0 || card.type !== "heading" || (next && next.type !== "heading");
          }),
      }))
      .filter(({ cards }) => cards.some((card) => card.type !== "heading"));

  const entitiesOf = (sections) =>
    sections.flatMap(({ cards = [] }) => cards.map((card) => card.entity)).filter(Boolean);

  /** Return the native side column with the added entities in its Activity card. */
  const sidebarWithActivity = (hass, sidebar, shown, added) => {
    const isActivity = (card) => card.type === "logbook";
    const sections = sidebar?.sections ?? [];
    if (sections.some(({ cards = [] }) => cards.some(isActivity))) {
      const extend = (card) =>
        isActivity(card)
          ? { ...card, target: { ...card.target, entity_id: [...new Set([...card.target.entity_id, ...added])] } }
          : card;
      return { ...sidebar, sections: sections.map((item) => ({ ...item, cards: item.cards?.map(extend) })) };
    }
    const activity = [...new Set([...shown, ...added])];
    if (!activity.length || !hass.config.components.includes("logbook")) return sidebar;
    const text = (key) => hass.localize(`ui.panel.lovelace.strategy.security.${key}`);
    return {
      content_label: text("devices"),
      sidebar_label: text("activity"),
      sections: [
        ...sections,
        {
          type: "grid",
          cards: [
            { type: "heading", heading: text("activity"), heading_style: "title" },
            {
              type: "logbook",
              target: { entity_id: activity },
              hours_to_show: HOURS_TO_SHOW,
              grid_options: { columns: 12 },
            },
          ],
        },
      ],
    };
  };

  class SecurityViewStrategy extends HTMLElement {
    static async generate(config, hass) {
      helpers = await window.loadCardHelpers();
      const [localize, native] = await Promise.all([
        hass.loadBackendTranslation("selector", "home_assistant_themes"),
        generateNativeView(hass),
      ]);
      const text = (key) => localize(`${TRANSLATIONS}.${key}`);
      const nativeSections = withoutCameras(native.sections ?? []);
      const shown = entitiesOf(nativeSections);
      const { cameras, images, others } = discover(hass, config.labels ?? []);
      const added = others.filter((entityId) => !shown.includes(entityId));

      const sections = [];
      if (images.length) {
        const card = { type: `custom:${ALERTS_CARD}`, entities: images, empty_text: text("no_alerts") };
        sections.push(section(text("latest_alerts"), "mdi:image-multiple", [card]));
      }
      if (cameras.length) sections.push(section(text("cameras"), "mdi:cctv", cameras.map(cameraCard)));
      sections.push(...nativeSections);
      if (added.length) sections.push(section(text("other_sensors"), "mdi:motion-sensor", added.map(tileCard)));

      const sidebar = sidebarWithActivity(hass, native.sidebar, [...shown, ...cameras], added);
      return { type: "sections", max_columns: 3, ...native, sections, ...(sidebar && { sidebar }) };
    }
  }

  /**
   * Show the newest images first, in a native grid of native picture cards.
   *
   * The state of an image entity is the time of its last image. The order changes with every alert,
   * so it is kept here: generating the whole view again would restart every camera stream.
   */
  class LatestAlertsCard extends HTMLElement {
    setConfig(config) {
      if (!Array.isArray(config.entities)) throw new Error("entities must be a list");
      this._config = config;
      this._order = undefined;
    }

    set hass(hass) {
      const latest = this._config.entities
        .map((entityId) => [entityId, Date.parse(hass.states[entityId]?.state)])
        .filter(([, time]) => !Number.isNaN(time))
        .sort(([, a], [, b]) => b - a)
        .slice(0, MAX_ALERTS)
        .map(([entityId]) => entityId);
      const order = latest.join();
      if (order !== this._order) {
        this._order = order;
        this._content = helpers.createCardElement(this._contentConfig(latest));
        this.replaceChildren(this._content);
      }
      this._content.hass = hass;
    }

    _contentConfig(entities) {
      if (!entities.length) return { type: "markdown", content: this._config.empty_text, text_only: true };
      return {
        type: "grid",
        columns: Math.min(entities.length, 2),
        square: false,
        cards: entities.map(alertCard),
      };
    }

    getCardSize() {
      return MAX_ALERTS;
    }

    getGridOptions() {
      return { columns: "full" };
    }
  }

  customElements.define(ALERTS_CARD, LatestAlertsCard);
  customElements.define(VIEW_STRATEGY, SecurityViewStrategy);
})();

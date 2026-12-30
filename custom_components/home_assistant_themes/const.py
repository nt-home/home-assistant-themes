"""Constants for the Home Assistant Themes integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "home_assistant_themes"
LOGGER_NAME: Final = "custom_components.home_assistant_themes"

CONF_THEME: Final = "theme"
THEME_DEFAULT: Final = "default"
THEME_NONE: Final = "none"
CONF_DASHBOARDS: Final = "dashboards"
CONF_ENABLED: Final = "enabled"

FRONTEND_DOMAIN: Final = "frontend"
SERVICE_RELOAD_THEMES: Final = "reload_themes"
SERVICE_SET_THEME: Final = "set_theme"
ATTR_NAME: Final = "name"
ATTR_NAME_DARK: Final = "name_dark"
USER_DATA_THEME: Final = "theme"
USER_THEME_KEY: Final = "theme"
USER_THEME_COLOR_KEYS: Final = ("primaryColor", "accentColor")
SERVICE_TIMEOUT_SECONDS: Final = 10

THEMES_DIR_NAME: Final = "themes"
PACKAGED_THEMES_DIR_NAME: Final = "themes"
PACK_SUFFIX: Final = ".yaml"
PACKAGED_DASHBOARDS_DIR_NAME: Final = "dashboards"
DASHBOARD_URL_PREFIX: Final = "nthome-"

SCRIPTS_DIR_NAME: Final = "frontend"
SCRIPT_FILE_NAMES: Final = ("app-theme.js", "iframe-theme.js", "theme-fonts.js")
SCRIPTS_URL: Final = f"/{DOMAIN}/"
DATA_SCRIPT_PATHS: Final = f"{DOMAIN}_script_paths"

ISSUE_THEMES_NOT_LOADED: Final = "themes_not_loaded"
ISSUE_DASHBOARDS_NOT_SHOWN: Final = "dashboards_not_shown"

EVENT_INTERFACE_CHANGED: Final = f"{DOMAIN}_event"
ATTR_TYPE: Final = "type"
ATTR_THEME: Final = "theme"
ATTR_PREVIOUS_THEME: Final = "previous_theme"
ATTR_DASHBOARD: Final = "dashboard"
ATTR_TITLE: Final = "title"
ATTR_URL_PATH: Final = "url_path"
TYPE_THEME_CHANGED: Final = "theme_changed"
TYPE_DASHBOARD_ENABLED: Final = "dashboard_enabled"
TYPE_DASHBOARD_DISABLED: Final = "dashboard_disabled"

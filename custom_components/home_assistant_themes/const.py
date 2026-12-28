"""Constants for the Home Assistant Themes integration."""

from __future__ import annotations

from typing import Final

DOMAIN: Final = "home_assistant_themes"
LOGGER_NAME: Final = "custom_components.home_assistant_themes"

CONF_THEME: Final = "theme"
THEME_DEFAULT: Final = "default"
THEME_NONE: Final = "none"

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

SCRIPTS_DIR_NAME: Final = "frontend"
SCRIPT_FILE_NAMES: Final = ("app-theme.js", "iframe-theme.js", "theme-fonts.js")
SCRIPTS_URL: Final = f"/{DOMAIN}/"
DATA_SCRIPT_PATHS: Final = f"{DOMAIN}_script_paths"

ISSUE_THEMES_NOT_LOADED: Final = "themes_not_loaded"

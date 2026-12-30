"""Size and length limits for theme files (PF-001, PF-009, TH-019) and dashboard files (DSH-R01 to DSH-R07)."""

from __future__ import annotations

from typing import Final

MAX_FILE_BYTES: Final = 256 * 1024
MAX_THEME_BYTES: Final = 64 * 1024
MAX_INLINE_IMAGE_BYTES: Final = 16 * 1024
MAX_THEME_NAME_LENGTH: Final = 32
MAX_PACK_ID_LENGTH: Final = 32
MAX_DASHBOARD_TITLE_LENGTH: Final = 64
MAX_DASHBOARD_DEPTH: Final = 64

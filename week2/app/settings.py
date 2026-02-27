"""Simple configuration container.

We intentionally avoid depending on ``pydantic`` here because recent
releases moved ``BaseSettings`` into a separate package and the original
import now raises a runtime error unless ``pydantic-settings`` is installed.
Given that the only setting we currently need is the database path, it's
simpler to read the value directly from the environment.
"""

from __future__ import annotations

import os
from typing import Optional


class Settings:
    # optionally override the location of the SQLite file
    database_path: Optional[str] = None


settings = Settings()
settings.database_path = os.getenv("DATABASE_PATH")

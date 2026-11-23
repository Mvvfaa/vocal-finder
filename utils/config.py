from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    youtube_api_key: str
    brave_api_key: str
    database_path: str


def get_config() -> Config:
    load_dotenv()
    project_root = Path(__file__).resolve().parent.parent
    return Config(
        youtube_api_key=os.getenv("YOUTUBE_API_KEY", "").strip(),
        brave_api_key=os.getenv("BRAVE_API_KEY", "").strip(),
        database_path=str(project_root / "vocal_finder.db"),
    )

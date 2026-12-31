"""Environment-based configuration. Never read env vars at import time elsewhere."""

from __future__ import annotations

import os
from dataclasses import dataclass, field

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    token: str | None = None
    log_webhook_url: str | None = None
    reddit_client_id: str | None = None
    reddit_client_secret: str | None = None
    owner_ids: frozenset[int] = field(default_factory=frozenset)

    @classmethod
    def from_env(cls) -> Settings:
        load_dotenv()
        owner_ids = frozenset(
            int(part) for part in os.environ.get("OWNER_IDS", "").split(",") if part.strip()
        )
        return cls(
            token=os.environ.get("DISCORD_TOKEN") or None,
            log_webhook_url=os.environ.get("LOG_WEBHOOK_URL") or None,
            reddit_client_id=os.environ.get("REDDIT_CLIENT_ID") or None,
            reddit_client_secret=os.environ.get("REDDIT_CLIENT_SECRET") or None,
            owner_ids=owner_ids,
        )

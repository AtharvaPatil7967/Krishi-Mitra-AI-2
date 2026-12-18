import os
from pathlib import Path
import re
from typing import Literal
from urllib.parse import urlsplit

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="KM_", env_file=Path(__file__).resolve().parents[3] / ".env",
        env_file_encoding="utf-8", extra="ignore", hide_input_in_errors=True,
    )
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    trusted_hosts: list[str] = ["localhost", "127.0.0.1"]
    docs_enabled: bool = True
    database_url: str | None = Field(default=None, repr=False)
    farm_database_url: str | None = Field(default=None, repr=False)
    farm_secure_cookie: bool = False
    data_gov_api_key: str | None = Field(default=None, repr=False)
    vision_prewarm: bool = True
    weather_cache_seconds: int = 900
    weather_provider: Literal["disabled", "live"] = "disabled"
    mandi_license: str | None = None

    @field_validator('trusted_hosts')
    @classmethod
    def concrete_hosts(cls, values):
        if not values or any(not re.fullmatch(r'[a-z0-9]+(?:[.-][a-z0-9]+)*', v) for v in values):
            raise ValueError('Configure explicit lowercase hostnames or IPv4 addresses.')
        return values

    @field_validator('cors_origins')
    @classmethod
    def concrete_origins(cls, values):
        for value in values:
            url = urlsplit(value)
            if (url.scheme not in ('https', 'http') or not url.hostname or url.username is not None
                    or url.password is not None or url.path or url.query or url.fragment
                    or '*' in value or any(c.isspace() for c in value)
                    or (url.scheme == 'http' and url.hostname not in ('localhost', '127.0.0.1', '::1'))):
                raise ValueError('Configure explicit HTTPS origins or local development HTTP origins.')
            _ = url.port
        return values

    @model_validator(mode='after')
    def check_worker_count(self):
        if os.environ.get('WEB_CONCURRENCY', '1') != '1':
            raise ValueError('Local session storage requires one backend worker.')
        return self

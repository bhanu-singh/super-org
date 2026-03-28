"""Execution bridge settings (environment / .env)."""

from __future__ import annotations

from pathlib import Path

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        populate_by_name=True,
    )

    data_dir: Path = Field(validation_alias="DATA_DIR")
    database_url: str = Field(validation_alias="DATABASE_URL")
    redis_url: str = Field(validation_alias="REDIS_URL")
    event_bus_redis_url: str = Field(validation_alias="EVENT_BUS_REDIS_URL")
    memory_broker_url: str = Field(validation_alias="MEMORY_BROKER_URL")
    policy_engine_url: str = Field(validation_alias="POLICY_ENGINE_URL")
    eval_engine_url: str = Field(validation_alias="EVAL_ENGINE_URL")
    adaptor_api_key: str | None = Field(default=None, validation_alias="ADAPTOR_API_KEY")

    @field_validator("adaptor_api_key", mode="before")
    @classmethod
    def _empty_api_key_to_none(cls, v: object) -> object:
        if v == "":
            return None
        return v


def get_settings() -> Settings:
    return Settings()

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""
    supabase_key_mode: str = "service_role"
    # Google Maps Platform key (Routes + Places + Embed). Backend only.
    api_gmaps: str = ""
    # Anthropic Claude — emergency hospital priority ranking.
    anthropic_api_key: str = ""
    anthropic_model: str = "claude-haiku-5-5"
    frontend_origin: str = "http://127.0.0.1:5173"
    host: str = "127.0.0.1"
    port: int = 8000

    @property
    def clean_url(self) -> str:
        return (self.supabase_url or "").strip()

    @property
    def supabase_key(self) -> str:
        if self.supabase_key_mode == "anon":
            return (self.supabase_anon_key or "").strip()
        return (
            (self.supabase_service_role_key or "").strip()
            or (self.supabase_anon_key or "").strip()
        )

    @property
    def supabase_configured(self) -> bool:
        return bool(self.clean_url and self.supabase_key)

    @property
    def google_maps_key(self) -> str:
        return (self.api_gmaps or "").strip()

    @property
    def google_maps_configured(self) -> bool:
        return bool(self.google_maps_key)

    @property
    def anthropic_api_key_clean(self) -> str:
        return (self.anthropic_api_key or "").strip()

    @property
    def anthropic_model_clean(self) -> str:
        return (self.anthropic_model or "claude-haiku-5-5").strip() or "claude-haiku-5-5"

    @property
    def anthropic_configured(self) -> bool:
        return bool(self.anthropic_api_key_clean)


@lru_cache
def get_settings() -> Settings:
    return Settings()

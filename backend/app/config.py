from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ---- Gemini (existing provider, keys never logged or exposed) ----
    gemini_api_key: str = ""
    # Optional additional Gemini keys (free-tier quota is per key; the AI layer
    # rotates to these when the primary key is rate-limited).
    gemini_api_key_2: str = ""
    gemini_api_key_3: str = ""
    gemini_model: str = "gemini-flash-latest"
    # Free-tier quota is tracked per model. When the primary model is
    # rate-limited (429) or unavailable for this key (404), calls are retried
    # once on this second real Gemini model (has its own quota pool).
    # Set to empty string to disable the fallback.
    gemini_fallback_model: str = "gemini-flash-lite-latest"

    # ---- Groq (inference provider; key supplied via env / server config) ----
    groq_api_key: str = ""
    # Production-tier Groq models (see console.groq.com/docs/models).
    groq_model: str = "openai/gpt-oss-120b"
    groq_fallback_model: str = "openai/gpt-oss-20b"
    # Vision-capable Groq model, used only if vision tasks are routed to Groq.
    groq_vision_model: str = "qwen/qwen3.8-27b"

    # ---- Routing policy (predictable, configurable — never random) ----
    # auto   -> per-task routing table (Gemini for reasoning/vision, Groq for
    #           fast light tasks); see app.services.ai.router
    # groq / gemini -> force that provider as primary for every task
    ai_primary_provider: str = "auto"
    # auto  -> the other provider; none -> disable fallback; groq/gemini -> force
    ai_fallback_provider: str = "auto"
    # Seconds a provider is skipped after a transient failure (rate limit,
    # timeout) so requests do not pay a double-latency penalty.
    ai_cooldown_seconds: int = 30

    # ---- Generic ----
    database_url: str = "sqlite:///./scope.db"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    class Config:
        env_file = ".env"
        extra = "ignore"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def gemini_keys(self) -> list[str]:
        """Configured Gemini keys, in rotation order (existing key first)."""
        return [k for k in (self.gemini_api_key, self.gemini_api_key_2,
                            self.gemini_api_key_3) if k]

    @property
    def gemini_configured(self) -> bool:
        return bool(self.gemini_keys)

    @property
    def groq_configured(self) -> bool:
        return bool(self.groq_api_key)

    @property
    def any_ai_configured(self) -> bool:
        return self.gemini_configured or self.groq_configured


settings = Settings()

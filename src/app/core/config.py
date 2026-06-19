from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root: gastos-api/ (four levels up from this file)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    DATABASE_URL: str = "sqlite:///./gastos.db"
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000"
    SEED_ON_STARTUP: bool = True

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]

    @property
    def database_url(self) -> str:
        """Resolve relative SQLite paths to an absolute file under the project root."""
        url = self.DATABASE_URL
        if url.startswith("sqlite:///./"):
            db_path = PROJECT_ROOT / url.removeprefix("sqlite:///./")
            return f"sqlite:///{db_path}"
        if url.startswith("sqlite:///") and not url.startswith("sqlite:////"):
            # Relative path without ./ prefix
            relative = url.removeprefix("sqlite:///")
            if not Path(relative).is_absolute():
                db_path = PROJECT_ROOT / relative
                return f"sqlite:///{db_path}"
        return url


settings = Settings()

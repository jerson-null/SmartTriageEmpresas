import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    GEMINI_API_KEY: str

    # Variables PostgreSQL (usadas para construir DATABASE_URL si no está definida)
    POSTGRES_USER: str = ""
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DB: str = ""
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: str = "5432"

    # DATABASE_URL puede venir directamente (Railway/local) o
    # construirse desde las variables individuales (Render)
    DATABASE_URL: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    def model_post_init(self, __context):
        """Si DATABASE_URL no está definida, la construye desde las variables individuales."""
        if not self.DATABASE_URL and self.POSTGRES_USER:
            object.__setattr__(
                self,
                "DATABASE_URL",
                (
                    f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
                    f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
                ),
            )


settings = Settings()

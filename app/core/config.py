from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    GEMINI_API_KEY: str

    # Variables PostgreSQL usadas por docker-compose (ignoradas por la app directamente)
    POSTGRES_USER: str = ""
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DB: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",          # usado en desarrollo local; ignorado si el archivo no existe
        env_file_encoding="utf-8",
        extra="ignore",           # ignora cualquier variable extra del .env sin lanzar error
    )


settings = Settings()

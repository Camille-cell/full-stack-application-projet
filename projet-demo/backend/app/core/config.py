from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str
    sql_echo: bool = False
    JWT_SECRET:str
    JWT_EXPIRE_MINUTES:int=60


settings = Settings()
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str
    test_database_url:str
    sql_echo: bool = False
    jwt_secret:str
    jwt_expire_minutes :int=60


settings = Settings()
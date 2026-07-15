from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str = "postgresql://ubuntuai:ubuntuai@localhost:5432/ubuntuai"
    secret_key: str = "change-me"
    env: str = "development"
    access_token_expire_minutes: int = 60
    jwt_algorithm: str = "HS256"

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()

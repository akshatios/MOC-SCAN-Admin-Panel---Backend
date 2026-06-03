from pathlib import Path
from pydantic_settings import BaseSettings

class JWTSettings(BaseSettings):
    SUGAR_VALUE: str
    
    class Config:
        env_file = ".env"
        extra = "ignore"

class Settings(BaseSettings):
    CONNECTION_STRING: str
    CONNECTION_STRING_SHUBHAM: str
    DB_NAME: str
    DB_NAME_SHUBHAM: str

    class Config:
        env_file = ".env"
        extra = "ignore" 

jwt_settings = JWTSettings()
db_settings = Settings()
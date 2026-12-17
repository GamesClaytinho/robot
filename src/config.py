from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")
    trello_key: str
    trello_token: str
    planilha_id: str
    google_sa_file: str = "sa.json"
    amil_url_login: str
    dias_antecedencia: int = 3

settings = Settings()
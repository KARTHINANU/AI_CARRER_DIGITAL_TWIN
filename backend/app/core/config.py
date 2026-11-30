from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "AI Career Digital Twin"
    app_env: str = "development"
    database_url: str = "postgresql://postgres:password@localhost:5432/career_digital_twin"
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    resume_dataset_dir: str = "../resume dataset"
    max_resume_size_mb: int = 5
    judge0_base_url: str = "https://ce.judge0.com"
    judge0_api_key: str | None = None
    sql_assessment_database_url: str = "postgresql+psycopg2://career_assessment_ro:readonly_pass@localhost:5432/career_assessment"
    sql_assessment_timeout_seconds: int = 3
    transcription_enabled: bool = False
    transcription_model: str = "base.en"
    ffmpeg_dir: str = r"C:\ffmpeg\ffmpeg-9.0.2-essentials_build\bin"
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    project_name: str = "data-pipeline"
    logs_dir: Path = BASE_DIR / "logs"
    storage_dir: Path = BASE_DIR / "storage"

    def ensure_dirs(self) -> None:
        for path in (self.logs_dir, self.storage_dir):
            path.mkdir(parents=True, exist_ok=True)

settings = Settings()
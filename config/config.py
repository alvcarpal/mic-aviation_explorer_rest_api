import os
from datetime import timedelta

class Config:
    port: int = int(os.environ.get("PORT", 3000))
    mongo_uri: str = os.environ.get("MONGODB_URI", "mongodb://localhost:27017/aviation_explorer_db")
    jwt_secret: str = os.environ.get("JWT_SECRET", "aviation_explorer_secret_key_2025")
    aviation_base_url: str = os.environ.get("AVIATION_BASE_URL", "https://api.aviationstack.com/v1/airports")
    aviation_secret_key: str = os.environ.get("AVIATION_SECRET_KEY", "a5a391bca3cd7b36b8f929abb2326c99")
    jwt_expires_in: str = os.environ.get("JWT_EXPIRES_IN", "15d")
    node_env: str = os.environ.get("NODE_ENV", "development")

    def jwt_expiration_timedelta(self) -> timedelta:
        raw = self.jwt_expires_in.strip().lower()
        try:
            if raw.endswith("d"):
                return timedelta(days=int(raw[:-1]))
            if raw.endswith("h"):
                return timedelta(hours=int(raw[:-1]))
            if raw.endswith("m"):
                return timedelta(minutes=int(raw[:-1]))
            if raw.endswith("s"):
                return timedelta(seconds=int(raw[:-1]))
            if raw.isdigit():
                return timedelta(seconds=int(raw))
        except Exception:
            pass
        return timedelta(days=15)

    @property
    def is_production(self) -> bool:
        return self.node_env == "production"

    @property
    def is_development(self) -> bool:
        return self.node_env.lower() == "development"

config = Config()
import logging

class Settings:
    PROJECT_NAME: str = "NetViz Sentry"
    API_V1_STR: str = "/api/v1"
    # In a real app, use Redis for this
    SCAN_STORAGE: dict = {} 

settings = Settings()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("netviz")
from pydantic_settings import BaseSettings
from pydantic import ConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "SignalRoom"
    DEBUG: bool = False
    
    DATABASE_URL: str = "sqlite:///./signalroom.db"
    
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"
    AI_MODE: str = "mock"  # "live" or "mock"

    REDDIT_CLIENT_ID: str = ""
    REDDIT_CLIENT_SECRET: str = ""
    REDDIT_USER_AGENT: str = "SignalRoom/1.0"

    SUBREDDITS: str = "indieheads,Music,vinyl,listentothis,sufjan,electronicmusic,streetwear,design"
    RSS_FEEDS: str = (
        "https://www.stereogum.com/feed,"
        "https://pitchfork.com/feed/feed-news/rss,"
        "https://www.nme.com/feed,"
        "https://www.thelineofbestfit.com/feed,"
        "https://thequietus.com/feed/,"
        "https://www.hypebeast.com/feed,"
        "https://www.dazeddigital.com/rss"
    )
    
    # Corrected line: use = not +
    model_config = ConfigDict(env_file=".env", extra="ignore")

settings = Settings()
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    finnhub_api_key: str = ""
    alpha_vantage_api_key: str = ""
    default_location: str = "New York City"
    default_lat: float = 40.7128
    default_lon: float = -74.0060
    database_url: str = "sqlite+aiosqlite:///data/homebase.db"
    db_path: str = "/app/data/homebase.db"

    weather_refresh_minutes: int = 15
    news_refresh_minutes: int = 10
    finance_refresh_minutes: int = 5
    unrest_refresh_minutes: int = 10
    cameras_refresh_minutes: int = 30

    default_tickers: str = "AAPL,GOOGL,MSFT,AMZN,TSLA,SPY,QQQ"
    unrest_keywords: str = "protest,march,riot,demonstration,shutdown,rally,strike,unrest"

    class Config:
        env_file = ".env"


settings = Settings()

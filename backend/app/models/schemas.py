from pydantic import BaseModel


class WeatherCurrent(BaseModel):
    temperature: float
    feels_like: float
    humidity: int
    wind_speed: float
    wind_direction: int
    weather_code: int
    description: str
    icon: str
    uv_index: float = 0.0
    precipitation: float = 0.0


class WeatherHourly(BaseModel):
    time: str
    temperature: float
    precipitation_probability: int
    weather_code: int
    description: str
    icon: str


class WeatherDaily(BaseModel):
    date: str
    temp_max: float
    temp_min: float
    weather_code: int
    description: str
    icon: str
    precipitation_probability: int
    sunrise: str
    sunset: str


class WeatherResponse(BaseModel):
    location: str
    latitude: float
    longitude: float
    current: WeatherCurrent
    hourly: list[WeatherHourly]
    daily: list[WeatherDaily]
    updated_at: str


class NewsItem(BaseModel):
    title: str
    url: str
    source: str
    published: str
    summary: str = ""
    image_url: str = ""
    category: str = ""


class NewsResponse(BaseModel):
    category: str
    items: list[NewsItem]
    updated_at: str


class StockQuote(BaseModel):
    symbol: str
    name: str
    price: float
    change: float
    change_percent: float
    volume: int = 0
    market_cap: str = ""


class FinanceResponse(BaseModel):
    quotes: list[StockQuote]
    headlines: list[NewsItem]
    updated_at: str


class UnrestEvent(BaseModel):
    title: str
    url: str = ""
    source: str
    location: str
    latitude: float | None = None
    longitude: float | None = None
    event_type: str
    severity: int  # 1-5
    date: str
    keywords: list[str] = []


class Camera(BaseModel):
    id: str
    name: str
    latitude: float
    longitude: float
    image_url: str
    stream_url: str = ""
    source: str


class UnrestResponse(BaseModel):
    events: list[UnrestEvent]
    nearby_cameras: list[Camera]
    severity_summary: str
    updated_at: str


class SettingsResponse(BaseModel):
    location_name: str
    latitude: float
    longitude: float
    theme: str
    tickers: list[str]
    unrest_keywords: list[str]
    weather_refresh: int
    news_refresh: int
    finance_refresh: int
    unrest_refresh: int


class SettingsUpdate(BaseModel):
    location_name: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    theme: str | None = None
    tickers: list[str] | None = None
    unrest_keywords: list[str] | None = None
    weather_refresh: int | None = None
    news_refresh: int | None = None
    finance_refresh: int | None = None
    unrest_refresh: int | None = None

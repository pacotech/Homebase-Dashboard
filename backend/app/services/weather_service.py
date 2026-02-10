import httpx
from datetime import datetime, timezone

from app.cache import cache
from app.database import get_setting
from app.models.schemas import (
    WeatherCurrent,
    WeatherDaily,
    WeatherHourly,
    WeatherResponse,
)

WMO_CODES = {
    0: ("Clear sky", "01d"),
    1: ("Mainly clear", "02d"),
    2: ("Partly cloudy", "03d"),
    3: ("Overcast", "04d"),
    45: ("Fog", "50d"),
    48: ("Rime fog", "50d"),
    51: ("Light drizzle", "09d"),
    53: ("Moderate drizzle", "09d"),
    55: ("Dense drizzle", "09d"),
    56: ("Light freezing drizzle", "09d"),
    57: ("Dense freezing drizzle", "09d"),
    61: ("Slight rain", "10d"),
    63: ("Moderate rain", "10d"),
    65: ("Heavy rain", "10d"),
    66: ("Light freezing rain", "13d"),
    67: ("Heavy freezing rain", "13d"),
    71: ("Slight snow", "13d"),
    73: ("Moderate snow", "13d"),
    75: ("Heavy snow", "13d"),
    77: ("Snow grains", "13d"),
    80: ("Slight rain showers", "09d"),
    81: ("Moderate rain showers", "09d"),
    82: ("Violent rain showers", "09d"),
    85: ("Slight snow showers", "13d"),
    86: ("Heavy snow showers", "13d"),
    95: ("Thunderstorm", "11d"),
    96: ("Thunderstorm with hail", "11d"),
    99: ("Thunderstorm with heavy hail", "11d"),
}


def _decode_wmo(code: int) -> tuple[str, str]:
    return WMO_CODES.get(code, ("Unknown", "01d"))


async def fetch_weather() -> WeatherResponse:
    cached = cache.get("weather")
    if cached:
        return cached

    lat = float(get_setting("latitude", "40.7128"))
    lon = float(get_setting("longitude", "-74.0060"))
    location = get_setting("location_name", "New York City")

    params = {
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,weather_code,wind_speed_10m,wind_direction_10m",
        "hourly": "temperature_2m,precipitation_probability,weather_code",
        "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,sunrise,sunset,uv_index_max",
        "temperature_unit": "fahrenheit",
        "wind_speed_unit": "mph",
        "precipitation_unit": "inch",
        "timezone": "America/New_York",
        "forecast_days": 7,
    }

    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.get("https://api.open-meteo.com/v1/forecast", params=params)
        resp.raise_for_status()
        data = resp.json()

    c = data["current"]
    desc, icon = _decode_wmo(c["weather_code"])
    current = WeatherCurrent(
        temperature=c["temperature_2m"],
        feels_like=c["apparent_temperature"],
        humidity=c["relative_humidity_2m"],
        wind_speed=c["wind_speed_10m"],
        wind_direction=c["wind_direction_10m"],
        weather_code=c["weather_code"],
        description=desc,
        icon=icon,
        precipitation=c["precipitation"],
        uv_index=data["daily"]["uv_index_max"][0] if "uv_index_max" in data.get("daily", {}) else 0,
    )

    hourly = []
    h = data["hourly"]
    now_hour = datetime.now().hour
    for i in range(now_hour, min(now_hour + 24, len(h["time"]))):
        hdesc, hicon = _decode_wmo(h["weather_code"][i])
        hourly.append(WeatherHourly(
            time=h["time"][i],
            temperature=h["temperature_2m"][i],
            precipitation_probability=h["precipitation_probability"][i],
            weather_code=h["weather_code"][i],
            description=hdesc,
            icon=hicon,
        ))

    daily = []
    d = data["daily"]
    for i in range(len(d["time"])):
        ddesc, dicon = _decode_wmo(d["weather_code"][i])
        daily.append(WeatherDaily(
            date=d["time"][i],
            temp_max=d["temperature_2m_max"][i],
            temp_min=d["temperature_2m_min"][i],
            weather_code=d["weather_code"][i],
            description=ddesc,
            icon=dicon,
            precipitation_probability=d["precipitation_probability_max"][i],
            sunrise=d["sunrise"][i],
            sunset=d["sunset"][i],
        ))

    result = WeatherResponse(
        location=location,
        latitude=lat,
        longitude=lon,
        current=current,
        hourly=hourly,
        daily=daily,
        updated_at=datetime.now(timezone.utc).isoformat(),
    )

    cache.set("weather", result, ttl_seconds=900)
    return result

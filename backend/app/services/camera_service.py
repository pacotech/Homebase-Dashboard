import httpx
import math
from datetime import datetime, timezone

from app.cache import cache
from app.models.schemas import Camera


async def fetch_cameras() -> list[Camera]:
    cached = cache.get("cameras")
    if cached:
        return cached

    cameras = []

    # NYC DOT Traffic Cameras
    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.get(
                "https://webcams.nyctmc.org/api/cameras/",
                headers={"User-Agent": "HomebaseDashboard/1.0"},
            )
            if resp.status_code == 200:
                data = resp.json()
                for cam in data:
                    if not cam.get("latitude") or not cam.get("longitude"):
                        continue
                    cam_id = str(cam.get("id", ""))
                    image_url = cam.get("imageUrl", "")
                    if not image_url and cam_id:
                        image_url = f"https://webcams.nyctmc.org/api/cameras/{cam_id}/image"
                    cameras.append(Camera(
                        id=f"nycdot_{cam_id}",
                        name=cam.get("name", f"NYC Camera {cam_id}"),
                        latitude=float(cam["latitude"]),
                        longitude=float(cam["longitude"]),
                        image_url=image_url,
                        stream_url=cam.get("videoUrl", ""),
                        source="NYC DOT",
                    ))
    except Exception:
        pass

    # If no cameras from API, add some known NYC DOT camera locations
    if not cameras:
        known_cameras = [
            ("Times Square", 40.7580, -73.9855),
            ("Columbus Circle", 40.7681, -73.9819),
            ("Brooklyn Bridge", 40.7061, -73.9969),
            ("Manhattan Bridge", 40.7075, -73.9908),
            ("FDR Drive @ 42nd St", 40.7484, -73.9685),
            ("Lincoln Tunnel", 40.7625, -74.0021),
        ]
        for name, lat, lon in known_cameras:
            cam_id = name.lower().replace(" ", "_").replace("@", "at")
            cameras.append(Camera(
                id=f"nycdot_{cam_id}",
                name=f"NYC DOT - {name}",
                latitude=lat,
                longitude=lon,
                image_url=f"https://webcams.nyctmc.org/api/cameras/{cam_id}/image",
                source="NYC DOT",
            ))

    cache.set("cameras", cameras, ttl_seconds=1800)
    return cameras


def find_nearest_cameras(
    cameras: list[Camera], lat: float, lon: float, limit: int = 3
) -> list[Camera]:
    def haversine(lat1, lon1, lat2, lon2):
        R = 3959  # miles
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (
            math.sin(dlat / 2) ** 2
            + math.cos(math.radians(lat1))
            * math.cos(math.radians(lat2))
            * math.sin(dlon / 2) ** 2
        )
        return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    sorted_cams = sorted(
        cameras, key=lambda c: haversine(lat, lon, c.latitude, c.longitude)
    )
    return sorted_cams[:limit]

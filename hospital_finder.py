"""
Hospital Finder module
------------------------
Finds nearby hospitals using the free OpenStreetMap Overpass API
(no API key required), ranks them by straight-line distance from the
user's GPS coordinates, and builds a Google Maps navigation link for
each result.

For production use with richer data (ratings, live wait times,
specialty filters e.g. "trauma center", "burn unit"), swap this out
for the Google Places API or a hospital-directory service — the
function signature (`find_nearby_hospitals`) is designed to be a
drop-in replacement point.
"""

import math
import requests

OVERPASS_URL = "https://overpass-api.de/api/interpreter"

# Injuries that ideally require a specialized trauma/burn center.
# Used to nudge sorting / labeling of results, not to hard filter,
# since OSM data rarely tags specialty units reliably.
SEVERITY_HINTS = {
    "critical": "Head to the nearest Emergency Room / Trauma Center immediately.",
    "high": "Seek urgent care at the nearest hospital Emergency Department.",
    "moderate": "Visit a hospital or urgent care clinic soon.",
    "low": "A visit to a clinic or pharmacy may be sufficient; monitor symptoms.",
}


def _haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def find_nearby_hospitals(lat: float, lon: float, radius_m: int = 8000, limit: int = 8):
    """
    Query Overpass API for hospitals within `radius_m` meters of
    (lat, lon). Returns a list of dicts sorted by distance, each with
    a Google Maps navigation link.
    """
    query = f"""
    [out:json][timeout:15];
    (
      node["amenity"="hospital"](around:{radius_m},{lat},{lon});
      way["amenity"="hospital"](around:{radius_m},{lat},{lon});
      node["healthcare"="hospital"](around:{radius_m},{lat},{lon});
    );
    out center {limit * 3};
    """

    try:
        resp = requests.post(OVERPASS_URL, data={"data": query}, timeout=20)
        resp.raise_for_status()
        data = resp.json()
    except Exception as e:
        return {"error": f"Could not reach hospital directory service: {e}", "hospitals": []}

    results = []
    seen_names = set()

    for el in data.get("elements", []):
        tags = el.get("tags", {})
        name = tags.get("name", "Unnamed Hospital")
        if name in seen_names:
            continue
        seen_names.add(name)

        if el["type"] == "node":
            h_lat, h_lon = el.get("lat"), el.get("lon")
        else:  # way -> has a "center"
            center = el.get("center", {})
            h_lat, h_lon = center.get("lat"), center.get("lon")

        if h_lat is None or h_lon is None:
            continue

        distance_km = round(_haversine_km(lat, lon, h_lat, h_lon), 2)

        address_parts = [
            tags.get("addr:housenumber", ""),
            tags.get("addr:street", ""),
            tags.get("addr:city", ""),
        ]
        address = ", ".join(p for p in address_parts if p) or "Address not available"

        maps_nav_url = (
            f"https://www.google.com/maps/dir/?api=1"
            f"&origin={lat},{lon}&destination={h_lat},{h_lon}&travelmode=driving"
        )

        results.append({
            "name": name,
            "address": address,
            "phone": tags.get("phone", tags.get("contact:phone", "Not listed")),
            "emergency": tags.get("emergency", "unknown"),
            "lat": h_lat,
            "lon": h_lon,
            "distance_km": distance_km,
            "navigation_url": maps_nav_url,
        })

    results.sort(key=lambda h: h["distance_km"])
    return {"error": None, "hospitals": results[:limit]}


def get_severity_advice(severity: str) -> str:
    return SEVERITY_HINTS.get(severity, SEVERITY_HINTS["moderate"])

import requests

API_KEY = "WxpuOhEZJtmgFDIM"

# 1) Location search (city name -> lat/lon/asl)
SEARCH_URL = "https://www.meteoblue.com/en/server/search/query3"

# 2) Forecast API packages endpoint
# We combine packages using underscore (unique design of Forecast API)
# We'll use: current + basic-1h (for humidity)
FORECAST_URL = "https://my.meteoblue.com/packages/current_basic-1h"


def get_location(city_name: str):
    """
    Returns (name, country, lat, lon, asl) for the best matching result.
    """
    params = {
        "query": city_name,
        "apikey": API_KEY
    }
    r = requests.get(SEARCH_URL, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()

    results = data.get("results", [])
    if not results:
        return None

    best = results[0]
    name = best.get("name", city_name)
    country = best.get("country", "")
    lat = best.get("lat")
    lon = best.get("lon")
    asl = best.get("asl")  # elevation (optional but useful)
    return name, country, lat, lon, asl


def get_weather(lat: float, lon: float, asl=None):
    """
    Calls meteoblue Forecast API for current + basic-1h packages.
    """
    params = {
        "lat": lat,
        "lon": lon,
        "apikey": API_KEY,
        "format": "json"
    }
    # asl is optional; if not provided, meteoblue can auto-detect elevation
    if asl is not None:
        params["asl"] = asl

    r = requests.get(FORECAST_URL, params=params, timeout=10)
    r.raise_for_status()
    return r.json()


def safe_get(dct, path, default=None):
    """
    Safe nested dictionary get.
    path example: ["data_current", "temperature"]
    """
    cur = dct
    for key in path:
        if not isinstance(cur, dict) or key not in cur:
            return default
        cur = cur[key]
    return cur


def main():
    print("=== Weather App (CLI) ===")

    if API_KEY == "PASTE_YOUR_METEOBLUE_API_KEY_HERE":
        print("ERROR: Please set your meteoblue API key in API_KEY.")
        return

    city = input("Enter city name (e.g., Chennai): ").strip()
    if not city:
        print("Please enter a valid city name.")
        return

    try:
        loc = get_location(city)
        if not loc:
            print("No matching location found. Try a more specific name (e.g., 'Chennai, IN').")
            return

        name, country, lat, lon, asl = loc
        weather = get_weather(lat, lon, asl)

        # From "current" package (current conditions)
        temp = safe_get(weather, ["data_current", "temperature"])
        wind = safe_get(weather, ["data_current", "windspeed"])
        pictocode = safe_get(weather, ["data_current", "pictocode"])
        is_obs = safe_get(weather, ["data_current", "is_observation"])

        # Humidity isn't listed in current package content table; take it from basic-1h (forecast/nowcast hour)
        rh_list = safe_get(weather, ["data_1h", "relativehumidity"], default=[])
        humidity = rh_list[0] if isinstance(rh_list, list) and rh_list else None

        print("\n=== Current Weather ===")
        print(f"Location    : {name}{', ' + country if country else ''}")
        print(f"Coordinates : {lat:.4f}, {lon:.4f}  (asl: {asl} m)" if asl is not None else f"Coordinates : {lat:.4f}, {lon:.4f}")

        if temp is not None:
            print(f"Temperature : {temp} °C")
        if humidity is not None:
            print(f"Humidity    : {humidity} %")
        if wind is not None:
            print(f"Wind Speed  : {wind}")
        if pictocode is not None:
            print(f"Pictocode   : {pictocode}  (meteoblue weather code)")
        if is_obs is not None:
            print(f"Observed?   : {'Yes' if is_obs == 1 else 'No (model/nowcast)'}")

        print()

    except requests.exceptions.HTTPError as e:
        # Print response body if possible to see meteoblue's message
        try:
            msg = e.response.text
        except Exception:
            msg = ""
        print("HTTP Error:", e)
        if msg:
            print("Server response:", msg[:500])  # avoid huge output
    except requests.exceptions.RequestException as e:
        print("Network Error:", e)


if __name__ == "__main__":
    main()

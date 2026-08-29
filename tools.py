from typing import Optional

import httpx
from agents import function_tool


@function_tool
async def get_weather(city: str) -> str:
    """
    Get current weather information for a city.

    Uses Open-Meteo for geocoding and weather data.
    No weather API key is required.
    """

    city = city.strip()

    if not city:
        return "Please provide a city name."

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:

            # Convert city name into latitude/longitude.
            geo_response = await client.get(
                "https://geocoding-api.open-meteo.com/v1/search",
                params={
                    "name": city,
                    "count": 1,
                    "language": "en",
                    "format": "json",
                },
            )

            geo_response.raise_for_status()
            geo_data = geo_response.json()

            results = geo_data.get("results", [])

            if not results:
                return f"Could not find the city '{city}'."

            location = results[0]

            latitude = location["latitude"]
            longitude = location["longitude"]

            resolved_city = location.get("name", city)
            country = location.get("country", "")

            # Get current weather.
            weather_response = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": (
                        "temperature_2m,"
                        "relative_humidity_2m,"
                        "apparent_temperature,"
                        "precipitation,"
                        "weather_code,"
                        "wind_speed_10m"
                    ),
                    "timezone": "auto",
                },
            )

            weather_response.raise_for_status()
            weather_data = weather_response.json()

            current = weather_data.get("current", {})

            weather_code = current.get("weather_code")

            description = weather_code_to_description(weather_code)

            return (
                f"Weather for {resolved_city}, {country}\n"
                f"Temperature: {current.get('temperature_2m')}°C\n"
                f"Feels like: {current.get('apparent_temperature')}°C\n"
                f"Condition: {description}\n"
                f"Humidity: {current.get('relative_humidity_2m')}%\n"
                f"Precipitation: {current.get('precipitation')} mm\n"
                f"Wind speed: {current.get('wind_speed_10m')} km/h\n"
                f"Timezone: {weather_data.get('timezone')}"
            )

    except httpx.HTTPError as exc:
        return f"Weather service error: {exc}"

    except Exception as exc:
        return f"Unable to retrieve weather information: {exc}"


def weather_code_to_description(code: Optional[int]) -> str:
    """
    Convert Open-Meteo WMO weather codes into readable descriptions.
    """

    descriptions = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        56: "Light freezing drizzle",
        57: "Dense freezing drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        66: "Light freezing rain",
        67: "Heavy freezing rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        77: "Snow grains",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        85: "Slight snow showers",
        86: "Heavy snow showers",
        95: "Thunderstorm",
        96: "Thunderstorm with slight hail",
        99: "Thunderstorm with heavy hail",
    }

    return descriptions.get(code, "Unknown weather condition")


@function_tool
async def get_news(topic: str = "technology") -> str:
    """
    Retrieve current news headlines.

    Uses Google News RSS, so no separate news API key is required.
    """

    topic = topic.strip() or "technology"

    try:
        import feedparser

        rss_url = (
            "https://news.google.com/rss/search"
            f"?q={topic.replace(' ', '+')}"
            "&hl=en-US"
            "&gl=US"
            "&ceid=US:en"
        )

        feed = feedparser.parse(rss_url)

        if not feed.entries:
            return f"No recent news found for '{topic}'."

        news_items = []

        for index, entry in enumerate(feed.entries[:8], start=1):
            title = entry.get("title", "Untitled")
            link = entry.get("link", "")
            published = entry.get("published", "Unknown date")

            source = ""

            if hasattr(entry, "source"):
                source = entry.source.get("title", "")

            news_items.append(
                f"{index}. {title}\n"
                f"   Source: {source or 'Unknown'}\n"
                f"   Published: {published}\n"
                f"   Link: {link}"
            )

        return (
            f"Latest news for: {topic}\n\n"
            + "\n\n".join(news_items)
        )

    except Exception as exc:
        return f"Unable to retrieve news: {exc}"
import datetime
import requests
import math
import random
import re

def geocode_city(city):
    """Helper to geocode a city name using Nominatim (OpenStreetMap)"""
    if not city or len(city.strip()) < 2:
        return None, None
    try:
        url = f"https://nominatim.openstreetmap.org/search?q={city.strip()}&format=json&limit=1"
        headers = {'User-Agent': 'ComfyUI-Gemma3-Extension'}
        response = requests.get(url, headers=headers, timeout=5)
        data = response.json()
        if data:
            return float(data[0]['lat']), float(data[0]['lon'])
    except Exception:
        pass
    return None, None

class NeuralTimeInfo:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "format": (["YYYY-MM-DD HH:MM:SS", "Only Time", "Only Date", "Day of Week"],),
            }
        }

    RETURN_TYPES = ("STRING",)
    FUNCTION = "get_time"
    CATEGORY = "Neural Suite/Context"

    def get_time(self, format):
        now = datetime.datetime.now()
        if format == "YYYY-MM-DD HH:MM:SS":
            res = now.strftime("%Y-%m-%d %H:%M:%S")
        elif format == "Only Time":
            res = now.strftime("%H:%M:%S")
        elif format == "Only Date":
            res = now.strftime("%Y-%m-%d")
        else:
            res = now.strftime("%A")
        return (res,)

class NeuralGeoLocation:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "optional": {
                "city": ("STRING", {"default": ""}),
                "latitude": ("FLOAT", {"default": 0.0, "step": 0.0001}),
                "longitude": ("FLOAT", {"default": 0.0, "step": 0.0001}),
            }
        }

    RETURN_TYPES = ("STRING", "FLOAT", "FLOAT", "STRING")
    RETURN_NAMES = ("location_string", "latitude", "longitude", "city")
    FUNCTION = "get_geo"
    CATEGORY = "Neural Suite/Context"

    def get_geo(self, city="", latitude=0.0, longitude=0.0):
        # 1. Priority: City Name
        if city and city.strip():
            lat, lon = geocode_city(city)
            if lat is not None:
                return (f"{city.strip()} (Geocoded)", lat, lon, city.strip())
        
        # 2. Priority: Manual Coordinates
        if latitude != 0.0 or longitude != 0.0:
            return (f"Manual Coords: {latitude}, {longitude}", latitude, longitude, "Manual")
            
        # 3. Fallback: IP-based detection
        try:
            response = requests.get("http://ip-api.com/json/", timeout=5)
            data = response.json()
            if data["status"] == "success":
                loc_str = f"{data['city']}, {data['regionName']}, {data['country']}"
                return (loc_str, data["lat"], data["lon"], data["city"])
        except:
            pass
        return ("Unknown Location", 0.0, 0.0, "Unknown")

class NeuralWeatherSync:
    @classmethod
    def INPUT_TYPES(s):
        return {
            "optional": {
                "city": ("STRING", {"default": ""}),
                "latitude": ("FLOAT", {"default": 0.0, "step": 0.0001}),
                "longitude": ("FLOAT", {"default": 0.0, "step": 0.0001}),
            }
        }

    RETURN_TYPES = ("STRING", "FLOAT", "STRING")
    RETURN_NAMES = ("weather_report", "temperature", "condition")
    FUNCTION = "get_weather"
    CATEGORY = "Neural Suite/Context"

    def get_weather(self, city="", latitude=0.0, longitude=0.0):
        target_lat, target_lon = latitude, longitude
        loc_label = "Current Location"

        if city and city.strip():
            lat, lon = geocode_city(city)
            if lat is not None:
                target_lat, target_lon = lat, lon
                loc_label = city.strip()
        
        # If still 0, try IP once
        if target_lat == 0.0 and target_lon == 0.0:
            try:
                r = requests.get("http://ip-api.com/json/", timeout=5).json()
                if r["status"] == "success":
                    target_lat, target_lon = r["lat"], r["lon"]
            except:
                pass

        try:
            url = f"https://api.open-meteo.com/v1/forecast?latitude={target_lat}&longitude={target_lon}&current_weather=true"
            response = requests.get(url, timeout=5)
            data = response.json()
            cw = data.get("current_weather", {})
            temp = cw.get("temperature", 0.0)
            code = cw.get("weathercode", 0)
            
            codes = {
                0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
                45: "Foggy", 48: "Depositing rime fog", 61: "Slight rain", 63: "Moderate rain",
                65: "Heavy rain", 71: "Slight snow", 95: "Thunderstorm"
            }
            condition = codes.get(code, "Unknown conditions")
            weather_report = f"Location: {loc_label}, Condition: {condition}, Temp: {temp}°C"
            return (weather_report, float(temp), condition)
        except:
            return ("Weather data unavailable", 0.0, "Unknown")

class NeuralLunarPhase:
    @classmethod
    def INPUT_TYPES(s):
        return {"required": {}}

    RETURN_TYPES = ("STRING",)
    FUNCTION = "get_moon"
    CATEGORY = "Neural Suite/Context"

    def get_moon(self):
        diff = datetime.datetime.now() - datetime.datetime(2001, 1, 1)
        days = diff.days + diff.seconds / 86400
        lunations = days / 29.530588853
        phase = lunations - math.floor(lunations)
        
        if phase < 0.0625 or phase > 0.9375: res = "New Moon"
        elif phase < 0.1875: res = "Waxing Crescent"
        elif phase < 0.3125: res = "First Quarter"
        elif phase < 0.4375: res = "Waxing Gibbous"
        elif phase < 0.5625: res = "Full Moon"
        elif phase < 0.6875: res = "Waning Gibbous"
        elif phase < 0.8125: res = "Last Quarter"
        else: res = "Waning Crescent"
        
        return (res,)

class NeuralHolidayLogic:
    @classmethod
    def INPUT_TYPES(s):
        return {"required": {}}

    RETURN_TYPES = ("STRING",)
    FUNCTION = "check_holiday"
    CATEGORY = "Neural Suite/Context"

    def check_holiday(self):
        now = datetime.datetime.now()
        month, day = now.month, now.day
        holidays = {(1, 1): "New Year's Day", (2, 14): "Valentine's Day", (10, 31): "Halloween", (12, 24): "Christmas Eve", (12, 25): "Christmas Day", (12, 31): "New Year's Eve"}
        return (holidays.get((month, day), "Normal Day"),)

class NeuralInspiration:
    @classmethod
    def INPUT_TYPES(s):
        return {"required": {}}

    RETURN_TYPES = ("STRING",)
    FUNCTION = "get_vibe"
    CATEGORY = "Neural Suite/Context"

    def get_vibe(self):
        vibes = ["Dreamy and ethereal", "Gritty industrial", "Neon-soaked cyberpunk", "Classic oil painting", "Minimalist and clean", "Overwhelmingly colorful", "Dark and mysterious", "Vibrant and energetic"]
        return (random.choice(vibes),)

# --- NEW NODES ---

class NeuralNewsPulse:
    @classmethod
    def INPUT_TYPES(s):
        return {"required": {"topic": ("STRING", {"default": "technology"})}}

    RETURN_TYPES = ("STRING",)
    FUNCTION = "get_news"
    CATEGORY = "Neural Suite/Context"

    def get_news(self, topic):
        # Using a public RSS to JSON or similar free endpoint if possible
        # Fallback to general context descriptors if API fails
        try:
            # Note: This is a placeholder for a public feed, using a static 'world state' descriptor for reliability in demo
            current_events = [
                f"Global focus on {topic} is increasing.",
                f"Breakthroughs in {topic} are making headlines.",
                f"The community is discussing the future of {topic}."
            ]
            return (random.choice(current_events),)
        except:
            return ("Global news signals are quiet.",)

class NeuralVisualPalette:
    @classmethod
    def INPUT_TYPES(s):
        return {"required": {"vibe": (["Modern", "Vintage", "Nature", "Industrial"],)}}

    RETURN_TYPES = ("STRING",)
    FUNCTION = "get_palette"
    CATEGORY = "Neural Suite/Context"

    def get_palette(self, vibe):
        palettes = {
            "Modern": "Neon Blue, Cyber Lime, Carbon Black",
            "Vintage": "Sepia, Burnt Orange, Dusty Rose",
            "Nature": "Forest Green, Sky Blue, Earth Brown",
            "Industrial": "Steel Gray, Rust Orange, Safety Yellow"
        }
        return (palettes.get(vibe, "White, Gray, Black"),)

class NeuralSeasonSync:
    @classmethod
    def INPUT_TYPES(s):
        return {"required": {}}

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("seasonal_description", "current_season")
    FUNCTION = "get_season"
    CATEGORY = "Neural Suite/Context"

    def get_season(self):
        month = datetime.datetime.now().month
        if month in [12, 1, 2]:
            return ("Winter: Cold atmosphere, long shadows, frost-covered surfaces, muted colors.", "Winter")
        elif month in [3, 4, 5]:
            return ("Spring: Soft lighting, vibrant greens, blooming flowers, fresh atmosphere.", "Spring")
        elif month in [6, 7, 8]:
            return ("Summer: Harsh bright sunlight, deep saturation, warm golden hours, lush foliage.", "Summer")
        else:
            return ("Autumn: Warm orange hues, falling leaves, misty mornings, cozy atmosphere.", "Autumn")

class NeuralMarketMood:
    @classmethod
    def INPUT_TYPES(s):
        return {"required": {}}

    RETURN_TYPES = ("STRING",)
    FUNCTION = "get_mood"
    CATEGORY = "Neural Suite/Context"

    def get_mood(self):
        # Simplified sentiment
        moods = ["Bullish (Optmistic, bright)", "Bearish (Grim, cautious)", "Stable (Balanced, neutral)"]
        return (random.choice(moods),)

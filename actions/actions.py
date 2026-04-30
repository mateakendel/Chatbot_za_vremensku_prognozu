import requests
from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
import random

API_KEY = "5bb28b427a42cb0de721b43119b88b5c"


class ActionGetWeather(Action):
    def name(self):
        return "action_get_weather"

    def run(self, dispatcher, tracker, domain):
        location = tracker.get_slot("location")

        if not location:
            dispatcher.utter_message(text="Please tell me the city.")
            return []

        try:
            url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={API_KEY}&units=metric"
            data = requests.get(url).json()

            if data.get("cod") != 200:
                dispatcher.utter_message(text="City not found. Try again.")
                return []

            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]

            dispatcher.utter_message(
                text=f"The current weather in {location} is {temp:.1f}°C with {desc}."
            )
        except:
            dispatcher.utter_message(text="Sorry, I couldn't fetch the weather data.")

        return []


class ActionGetForecast(Action):
    def name(self):
        return "action_get_forecast"

    def run(self, dispatcher, tracker, domain):
        location = tracker.get_slot("location")
        date = tracker.get_slot("date")

        if not location:
            dispatcher.utter_message(text="Please tell me the city.")
            return []

        try:
            url = f"http://api.openweathermap.org/data/2.5/forecast?q={location}&appid={API_KEY}&units=metric"
            data = requests.get(url).json()

            if data.get("cod") != "200":
                dispatcher.utter_message(text="City not found. Try again.")
                return []

            forecast_list = data["list"]

            if date:
                date = date.lower()

            filtered = []

            if date == "tomorrow":
                target_day = forecast_list[8]["dt_txt"].split(" ")[0]
                filtered = [f for f in forecast_list if target_day in f["dt_txt"]][:5]
                message = f"Forecast for tomorrow in {location}:\n"
            else:
                filtered = forecast_list[:5]
                message = f"Forecast for {location}:\n"

            for item in filtered:
                d, t = item["dt_txt"].split(" ")
                t = t[:5]
                temp = item["main"]["temp"]
                desc = item["weather"][0]["description"]

                message += f"- {d} {t}: {temp:.1f}°C, {desc}\n"

            dispatcher.utter_message(text=message)

        except:
            dispatcher.utter_message(text="Sorry, I couldn't fetch the forecast.")

        return []


class ActionCheckRain(Action):
    def name(self):
        return "action_check_rain"

    def run(self, dispatcher, tracker, domain):
        location = tracker.get_slot("location")

        if not location:
            dispatcher.utter_message(text="Please tell me the city.")
            return []

        try:
            url = f"http://api.openweathermap.org/data/2.5/forecast?q={location}&appid={API_KEY}&units=metric"
            data = requests.get(url).json()

            if data.get("cod") != "200":
                dispatcher.utter_message(text="City not found. Try again.")
                return []

            forecast = data["list"][:5]

            will_rain = False

            for item in forecast:
                desc = item["weather"][0]["description"].lower()
                if any(word in desc for word in ["rain", "drizzle", "thunderstorm"]):
                    will_rain = True
                    break

            if will_rain:
                dispatcher.utter_message(
                    text=f"Yes, it will likely rain in {location} in the next hours."
                )
            else:
                dispatcher.utter_message(
                    text=f"No, it will not rain in {location} in the next hours."
                )

        except:
            dispatcher.utter_message(text="Sorry, I couldn't check the rain forecast.")

        return []


class ActionClothingAdvice(Action):
    def name(self):
        return "action_clothing_advice"

    def run(self, dispatcher, tracker, domain):
        location = tracker.get_slot("location")

        if not location:
            dispatcher.utter_message(text="Please tell me the city.")
            return []

        try:
            url = f"http://api.openweathermap.org/data/2.5/weather?q={location}&appid={API_KEY}&units=metric"
            data = requests.get(url).json()

            if data.get("cod") != 200:
                dispatcher.utter_message(text="City not found. Try again.")
                return []

            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"].lower()

            if temp < 0:
                options = [
                    "It's freezing, wear a heavy winter jacket, gloves and a hat.",
                    "Very cold outside, dress warmly with a thick coat and winter gear.",
                    "Freezing temperatures, you’ll need full winter clothing."
                ]
            elif temp < 10:
                options = [
                    "It's quite cold, wear a warm jacket and maybe a scarf.",
                    "Chilly weather, a jacket and layers would be a good idea.",
                    "You should wear something warm like a jacket or coat."
                ]
            elif temp < 18:
                options = [
                    "Mild weather, a light jacket or hoodie should be enough.",
                    "Not too cold, but bring a light jacket just in case.",
                    "Comfortable temperature, a hoodie or thin jacket works well."
                ]
            elif temp < 25:
                options = [
                    "Nice weather, a T-shirt or long sleeves are perfect.",
                    "Pleasant temperature, light clothing will do.",
                    "You can go with a T-shirt, maybe something light."
                ]
            elif temp < 30:
                options = [
                    "Warm outside, wear light summer clothes like shorts and a T-shirt.",
                    "It's getting hot, dress in light and breathable clothes.",
                    "Summer weather, keep it light and comfortable."
                ]
            else:
                options = [
                    "Very hot, wear minimal light clothing and stay hydrated.",
                    "Extreme heat, keep clothing very light and drink plenty of water.",
                    "It's really hot, avoid heavy clothes and stay cool."
                ]

            advice = random.choice(options)

            if any(word in desc for word in ["rain", "drizzle", "thunderstorm"]):
                rain_options = [
                    " Also, take an umbrella.",
                    " Don't forget an umbrella.",
                    " You might want to bring a raincoat."
                ]
                advice += random.choice(rain_options)

            if "snow" in desc:
                snow_options = [
                    " Wear waterproof boots as well.",
                    " Make sure to wear proper winter boots.",
                    " Snow expected, so wear boots."
                ]
                advice += random.choice(snow_options)

            dispatcher.utter_message(
                text=f"In {location}, it's {temp:.1f}°C with {desc}. {advice}"
            )

        except:
            dispatcher.utter_message(text="Sorry, I couldn't get clothing advice.")

        return []
import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise ValueError("API_KEY not found. Check your .env file.")


# Get country name from user
country = input("Enter a country name: ").strip()

# API URL
url = "https://api.restcountries.com/countries/v5"


headers = {
    "Authorization": "Bearer rc_live_8ffbdd5da9bc4b6091bac8fd4eedbeb3"
}

# Search parameters
params = {
    "q": country,
    "pretty": "1"
}

try:
    # Send API request
    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=15
    )

    print("Status:", response.status_code)

    if response.status_code == 200:

        result = response.json()
        countries = result.get("data", {}).get("objects", [])

        # Find exact country match
        matching_country = None

        for item in countries:

            names = item.get("names", {})

            common_name = names.get("common", "")
            official_name = names.get("official", "")

            if (common_name.lower() == country.lower()
                    or official_name.lower() == country.lower()):

                matching_country = item
                break

        # Display country information
        if matching_country:

            data = matching_country
            print("Available fields:", list(data.keys()))
            print("Country codes:", data.get("codes"))
            print("Flag data:", data.get("flags"))
            names = data.get("names", {})
            capitals = data.get("capitals", [])
            currencies = data.get("currencies", [])
            languages = data.get("languages", [])
            area = data.get("area", {})

            print("\n========== COUNTRY INFORMATION ==========")

            print("Country:", names.get("common"))
            flag_url = "https://flagcdn.com/w320/in.png"

            print("Country flag image URL:", flag_url)
            print("Flag data:", data.get("flags"))
            print("Official Name:", names.get("official"))

            print("Capital:", ", ".join(
                c.get("name", "") for c in capitals
            ))

            print("Region:", data.get("region"))
            print("Subregion:", data.get("subregion"))

            print("Population:", f"{data.get('population', 0):,}")

            print("Area:", area.get("kilometers"), "sq km")

            print("Currencies:", ", ".join(
                c.get("name", "") for c in currencies
            ))

            print("Languages:", ", ".join(
                l.get("name", "") for l in languages
            ))

            print("Timezones:", ", ".join(
                data.get("timezones", [])
            ))

            print("=========================================")

        else:
            print("Country not found in the API results.")

            print("Countries returned by API:")
            for item in countries:
                print("-", item.get("names", {}).get("common"))

    else:
        print("API Error:")
        print(response.text)

except requests.exceptions.RequestException as e:
    print("Connection error:", e)

except (ValueError, TypeError, KeyError) as e:
    print("Data processing error:", e)

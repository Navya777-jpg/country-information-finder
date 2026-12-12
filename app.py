
import os
import requests
import streamlit as st
from dotenv import load_dotenv

# Load API key
load_dotenv()
API_KEY = os.getenv("API_KEY")

# Page configuration
st.set_page_config(
    page_title="Country Information Finder",
    page_icon="🌍",
    layout="centered"
)

st.title("🌍 Country Information Finder")
st.write("Explore information about countries around the world.")

if not API_KEY:
    st.error("API key not found. Check your .env file.")
    st.stop()

# Country search
country = st.text_input("Enter a country name", placeholder="e.g. India")

if st.button("Search Country"):
    if not country.strip():
        st.warning("Please enter a country name.")
    else:
        url = "https://api.restcountries.com/countries/v5"

        headers = {
            "Authorization": f"Bearer {API_KEY}"
        }

        params = {
            "q": country.strip(),
            "pretty": "1"
        }

        try:
            response = requests.get(
                url,
                headers=headers,
                params=params,
                timeout=15
            )

            if response.status_code == 200:
                result = response.json()
                countries = result.get("data", {}).get("objects", [])

                matching_country = None

                for item in countries:
                    names = item.get("names", {})
                    common = names.get("common", "")
                    official = names.get("official", "")

                    if (
                        common.lower() == country.strip().lower()
                        or official.lower() == country.strip().lower()
                    ):
                        matching_country = item
                        break

                if matching_country:
                    data = matching_country
                    names = data.get("names", {})
                    capitals = data.get("capitals", [])
                    currencies = data.get("currencies", [])
                    languages = data.get("languages", [])
                    area = data.get("area", {})

                    st.success("Country found!")

                    # Country code mapping
                    country_codes = {
                        "Japan": "jp",
                        "India": "in",
                        "United States": "us",
                        "United Kingdom": "gb",
                        "Australia": "au",
                        "Canada": "ca",
                        "Germany": "de",
                        "France": "fr",
                        "China": "cn",
                        "South Korea": "kr"
                    }

                    country_name = names.get("common", "")
                    country_code = country_codes.get(country_name)

                    if country_code:
                        flag_url = (
                            f"https://flagcdn.com/w320/"
                            f"{country_code}.png"
                        )
                        st.image(flag_url, width=220)
                    else:
                        st.info("Flag image is not available for this country yet.")

                    st.header(names.get("common", "Unknown"))

                    st.write(
                        "**Official Name:**",
                        names.get("official", "N/A")
                    )
                    st.write(
                        "**Capital:**",
                        ", ".join(c.get("name", "") for c in capitals)
                    )
                    st.write("**Region:**", data.get("region", "N/A"))
                    st.write("**Subregion:**", data.get("subregion", "N/A"))

                    st.write(
                        "**Population:**",
                        f"{data.get('population', 0):,}"
                    )
                    st.write(
                        "**Area:**",
                        f"{area.get('kilometers', 'N/A')} sq km"
                    )
                    st.write(
                        "**Currencies:**",
                        ", ".join(c.get("name", "") for c in currencies)
                    )
                    st.write(
                        "**Languages:**",
                        ", ".join(l.get("name", "") for l in languages)
                    )
                    st.write(
                        "**Timezones:**",
                        ", ".join(data.get("timezones", []))
                    )

                else:
                    st.error("Country not found.")

            else:
                st.error(f"API Error: {response.status_code}")
                st.write(response.text)

        except requests.exceptions.RequestException as error:
            st.error(f"Connection error: {error}")

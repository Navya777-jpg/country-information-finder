
import os
import requests
import streamlit as st
import pycountry
import plotly.express as px
import pandas as pd
from dotenv import load_dotenv

# Load API key
load_dotenv()
API_KEY = os.getenv("API_KEY")

# Page configuration
st.set_page_config(
    page_title="Country Information Finder",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 Country Information Finder")
st.write("Explore and discover countries around the world.")

if not API_KEY:
    st.error("API key not found. Check your .env file.")
    st.stop()


# --------------------------------
# CREATE WORLD MAP
# --------------------------------

st.header("🗺️ Explore the World Map")
st.write("Select a country on the map to explore its information.")

country_records = []

for country in pycountry.countries:
    if hasattr(country, "alpha_3"):
        country_records.append({
            "country": getattr(country, "common_name", country.name),
            "iso3": country.alpha_3,
            "value": 1
        })

map_data = pd.DataFrame(country_records)

fig = px.choropleth(
    map_data,
    locations="iso3",
    color="value",
    hover_name="country",
    hover_data={"iso3": False, "value": False},
    color_continuous_scale=["#bfdbfe", "#2563eb"],
    range_color=(0, 1),
    projection="natural earth"
)

fig.update_layout(
    height=550,
    margin={"r": 0, "t": 0, "l": 0, "b": 0},
    coloraxis_showscale=False,
    clickmode="event+select",
    dragmode="select"
)

map_event = st.plotly_chart(
    fig,
    use_container_width=True,
    on_select="rerun",
    selection_mode="points"
)

# Read selected country from map
map_country = None

if map_event and map_event.selection.points:
    selected_point = map_event.selection.points[0]
    selected_iso3 = selected_point.get("location")

    if selected_iso3:
        selected_country = pycountry.countries.get(
            alpha_3=selected_iso3
        )

        if selected_country:
            map_country = getattr(
                selected_country,
                "common_name",
                selected_country.name
            )


# --------------------------------
# COUNTRY SEARCH
# --------------------------------

st.divider()
st.header("🔎 Country Information")

country_input = st.text_input(
    "Enter a country name",
    placeholder="e.g. India"
)

search_clicked = st.button("Search Country")

# Search button takes priority over map selection
country_to_search = None

if search_clicked:
    country_to_search = country_input.strip()

elif map_country:
    country_to_search = map_country
    st.info(f"Selected from map: {map_country}")


# --------------------------------
# FETCH COUNTRY INFORMATION
# --------------------------------

def get_country_information(country_name):

    url = "https://api.restcountries.com/countries/v5"

    headers = {
        "Authorization": f"Bearer {API_KEY}"
    }

    params = {
        "q": country_name,
        "pretty": "1"
    }

    response = requests.get(
        url,
        headers=headers,
        params=params,
        timeout=15
    )

    response.raise_for_status()

    result = response.json()

    countries = result.get(
        "data", {}
    ).get("objects", [])

    for item in countries:
        names = item.get("names", {})

        common = names.get("common", "")
        official = names.get("official", "")

        if (
            common.casefold() == country_name.casefold()
            or official.casefold() == country_name.casefold()
        ):
            return item

    return None


# --------------------------------
# DISPLAY COUNTRY INFORMATION
# --------------------------------

if country_to_search:

    if not country_to_search:
        st.warning("Please enter a country name.")

    else:
        try:
            data = get_country_information(country_to_search)

            if data:

                names = data.get("names", {})
                capitals = data.get("capitals", [])
                currencies = data.get("currencies", [])
                languages = data.get("languages", [])
                area = data.get("area", {})

                country_name = names.get("common", "Unknown")

                st.success("Country found!")

                # Automatic flag display
                try:
                    country_obj = pycountry.countries.lookup(
                        country_name
                    )

                    country_code = country_obj.alpha_2.lower()

                    flag_url = (
                        f"https://flagcdn.com/w320/"
                        f"{country_code}.png"
                    )

                    st.image(flag_url, width=200)

                except LookupError:
                    st.info("Flag image is not available.")

                st.subheader(country_name)

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric(
                        "Population",
                        f"{data.get('population', 0):,}"
                    )

                with col2:
                    st.metric(
                        "Area",
                        f"{area.get('kilometers', 'N/A')} sq km"
                    )

                with col3:
                    st.metric(
                        "Region",
                        data.get("region", "N/A")
                    )

                st.write(
                    "**Official Name:**",
                    names.get("official", "N/A")
                )

                st.write(
                    "**Capital:**",
                    ", ".join(
                        c.get("name", "") for c in capitals
                    ) or "N/A"
                )

                st.write(
                    "**Subregion:**",
                    data.get("subregion", "N/A")
                )

                st.write(
                    "**Currencies:**",
                    ", ".join(
                        c.get("name", "") for c in currencies
                    ) or "N/A"
                )

                st.write(
                    "**Languages:**",
                    ", ".join(
                        l.get("name", "") for l in languages
                    ) or "N/A"
                )

                st.write(
                    "**Timezones:**",
                    ", ".join(
                        data.get("timezones", [])
                    ) or "N/A"
                )

            else:
                st.error("Country not found.")

        except requests.exceptions.RequestException as error:
            st.error(f"Connection error: {error}")

        except Exception as error:
            st.error(f"Something went wrong: {error}")

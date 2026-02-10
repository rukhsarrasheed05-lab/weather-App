import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import os
from dotenv import load_dotenv

# ---------------- LOAD .ENV ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")
load_dotenv(ENV_PATH)

API_KEY = os.getenv("API_KEY")
if not API_KEY:
    st.error("❌ API Key not found in .env")
    st.stop()

 # ------------- CLOUDS HEADER IMAGE -------------
st.markdown("""
<div style="
    width: 100%;
    height: 270px;
    background-image: url('https://media.istockphoto.com/id/1345798185/vector/weather-forecast-app-interface-vector-widget.jpg?s=612x612&w=0&k=20&c=b7tPkRmnwcdN_T4AXAN2HSEjZaDutas8NBI8ASW3Qgg=');
    background-position: center;
    background-size: cover;
    background-repeat: no-repeat;
    border-radius: 0 0 20px 20px;
    margin-bottom: 15px;
">
</div>
""", unsafe_allow_html=True)


# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Weather Dashboard", layout="wide")


# ---------------- AUTO THEME ----------------
current_hour = datetime.now().hour

# White background theme (light mode style)
bg_color = "#A2D0ED"       # Background white
text_color = "black"     # Text dark for visibility
card_color = "#93d9df"   # Card light grey
button_bg = "#FF7F50"    # Button coral
button_text = "white"    # Button text

st.markdown(f"""
<style>
.stApp {{
    background-color: {bg_color};
    color: {text_color};
}}
.stButton>button {{
    background-color: {button_bg};
    color: {button_text};
    border-radius:8px;
}}
/* Fix sidebar & headers text color */
.css-1emrehy, .css-1v3fvcr, .css-1lcbmhc, .css-10trblm {{
    color: {text_color};
}}
</style>
""", unsafe_allow_html=True)

# ---------------- CITY INPUT ----------------
st.title("🌦 Weather Dashboard")
city = st.text_input("Enter City Name", "Karachi")

# ---------------- FETCH WEATHER ----------------
def get_weather(city):
    url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
    return requests.get(url).json()


# ---------------- BUTTON ----------------

if st.button("Get Weather Data"):

    data = get_weather(city)
    
    if data.get("cod") != "200":
        st.error("❌ City not found")
        st.stop()
    
    # ---------------- DATA PROCESSING ----------------
    records = []
    for item in data["list"]:
        records.append({
            "DateTime": datetime.fromtimestamp(item["dt"]),
            "Temperature": item["main"]["temp"],
            "Feels_Like": item["main"]["feels_like"],
            "Humidity": item["main"]["humidity"],
            "Wind_Speed": item["wind"]["speed"]
        })
    
    df = pd.DataFrame(records)
    df["Month"] = df["DateTime"].dt.month
    df["Year"] = df["DateTime"].dt.year
    df["Hour"] = df["DateTime"].dt.hour
    df["Date"] = df["DateTime"].dt.date

    # ---------------- CURRENT WEATHER ----------------
    current = data["list"][0]
    city_info = data["city"]
    sunrise = datetime.fromtimestamp(city_info["sunrise"]).strftime("%H:%M")
    sunset = datetime.fromtimestamp(city_info["sunset"]).strftime("%H:%M")

    st.subheader(f"🌍 Current Weather in {city_info['name']}")
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("🌡 Temp (°C)", current["main"]["temp"])
    col2.metric("🤒 Feels Like", current["main"]["feels_like"])
    col3.metric("💧 Humidity (%)", current["main"]["humidity"])
    col4.metric("🌬 Wind (m/s)", current["wind"]["speed"])
    col5.metric("☁ Condition", current["weather"][0]["description"].title())
    st.caption(f"🌅 Sunrise: {sunrise} | 🌇 Sunset: {sunset}")

    # ---------------- TABS ----------------
    tab1, tab2, tab3, tab4 = st.tabs([
        "⏱ Hourly Details",
        "📊 Trends",
        "🗺 Weather Map",
        "ℹ️ About"
    ])




    # ---------------- HOURLY DETAILS ----------------
    with tab1:
        st.subheader("⏱ Hourly Weather (Next 24 Hours)")
        hourly = df.head(24)

        # Temperature line chart
        fig_temp = px.line(hourly, x="DateTime", y="Temperature", markers=True,
                           title="Hourly Temperature", color_discrete_sequence=['orange'])
        st.plotly_chart(fig_temp, use_container_width=True, key="hourly_temp")

        # Humidity area chart
        fig_hum = px.area(hourly, x="DateTime", y="Humidity", title="Hourly Humidity",
                          color_discrete_sequence=['blue'])
        st.plotly_chart(fig_hum, use_container_width=True, key="hourly_hum")

        # Wind speed line chart
        fig_wind = px.line(hourly, x="DateTime", y="Wind_Speed", title="Hourly Wind Speed",
                           color_discrete_sequence=['green'])
        st.plotly_chart(fig_wind, use_container_width=True, key="hourly_wind")

        # Temperature Heatmap
        st.subheader("🌡 Temperature Heatmap (Next 24 Hours)")
        heatmap_data = hourly.pivot(index="Hour", columns="DateTime", values="Temperature")
        fig_heatmap = px.imshow(
            heatmap_data,
            text_auto=True,
            aspect="auto",
            color_continuous_scale="Oranges",
            title="Hourly Temperature Heatmap"
        )
        st.plotly_chart(fig_heatmap, use_container_width=True, key="hourly_heatmap")

        # Multi-metric comparison
        st.subheader("📊 Temp vs Humidity vs Wind")
        fig_multi = go.Figure()
        fig_multi.add_trace(go.Scatter(
            x=hourly['DateTime'], y=hourly['Temperature'], mode='lines+markers',
            name='Temperature (°C)', line=dict(color='orange')
        ))
        fig_multi.add_trace(go.Scatter(
            x=hourly['DateTime'], y=hourly['Humidity'], mode='lines+markers',
            name='Humidity (%)', line=dict(color='blue')
        ))
        fig_multi.add_trace(go.Scatter(
            x=hourly['DateTime'], y=hourly['Wind_Speed'], mode='lines+markers',
            name='Wind (m/s)', line=dict(color='green')
        ))
        fig_multi.update_layout(
            title="Temperature vs Humidity vs Wind (Next 24 Hours)",
            xaxis_title="Time",
            yaxis_title="Value"
        )
        st.plotly_chart(fig_multi, use_container_width=True, key="multi_metric")

        # Forecast summary table
        st.subheader("📋 Forecast Summary Table")
        st.dataframe(hourly[['DateTime', 'Temperature', 'Feels_Like', 'Humidity', 'Wind_Speed']].reset_index(drop=True))

    # ---------------- TRENDS ----------------
    with tab2:
        st.subheader("📅 Monthly Temperature Trend (Each Date)")
        monthly = df.groupby("Date")["Temperature"].mean().reset_index()
        fig_month = px.line(monthly, x="Date", y="Temperature", markers=True, title="Monthly / Daily Avg Temp",
                            color_discrete_sequence=['orange'])
        st.plotly_chart(fig_month, use_container_width=True, key="monthly_trend")

        st.subheader("📈 Yearly Temperature Trend")
        yearly = df.groupby("Year")["Temperature"].mean().reset_index()
        fig_year = px.line(yearly, x="Year", y="Temperature", markers=True,
                           title="Yearly Average Temperature", color_discrete_sequence=['red'])
        st.plotly_chart(fig_year, use_container_width=True, key="yearly_trend")

        st.subheader("💨 Humidity & Wind Analysis")
        colA, colB = st.columns(2)
        fig_humidity = px.area(hourly, x="DateTime", y="Humidity", title="Hourly Humidity", color_discrete_sequence=['blue'])
        fig_wind2 = px.line(hourly, x="DateTime", y="Wind_Speed", title="Hourly Wind Speed", color_discrete_sequence=['green'])
        colA.plotly_chart(fig_humidity, use_container_width=True, key="colA_hum")
        colB.plotly_chart(fig_wind2, use_container_width=True, key="colB_wind")

    # ---------------- WEATHER MAP ----------------
    with tab3:
        st.subheader("🗺 Live Weather Map")
        layer = st.selectbox(
            "Select Map Layer",
            ["temp_new", "clouds_new", "precipitation_new", "wind_new"]
        )
        map_url = f"https://tile.openweathermap.org/map/{layer}/5/16/10.png?appid={API_KEY}"
        st.image(map_url, caption="Weather Map (OpenWeather)")

    # ---------------- ABOUT ----------------
    with tab4:
        st.markdown("""
        ### 🌦 Ultimate Weather Dashboard

        **Features**
        - City-based live weather
        - Hourly detailed analysis with heatmap
        - Forecast summary table
        - Forecast-based monthly & yearly trends
        - Humidity & wind visualization
        - Multi-metric comparison chart
        - Interactive weather maps
        - Light & Dark Mode
        - Beautiful interactive UI

        **Tech Stack**
        - Python
        - Streamlit
        - Plotly
        - OpenWeather API

        Built for learning & portfolio purposes 🚀
        """)

# # ---------------- DAILY SUGGESTIONS BOX ----------------
# st.subheader("📌 Weather Suggestions for Today")

# # Create 3 rows of metrics
# row1, row2, row3 = st.columns(3)

# # Row 1: Temperature
# temp_max = df['Temperature'].max()
# temp_min = df['Temperature'].min()
# current_temp = df.iloc[0]['Temperature']
# row1.metric(
#     label="🌡 Temperature",
#     value=f"{current_temp}°C",
#     delta=f"Rising with a peak of {temp_max}°C | Overnight low {temp_min}°C"
# )

# # Row 2: Feels Like
# feels_like = df.iloc[0]['Feels_Like']
# row2.metric(
#     label="🤒 Feels Like",
#     value=f"{feels_like}°C",
#     delta="Feels warmer due to humidity"
# )

# # Row 3: Dominant Factor / Cloud Cover
# clouds = data["list"][0]["weather"][0]["description"].title()
# row3.metric(
#     label="☁ Cloud Cover",
#     value=f"{clouds}",
#     delta="Mostly clear today"
# )

# # Row 2: Precipitation, Wind, Humidity
# row4, row5, row6 = st.columns(3)
# precip = "0 cm"  # Example from API
# row4.metric("🌧 Precipitation (Next 24h)", value=precip, delta="No precipitation expected")
# wind_speed = df.iloc[0]['Wind_Speed']
# row5.metric("🌬 Wind", value=f"{wind_speed} km/h", delta="Steady breeze expected")
# humidity = df.iloc[0]['Humidity']
# row6.metric("💧 Humidity", value=f"{humidity}%", delta="Moderate")

# # Row 3: UV, AQI, Visibility
# row7, row8, row9 = st.columns(3)
# uv_index = 6  # Example, can be from API
# row7.metric("🌞 UV Index", value=f"{uv_index} (High)")
# aqi = 112
# row8.metric("🌫 Air Quality (AQI)", value=f"{aqi} (Poor)")
# visibility = 3
# row9.metric("👁 Visibility", value=f"{visibility} km", delta="Good")

# # Row 4: Pressure, Sunrise/Sunset, Moon
# row10, row11, row12 = st.columns(3)
# pressure = 1018
# row10.metric("🌡 Pressure", value=f"{pressure} mb")
# sunrise = datetime.fromtimestamp(data["city"]["sunrise"]).strftime("%H:%M")
# sunset = datetime.fromtimestamp(data["city"]["sunset"]).strftime("%H:%M")
# row11.metric("🌅 Sunrise / 🌇 Sunset", value=f"{sunrise} / {sunset}")
# moonrise = "11:25 AM"
# moonset = "12:27 AM"
# row12.metric("🌙 Moonrise / Moonset", value=f"{moonrise} / {moonset}")


import plotly.express as px
import pandas as pd
from datetime import datetime

# ---------------- DAILY SUGGESTIONS ----------------
st.subheader("📌 Weather Suggestions for Today")

# Colors based on condition
def temp_color(temp):
    if temp > 35:
        return "red"
    elif temp > 25:
        return "orange"
    elif temp > 15:
        return "yellow"
    else:
        return "lightblue"

def humidity_color(hum):
    if hum > 80:
        return "blue"
    elif hum > 50:
        return "lightblue"
    else:
        return "green"

def wind_color(speed):
    if speed > 10:
        return "red"
    elif speed > 5:
        return "orange"
    else:
        return "green"

# Row 1: Temperature
row1, row2, row3 = st.columns(3)
temp_max = df['Temperature'].max()
temp_min = df['Temperature'].min()
current_temp = df.iloc[0]['Temperature']
row1.metric(
    label="🌡 Temperature",
    value=f"{current_temp}°C",
    delta=f"Rising with a peak of {temp_max}°C | Overnight low {temp_min}°C",
    delta_color="inverse"  # works for red/green automatically
)

# Row 2: Feels Like
feels_like = df.iloc[0]['Feels_Like']
row2.metric(
    label="🤒 Feels Like",
    value=f"{feels_like}°C",
    delta="Feels warmer due to humidity"
)

# Row 3: Dominant Factor / Cloud Cover with color
clouds = data["list"][0]["weather"][0]["description"].title()
cloud_color = "gray" if "cloud" in clouds.lower() else "yellow" if "sun" in clouds.lower() else "blue"
row3.metric(
    label="☁ Cloud Cover",
    value=f"{clouds}",
    delta="Mostly clear today",
)

# Row 4: Precipitation, Wind, Humidity
row4, row5, row6 = st.columns(3)
precip = "0 cm"  # example
row4.metric("🌧 Precipitation (Next 24h)", value=precip, delta="No precipitation expected")
wind_speed = df.iloc[0]['Wind_Speed']
row5.metric("🌬 Wind", value=f"{wind_speed} km/h", delta="Steady breeze expected")
humidity = df.iloc[0]['Humidity']
row6.metric("💧 Humidity", value=f"{humidity}%", delta="Moderate")

# Row 5: UV, AQI, Visibility
row7, row8, row9 = st.columns(3)
uv_index = 6
row7.metric("🌞 UV Index", value=f"{uv_index} (High)")
aqi = 112
row8.metric("🌫 Air Quality (AQI)", value=f"{aqi} (Poor)")
visibility = 3
row9.metric("👁 Visibility", value=f"{visibility} km", delta="Good")

# Row 6: Pressure, Sunrise/Sunset, Moon
row10, row11, row12 = st.columns(3)
pressure = 1018
row10.metric("🌡 Pressure", value=f"{pressure} mb")
sunrise = datetime.fromtimestamp(data["city"]["sunrise"]).strftime("%H:%M")
sunset = datetime.fromtimestamp(data["city"]["sunset"]).strftime("%H:%M")
row11.metric("🌅 Sunrise / 🌇 Sunset", value=f"{sunrise} / {sunset}")

# ---------------- MOON INFO ----------------
import ephem
from datetime import date
today = date.today()
moon = ephem.Moon()
moon.compute(today)
moon_phase = moon.phase
if moon_phase < 1:
    phase_text = "🌑 New Moon"
elif moon_phase < 25:
    phase_text = "🌒 Waxing Crescent"
elif moon_phase < 50:
    phase_text = "🌓 First Quarter"
elif moon_phase < 75:
    phase_text = "🌕 Waxing Gibbous"
elif moon_phase < 100:
    phase_text = "🌕 Full Moon"
else:
    phase_text = "🌗 Waning Moon"

moonrise = "11:25 PM"
moonset = "12:27 AM"
row12.metric(f"🌙 Moon: {phase_text}", value=f"{moonrise} / {moonset}", delta_color="inverse")

# ---------------- INTERACTIVE ILLUSTRATION ----------------
# Simple weather icons / emojis chart
weather_icons = {
    "Clear": "☀️",
    "Clouds": "☁️",
    "Rain": "🌧",
    "Snow": "❄️",
    "Thunderstorm": "⛈",
}

current_condition = data["list"][0]["weather"][0]["main"]
icon = weather_icons.get(current_condition, "🌦")
st.markdown(f"<h3 style='text-align:center;font-size:30px;color:white'>Current Condition: {icon} {current_condition}</h3>", unsafe_allow_html=True)

#new
import streamlit as st
from datetime import datetime, date
import pandas as pd

# ---------------- SAMPLE DATA ----------------
# Assume df & data already defined from your weather API
current_temp = df.iloc[0]['Temperature']
temp_max = df['Temperature'].max()
temp_min = df['Temperature'].min()
feels_like = df.iloc[0]['Feels_Like']
humidity = df.iloc[0]['Humidity']
wind_speed = df.iloc[0]['Wind_Speed']
clouds = data["list"][0]["weather"][0]["description"].title()
sunrise = datetime.fromtimestamp(data["city"]["sunrise"]).strftime("%H:%M")
sunset = datetime.fromtimestamp(data["city"]["sunset"]).strftime("%H:%M")

# ---------------- MOON PHASE (simple rough estimation) ----------------
today = date.today()
moon_phase = (today.day % 30)
if moon_phase < 8:
    phase_text = "🌑 New Moon"
elif moon_phase < 15:
    phase_text = "🌓 First Quarter"
elif moon_phase < 22:
    phase_text = "🌕 Full Moon"
else:
    phase_text = "🌗 Last Quarter"
moonrise = "11:25 PM"
moonset = "12:27 AM"

# ---------------- AUTO THEME ----------------
current_hour = datetime.now().hour
if current_hour >= 18 or current_hour < 6:
    bg_color = "#0E1117"
    text_color = "white"
    card_color = "#1f1f1f"
else:
    bg_color = "white"
    text_color = "black"
    card_color = "#f2f2f2"

# ---------------- DATA CARD ----------------
st.markdown(f"""
<div style="background-color:{card_color}; padding:20px; border-radius:15px; box-shadow: 0 4px 8px rgba(0,0,0,0.3);">
    <h2 style="color:{text_color}; text-align:center;">🌦 Weather Suggestions Today</h2>
    <div style="display:flex; justify-content:space-between; flex-wrap:wrap;">
        <div style="flex:1; min-width:150px; padding:10px;">
            <h4 style="color:{text_color};">🌡 Temperature</h4>
            <p style="color:{text_color}; font-size:18px;">{current_temp}°C</p>
            <small style="color:{text_color};">Max: {temp_max}°C | Min: {temp_min}°C</small>
        </div>
        <div style="flex:1; min-width:150px; padding:10px;">
            <h4 style="color:{text_color};">🤒 Feels Like</h4>
            <p style="color:{text_color}; font-size:18px;">{feels_like}°C</p>
            <small style="color:{text_color};">Humidity effect</small>
        </div>
        <div style="flex:1; min-width:150px; padding:10px;">
            <h4 style="color:{text_color};">☁ Cloud Cover</h4>
            <p style="color:{text_color}; font-size:18px;">{clouds}</p>
        </div>
        <div style="flex:1; min-width:150px; padding:10px;">
            <h4 style="color:{text_color};">💧 Humidity</h4>
            <p style="color:{text_color}; font-size:18px;">{humidity}%</p>
        </div>
        <div style="flex:1; min-width:150px; padding:10px;">
            <h4 style="color:{text_color};">🌬 Wind</h4>
            <p style="color:{text_color}; font-size:18px;">{wind_speed} km/h</p>
        </div>
        <div style="flex:1; min-width:150px; padding:10px;">
            <h4 style="color:{text_color};">🌅 Sunrise / 🌇 Sunset</h4>
            <p style="color:{text_color}; font-size:16px;">{sunrise} / {sunset}</p>
        </div>
        <div style="flex:1; min-width:150px; padding:10px;">
            <h4 style="color:{text_color};">🌙 Moon Phase</h4>
            <p style="color:{text_color}; font-size:16px;">{phase_text}</p>
            <small style="color:{text_color};">{moonrise} / {moonset}</small>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

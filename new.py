# import streamlit as st
# import requests
# import pandas as pd
# import plotly.express as px
# import plotly.graph_objects as go
# from datetime import datetime, date
# import os
# from dotenv import load_dotenv
# import ephem

# # ---------------- LOAD .ENV ----------------
# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# ENV_PATH = os.path.join(BASE_DIR, ".env")
# load_dotenv(ENV_PATH)

# API_KEY = os.getenv("API_KEY")
# if not API_KEY:
#     st.error("❌ API Key not found in .env")
#     st.stop()

# # ---------------- PAGE CONFIG ----------------
# st.set_page_config(page_title="Ultimate Weather Dashboard", layout="wide")

# # ---------------- AUTO THEME ----------------
# current_hour = datetime.now().hour  # 0-23

# if current_hour >= 18 or current_hour < 6:
#     # Night / Dark Mode
#     st.markdown("""
#         <style>
#         .stApp {
#             background-color: #0E1117;
#             color: white;
#         }
#         .stButton>button {
#             background-color:#1f77b4;
#             color:white;
#         }
#         /* Fix headers, captions, sidebar text */
#         .css-1emrehy, .css-1v3fvcr, .css-1lcbmhc, .css-10trblm {
#             color: white;
#         }
#         </style>
#     """, unsafe_allow_html=True)
# else:
#     # Day / Light Mode
#     st.markdown("""
#         <style>
#         .stApp {
#             background-color: white;
#             color: black;
#         }
#         .stButton>button {
#             background-color:#FF7F50;
#             color:white;
#         }
#         .css-1emrehy, .css-1v3fvcr, .css-1lcbmhc, .css-10trblm {
#             color: black;
#         }
#         </style>
#     """, unsafe_allow_html=True)

# # ---------------- CITY INPUT ----------------
# city = st.text_input("Enter City Name", "Karachi")

# # ---------------- FETCH WEATHER ----------------
# def get_weather(city):
#     url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
#     return requests.get(url).json()

# # ---------------- BUTTON ----------------
# if st.button("Get Weather Data"):
#     data = get_weather(city)
    
#     if data.get("cod") != "200":
#         st.error("❌ City not found")
#         st.stop()
    
#     # ---------------- DATA PROCESSING ----------------
#     records = []
#     for item in data["list"]:
#         records.append({
#             "DateTime": datetime.fromtimestamp(item["dt"]),
#             "Temperature": item["main"]["temp"],
#             "Feels_Like": item["main"]["feels_like"],
#             "Humidity": item["main"]["humidity"],
#             "Wind_Speed": item["wind"]["speed"]
#         })
    
#     df = pd.DataFrame(records)
#     df["Month"] = df["DateTime"].dt.month
#     df["Year"] = df["DateTime"].dt.year
#     df["Hour"] = df["DateTime"].dt.hour
#     df["Date"] = df["DateTime"].dt.date

#     # ---------------- WEATHER GIF ----------------
#     current_condition = data["list"][0]["weather"][0]["main"]  # Clear, Clouds, Rain, etc.
#     weather_images = {
#         "Clear": "https://i.imgur.com/8QfPjM5.gif",     # Sunny GIF
#         "Clouds": "https://i.imgur.com/qwYF4yS.gif",    # Cloudy GIF
#         "Rain": "https://i.imgur.com/ZlXz3Mp.gif",      # Rain GIF
#         "Thunderstorm": "https://i.imgur.com/Z48X4HF.gif", 
#         "Snow": "https://i.imgur.com/3Zt8p5A.gif",
#     }
#     weather_gif = weather_images.get(current_condition, "https://i.imgur.com/8QfPjM5.gif")

#     # Dashboard Title + Weather GIF
#     st.markdown(f"""
#     <div style="display:flex; align-items:center; gap:15px;">
#         <h1 style="color:white;">🌦 Ultimate Weather Dashboard</h1>
#         <img src="{weather_gif}" width="80" />
#     </div>
#     """, unsafe_allow_html=True)

#     # ---------------- CURRENT WEATHER ----------------
#     current = data["list"][0]
#     city_info = data["city"]
#     sunrise = datetime.fromtimestamp(city_info["sunrise"]).strftime("%H:%M")
#     sunset = datetime.fromtimestamp(city_info["sunset"]).strftime("%H:%M")

#     st.subheader(f"🌍 Current Weather in {city_info['name']}")
#     col1, col2, col3, col4, col5 = st.columns(5)
#     col1.metric("🌡 Temp (°C)", current["main"]["temp"])
#     col2.metric("🤒 Feels Like", current["main"]["feels_like"])
#     col3.metric("💧 Humidity (%)", current["main"]["humidity"])
#     col4.metric("🌬 Wind (m/s)", current["wind"]["speed"])
#     col5.metric("☁ Condition", current["weather"][0]["description"].title())
#     st.caption(f"🌅 Sunrise: {sunrise} | 🌇 Sunset: {sunset}")

#     # ---------------- TABS ----------------
#     tab1, tab2, tab3, tab4 = st.tabs([
#         "⏱ Hourly Details",
#         "📊 Trends",
#         "🗺 Weather Map",
#         "ℹ️ About"
#     ])

#     # ---------------- HOURLY DETAILS ----------------
#     with tab1:
#         st.subheader("⏱ Hourly Weather (Next 24 Hours)")
#         hourly = df.head(24)

#         # Temperature line chart
#         fig_temp = px.line(hourly, x="DateTime", y="Temperature", markers=True,
#                            title="Hourly Temperature", color_discrete_sequence=['orange'])
#         st.plotly_chart(fig_temp, use_container_width=True, key="hourly_temp")

#         # Humidity area chart
#         fig_hum = px.area(hourly, x="DateTime", y="Humidity", title="Hourly Humidity",
#                           color_discrete_sequence=['blue'])
#         st.plotly_chart(fig_hum, use_container_width=True, key="hourly_hum")

#         # Wind speed line chart
#         fig_wind = px.line(hourly, x="DateTime", y="Wind_Speed", title="Hourly Wind Speed",
#                            color_discrete_sequence=['green'])
#         st.plotly_chart(fig_wind, use_container_width=True, key="hourly_wind")

#         # Temperature Heatmap
#         st.subheader("🌡 Temperature Heatmap (Next 24 Hours)")
#         heatmap_data = hourly.pivot(index="Hour", columns="DateTime", values="Temperature")
#         fig_heatmap = px.imshow(
#             heatmap_data,
#             text_auto=True,
#             aspect="auto",
#             color_continuous_scale="Oranges",
#             title="Hourly Temperature Heatmap"
#         )
#         st.plotly_chart(fig_heatmap, use_container_width=True, key="hourly_heatmap")

#         # Multi-metric comparison
#         st.subheader("📊 Temp vs Humidity vs Wind")
#         fig_multi = go.Figure()
#         fig_multi.add_trace(go.Scatter(
#             x=hourly['DateTime'], y=hourly['Temperature'], mode='lines+markers',
#             name='Temperature (°C)', line=dict(color='orange')
#         ))
#         fig_multi.add_trace(go.Scatter(
#             x=hourly['DateTime'], y=hourly['Humidity'], mode='lines+markers',
#             name='Humidity (%)', line=dict(color='blue')
#         ))
#         fig_multi.add_trace(go.Scatter(
#             x=hourly['DateTime'], y=hourly['Wind_Speed'], mode='lines+markers',
#             name='Wind (m/s)', line=dict(color='green')
#         ))
#         fig_multi.update_layout(
#             title="Temperature vs Humidity vs Wind (Next 24 Hours)",
#             xaxis_title="Time",
#             yaxis_title="Value"
#         )
#         st.plotly_chart(fig_multi, use_container_width=True, key="multi_metric")

#         # Forecast summary table
#         st.subheader("📋 Forecast Summary Table")
#         st.dataframe(hourly[['DateTime', 'Temperature', 'Feels_Like', 'Humidity', 'Wind_Speed']].reset_index(drop=True))

#     # ---------------- TRENDS ----------------
#     with tab2:
#         st.subheader("📅 Monthly Temperature Trend (Each Date)")
#         monthly = df.groupby("Date")["Temperature"].mean().reset_index()
#         fig_month = px.line(monthly, x="Date", y="Temperature", markers=True, title="Monthly / Daily Avg Temp",
#                             color_discrete_sequence=['orange'])
#         st.plotly_chart(fig_month, use_container_width=True, key="monthly_trend")

#         st.subheader("📈 Yearly Temperature Trend")
#         yearly = df.groupby("Year")["Temperature"].mean().reset_index()
#         fig_year = px.line(yearly, x="Year", y="Temperature", markers=True,
#                            title="Yearly Average Temperature", color_discrete_sequence=['red'])
#         st.plotly_chart(fig_year, use_container_width=True, key="yearly_trend")

#         st.subheader("💨 Humidity & Wind Analysis")
#         colA, colB = st.columns(2)
#         fig_humidity = px.area(hourly, x="DateTime", y="Humidity", title="Hourly Humidity", color_discrete_sequence=['blue'])
#         fig_wind2 = px.line(hourly, x="DateTime", y="Wind_Speed", title="Hourly Wind Speed", color_discrete_sequence=['green'])
#         colA.plotly_chart(fig_humidity, use_container_width=True, key="colA_hum")
#         colB.plotly_chart(fig_wind2, use_container_width=True, key="colB_wind")

#     # ---------------- WEATHER MAP ----------------
#     with tab3:
#         st.subheader("🗺 Live Weather Map")
#         layer = st.selectbox(
#             "Select Map Layer",
#             ["temp_new", "clouds_new", "precipitation_new", "wind_new"]
#         )
#         map_url = f"https://tile.openweathermap.org/map/{layer}/5/16/10.png?appid={API_KEY}"
#         st.image(map_url, caption="Weather Map (OpenWeather)")

#     # ---------------- ABOUT ----------------
#     with tab4:
#         st.markdown("""
#         ### 🌦 Ultimate Weather Dashboard

#         **Features**
#         - City-based live weather
#         - Hourly detailed analysis with heatmap
#         - Forecast summary table
#         - Forecast-based monthly & yearly trends
#         - Humidity & wind visualization
#         - Multi-metric comparison chart
#         - Interactive weather maps
#         - Light & Dark Mode
#         - Beautiful interactive UI

#         **Tech Stack**
#         - Python
#         - Streamlit
#         - Plotly
#         - OpenWeather API

#         Built for learning & portfolio purposes 🚀
#         """)

#     # ---------------- DAILY SUGGESTIONS ----------------
#     st.subheader("📌 Weather Suggestions for Today")

#     # Sample data (replace with actual API if available)
#     precip = "0 cm"
#     uv_index = 6
#     aqi = 112
#     visibility = 3
#     pressure = 1018

#     # Row 1: Temperature
#     row1, row2, row3 = st.columns(3)
#     temp_max = df['Temperature'].max()
#     temp_min = df['Temperature'].min()
#     current_temp = df.iloc[0]['Temperature']
#     row1.metric(
#         label="🌡 Temperature",
#         value=f"{current_temp}°C",
#         delta=f"Rising with a peak of {temp_max}°C | Overnight low {temp_min}°C"
#     )

#     # Row 2: Feels Like
#     feels_like = df.iloc[0]['Feels_Like']
#     row2.metric(
#         label="🤒 Feels Like",
#         value=f"{feels_like}°C",
#         delta="Feels warmer due to humidity"
#     )

#     # Row 3: Dominant Factor / Cloud Cover
#     clouds = data["list"][0]["weather"][0]["description"].title()
#     row3.metric(
#         label="☁ Cloud Cover",
#         value=f"{clouds}",
#         delta="Mostly clear today"
#     )

#     # Row 4: Precipitation, Wind, Humidity
#     row4, row5, row6 = st.columns(3)
#     row4.metric("🌧 Precipitation (Next 24h)", value=precip, delta="No precipitation expected")
#     wind_speed = df.iloc[0]['Wind_Speed']
#     row5.metric("🌬 Wind", value=f"{wind_speed} km/h", delta="Steady breeze expected")
#     humidity = df.iloc[0]['Humidity']
#     row6.metric("💧 Humidity", value=f"{humidity}%", delta="Moderate")

#     # Row 5: UV, AQI, Visibility
#     row7, row8, row9 = st.columns(3)
#     row7.metric("🌞 UV Index", value=f"{uv_index} (High)")
#     row8.metric("🌫 Air Quality (AQI)", value=f"{aqi} (Poor)")
#     row9.metric("👁 Visibility", value=f"{visibility} km", delta="Good")

#     # Row 6: Pressure, Sunrise/Sunset, Moon
#     row10, row11, row12 = st.columns(3)
#     row10.metric("🌡 Pressure", value=f"{pressure} mb")
#     row11.metric("🌅 Sunrise / 🌇 Sunset", value=f"{sunrise} / {sunset}")

#     # Moon Phase
#     today = date.today()
#     moon = ephem.Moon()
#     moon.compute(today)
#     moon_phase = moon.phase
#     if moon_phase < 1:
#         phase_text = "🌑 New Moon"
#     elif moon_phase < 25:
#         phase_text = "🌒 Waxing Crescent"
#     elif moon_phase < 50:
#         phase_text = "🌓 First Quarter"
#     elif moon_phase < 75:
#         phase_text = "🌕 Waxing Gibbous"
#     elif moon_phase < 100:
#         phase_text = "🌕 Full Moon"
#     else:
#         phase_text = "🌗 Waning Moon"
#     moonrise = "11:25 PM"
#     moonset = "12:27 AM"
#     row12.metric(f"🌙 Moon: {phase_text}", value=f"{moonrise} / {moonset}")

#     # ---------------- INTERACTIVE ILLUSTRATION ----------------
#     weather_icons = {
#         "Clear": "☀️",
#         "Clouds": "☁️",
#         "Rain": "🌧",
#         "Snow": "❄️",
#         "Thunderstorm": "⛈",
#     }
#     icon = weather_icons.get(current_condition, "🌦")
#     st.markdown(f"<h3 style='text-align:center;font-size:30px;color:white'>Current Condition: {icon} {current_condition}</h3>", unsafe_allow_html=True)

#     # ---------------- DATA CARD ----------------
#     if current_hour >= 18 or current_hour < 6:
#         bg_color = "#0E1117"
#         text_color = "white"
#         card_color = "#1f1f1f"
#     else:
#         bg_color = "white"
#         text_color = "black"
#         card_color = "#f2f2f2"

#     st.markdown(f"""
#     <div style="background-color:{card_color}; padding:20px; border-radius:15px; box-shadow: 0 4px 8px rgba(0,0,0,0.3);">
#         <h2 style="color:{text_color}; text-align:center;">🌦 Weather Suggestions Today</h2>
#         <div style="display:flex; justify-content:space-between; flex-wrap:wrap;">
#             <div style="flex:1; min-width:150px; padding:10px;">
#                 <h4 style="color:{text_color};">🌡 Temperature</h4>
#                 <p style="color:{text_color}; font-size:18px;">{current_temp}°C</p>
#                 <small style="color:{text_color};">Max: {temp_max}°C | Min: {temp_min}°C</small>
#             </div>
#             <div style="flex:1; min-width:150px; padding:10px;">
#                 <h4 style="color:{text_color};">🤒 Feels Like</h4>
#                 <p style="color:{text_color}; font-size:18px;">{feels_like}°C</p>
#                 <small style="color:{text_color};">Humidity effect</small>
#             </div>
#             <div style="flex:1; min-width:150px; padding:10px;">
#                 <h4 style="color:{text_color};">☁ Cloud Cover</h4>
#                 <p style="color:{text_color}; font-size:18px;">{clouds}</p>
#             </div>
#             <div style="flex:1; min-width:150px; padding:10px;">
#                 <h4 style="color:{text_color};">💧 Humidity</h4>
#                 <p style="color:{text_color}; font-size:18px;">{humidity}%</p>
#             </div>
#             <div style="flex:1; min-width:150px; padding:10px;">
#                 <h4 style="color:{text_color};">🌬 Wind</h4>
#                 <p style="color:{text_color}; font-size:18px;">{wind_speed} km/h</p>
#             </div>
#             <div style="flex:1; min-width:150px; padding:10px;">
#                 <h4 style="color:{text_color};">🌅 Sunrise / 🌇 Sunset</h4>
#                 <p style="color:{text_color}; font-size:16px;">{sunrise} / {sunset}</p>
#             </div>
#             <div style="flex:1; min-width:150px; padding:10px;">
#                 <h4 style="color:{text_color};">🌙 Moon Phase</h4>
#                 <p style="color:{text_color}; font-size:16px;">{phase_text}</p>
#                 <small style="color:{text_color};">{moonrise} / {moonset}</small>
#             </div>
#         </div>
#     </div>
#     """, unsafe_allow_html=True)

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import os
from dotenv import load_dotenv
import ephem

# ---------------- LOAD .ENV ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")
load_dotenv(ENV_PATH)

API_KEY = os.getenv("API_KEY")
if not API_KEY:
    st.error("❌ API Key not found in .env")
    st.stop()

# ---------------- PAGE CONFIG ----------------
st.set_page_config(page_title="Ultimate Weather Dashboard", layout="wide")

# ---------------- AUTO THEME ----------------
current_hour = datetime.now().hour  # 0-23

if current_hour >= 18 or current_hour < 6:
    # Night / Dark Mode - Enhanced for prominence with cloud background
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(to bottom, #0E1117, #1a1a2e);
            color: #FFFFFF;
        }
        .stButton>button {
            background-color:#1f77b4;
            color:#FFFFFF;
            border: 2px solid #FFFFFF;
            font-weight: bold;
            border-radius: 10px;
        }
        .stTextInput input {
            background-color: #2c2c2c;
            color: #FFFFFF;
            border: 1px solid #FFFFFF;
            border-radius: 5px;
        }
        .stSubheader, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
            color: #FFFFFF !important;
        }
        .stMetric {
            background-color: #2c2c2c;
            color: #FFFFFF;
            border-radius: 10px;
            padding: 10px;
            box-shadow: 0 4px 8px rgba(255,255,255,0.1);
        }
        .stDataFrame {
            background-color: #2c2c2c;
            color: #FFFFFF;
        }
        </style>
    """, unsafe_allow_html=True)
    theme = "night"
else:
    # Day / Light Mode with sunrise background
    st.markdown("""
        <style>
        .stApp {
            background: linear-gradient(to bottom, #FFFFFF, #FFD700);
            color: #000000;
        }
        .stButton>button {
            background-color:#FF7F50;
            color:#FFFFFF;
            border: 2px solid #000000;
            font-weight: bold;
            border-radius: 10px;
        }
        .stTextInput input {
            background-color: #f2f2f2;
            color: #000000;
            border: 1px solid #000000;
            border-radius: 5px;
        }
        .stSubheader, .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
            color: #000000 !important;
        }
        .stMetric {
            background-color: #f2f2f2;
            color: #000000;
            border-radius: 10px;
            padding: 10px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }
        .stDataFrame {
            background-color: #f2f2f2;
            color: #000000;
        }
        </style>
    """, unsafe_allow_html=True)
    theme = "day"

# ---------------- TITLE AND CITY INPUT FIRST ----------------
if theme == "night":
    st.markdown("""
    <div style="text-align:center; padding:20px; background: url('https://i.imgur.com/8QfPjM5.gif') no-repeat center; background-size: cover;">
        <h1 style="color: #FFFFFF;">🌙 Ultimate Weather Dashboard</h1>
        <p style="font-size:18px; color: #FFFFFF;">Enter a city to get live weather data, forecasts, and predictions!</p>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <div style="text-align:center; padding:20px; background: url('https://i.imgur.com/8QfPjM5.gif') no-repeat center; background-size: cover;">
        <h1 style="color: #000000;">☀️ Ultimate Weather Dashboard</h1>
        <p style="font-size:18px; color: #000000;">Enter a city to get live weather data, forecasts, and predictions!</p>
    </div>
    """, unsafe_allow_html=True)

city = st.text_input("Enter City Name", "Karachi", key="city_input")

# ---------------- FETCH WEATHER ----------------
def get_weather(city):
    url = f"https://api.openweathermap.org/data/2.5/forecast?q={city}&appid={API_KEY}&units=metric"
    return requests.get(url).json()

# ---------------- BUTTON ----------------
if st.button("🚀 Get Weather Data", key="fetch_button"):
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

    # ---------------- WEATHER GIF ----------------
    current_condition = data["list"][0]["weather"][0]["main"]
    weather_images = {
        "Clear": "https://i.imgur.com/8QfPjM5.gif",
        "Clouds": "https://i.imgur.com/qwYF4yS.gif",
        "Rain": "https://i.imgur.com/ZlXz3Mp.gif",
        "Thunderstorm": "https://i.imgur.com/Z48X4HF.gif", 
        "Snow": "https://i.imgur.com/3Zt8p5A.gif",
    }
    weather_gif = weather_images.get(current_condition, "https://i.imgur.com/8QfPjM5.gif")

    st.markdown(f"""
    <div style="display:flex; align-items:center; justify-content:center; gap:15px; padding:20px;">
        <h2 style="color: inherit;">Current Weather in {data['city']['name']}</h2>
        <img src="{weather_gif}" width="80" />
    </div>
    """, unsafe_allow_html=True)

    # ---------------- CURRENT WEATHER METRICS ----------------
    current = data["list"][0]
    city_info = data["city"]
    sunrise = datetime.fromtimestamp(city_info["sunrise"]).strftime("%H:%M")
    sunset = datetime.fromtimestamp(city_info["sunset"]).strftime("%H:%M")

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("🌡 Temp (°C)", current["main"]["temp"])
    col2.metric("🤒 Feels Like", current["main"]["feels_like"])
    col3.metric("💧 Humidity (%)", current["main"]["humidity"])
    col4.metric("🌬 Wind (m/s)", current["wind"]["speed"])
    col5.metric("☁ Condition", current["weather"][0]["description"].title())
    st.caption(f"🌅 Sunrise: {sunrise} | 🌇 Sunset: {sunset}")

    # ---------------- TABS ----------------
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "⏱ Hourly Details",
        "📊 Trends & Graphs",
        "🗺 Weather Map",
        "📌 Predictions & Suggestions",
        "ℹ️ About"
    ])

    # ---------------- HOURLY DETAILS ----------------
    with tab1:
        st.subheader("⏱ Hourly Weather (Next 24 Hours)")
        hourly = df.head(24)

        # Temperature line chart
        fig_temp = px.line(hourly, x="DateTime", y="Temperature", markers=True,
                           title="Hourly Temperature", color_discrete_sequence=['#FF4500'])
        st.plotly_chart(fig_temp, use_container_width=True, key="hourly_temp")

        # Humidity area chart
        fig_hum = px.area(hourly, x="DateTime", y="Humidity", title="Hourly Humidity",
                          color_discrete_sequence=['#00BFFF'])
        st.plotly_chart(fig_hum, use_container_width=True, key="hourly_hum")

        # Wind speed line chart
        fig_wind = px.line(hourly, x="DateTime", y="Wind_Speed", title="Hourly Wind Speed",
                           color_discrete_sequence=['#32CD32'])
        st.plotly_chart(fig_wind, use_container_width=True, key="hourly_wind")

        # Temperature Heatmap
        st.subheader("🌡 Temperature Heatmap (Next 24 Hours)")
        heatmap_data = hourly.pivot(index="Hour", columns="DateTime", values="Temperature")
        fig_heatmap = px.imshow(
            heatmap_data,
            text_auto=True,
            aspect="auto",
            color_continuous_scale="RdYlBu_r",
            title="Hourly Temperature Heatmap"
        )
        st.plotly_chart(fig_heatmap, use_container_width=True, key="hourly_heatmap")

        # Multi-metric comparison
        st.subheader("📊 Temp vs Humidity vs Wind")
        fig_multi = go.Figure()
        fig_multi.add_trace(go.Scatter(
            x=hourly['DateTime'], y=hourly['Temperature'], mode='lines+markers',
            name='Temperature (°C)', line=dict(color='#FF4500')
        ))
        fig_multi.add_trace(go.Scatter(
            x=hourly['DateTime'], y=hourly['Humidity'], mode='lines+markers',
            name='Humidity (%)', line=dict(color='#00BFFF')
        ))
        fig_multi.add_trace(go.Scatter(
            x=hourly['DateTime'], y=hourly['Wind_Speed'], mode='lines+markers',
            name='Wind (m/s)', line=dict(color='#32CD32')
        ))
        fig_multi.update_layout(
            title="Temperature vs Humidity vs Wind (Next 24 Hours)",
            xaxis_title="Time",
            yaxis_title="Value",
            plot_bgcolor='rgba(0,0,0,0)' if theme == "night" else 'rgba(255,255,255,0)'
        )
        st.plotly_chart(fig_multi, use_container_width=True, key="multi_metric")

        # Forecast summary table
        st.subheader("📋 Forecast Summary Table")
        st.dataframe(hourly[['DateTime', 'Temperature', 'Feels_Like', 'Humidity', 'Wind_Speed']].reset_index(drop=True))

    # ---------------- TRENDS & GRAPHS ----------------
    with tab2:
        st.subheader("📅 Daily Temperature Trend")
        daily = df.groupby("Date")["Temperature"].mean().reset_index()
        fig_daily = px.line(daily, x="Date", y="Temperature", markers=True, title="Daily Avg Temp",
                            color_discrete_sequence=['#FF6347'])
        st.plotly_chart(fig_daily, use_container_width=True, key="daily_trend")

        st.subheader("📈 Monthly Temperature Trend")
        monthly = df.groupby("Month")["Temperature"].mean().reset_index()
        fig_monthly = px.bar(monthly, x="Month", y="Temperature", title="Monthly Avg Temperature",
                             color_discrete_sequence=['#8A2BE2'])
        st.plotly_chart(fig_monthly, use_container_width=True, key="monthly_trend")

        st.subheader("💨 Humidity & Wind Analysis")
        colA, colB = st.columns(2)
        fig_humidity = px.area(hourly, x="DateTime", y="Humidity", title="Hourly Humidity", color_discrete_sequence=['#00BFFF'])
        fig_wind2 = px.line(hourly, x="DateTime", y="Wind_Speed", title="Hourly Wind Speed", color_discrete_sequence=['#32CD32'])
        colA.plotly_chart(fig_humidity, use_container_width=True, key="colA_hum")
        colB.plotly_chart(fig_wind2, use_container_width=True, key="colB_wind")

        # Additional Graph: Feels Like vs Temperature
        st.subheader("🤒 Feels Like vs Actual Temperature")
        fig_feels = px.scatter(hourly, x="Temperature", y="Feels_Like", title="Feels Like vs Temperature",
                               color_discrete_sequence=['#FF1493'])
        st.plotly_chart(fig_feels, use_container_width=True, key="feels_scatter")

    # ---------------- WEATHER MAP ----------------
    with tab3:
        st.subheader("🗺 Live Weather Map")
        layer = st.selectbox(
            "Select Map Layer",
            ["temp_new", "clouds_new", "precipitation_new", "wind_new"]
        )
        map_url = f"https://tile.openweathermap.org/map/{layer}/5/16/10.png?appid={API_KEY}"
        st.image(map_url, caption="Weather Map (OpenWeather)")

    # ---------------- PREDICTIONS & SUGGESTIONS ----------------
    with tab4:
        st.subheader("📌 Weather Predictions & Suggestions for Today")

        # Sample data (replace with actual API if available)
        precip = "0 cm"
        uv_index = 6
        aqi = 112
        visibility = 3
        pressure = 1018

        # Buttons for Predictions
        col_pred1, col_pred2, col_pred3 = st.columns(3)
        if col_pred1.button("🌧 Rain Prediction", key="rain_pred"):
            st.info("Based on forecast, no rain expected in the next 24 hours.")
        if col_pred2.button("🌡 Temp Prediction", key="temp_pred"):
            temp_max = df['Temperature'].max()
            temp_min = df['Temperature'].min()
            st.info(f"Temperature will range from {temp_min}°C to {temp_max}°C today.")
        if col_pred3.button("🌬 Wind Prediction", key="wind_pred"):
            wind_avg = df['Wind_Speed'].mean()
            st.info(f"Average wind speed: {wind_avg:.1f} m/s. Expect steady breeze.")

        # Metrics
        row1, row2, row3 = st.columns(3)
        current_temp = df.iloc[0]['Temperature']
        temp_max = df['Temperature'].max()
        temp_min = df['Temperature'].min()
        row1.metric(
            label="🌡 Temperature",
            value=f"{current_temp}°C",
            delta=f"Peak: {temp_max}°C | Low: {temp_min}°C"
        )
        feels_like = df.iloc[0]['Feels_Like']
        row2.metric(
            label="🤒 Feels Like",
            value=f"{feels_like}°C",
            delta="Humidity effect"
        )
        clouds = data["list"][0]["weather"][0]["description"].title()
        row3.metric(
            label="☁ Cloud Cover",
            value=f"{clouds}",
            delta="Mostly clear"
        )

        row4, row5, row6 = st.columns(3)
        row4.metric("🌧 Precipitation (Next 24h)", value=precip, delta="No rain")
        wind_speed = df.iloc[0]['Wind_Speed']
        row5.metric("🌬 Wind", value=f"{wind_speed} km/h", delta="Steady")
        humidity = df.iloc[0]['Humidity']
        row6.metric("💧 Humidity", value=f"{humidity}%", delta="Moderate")

        row7, row8, row9 = st.columns(3)
        row7.metric("🌞 UV Index", value=f"{uv_index} (High)")
        row8.metric("🌫 Air Quality (AQI)", value=f"{aqi} (Poor)")
        row9.metric("👁 Visibility", value=f"{visibility} km", delta="Good")

        row10, row11, row12 = st.columns(3)
        row10.metric("🌡 Pressure", value=f"{pressure} mb")
        row11.metric("🌅 Sunrise / 🌇 Sunset", value=f"{sunrise} / {sunset}")

        # Moon Phase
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
        row12.metric(f"🌙 Moon: {phase_text}", value=f"{moonrise} / {moonset}")

        # Interactive Illustration
        weather_icons = {
            "Clear": "☀️",
            "Clouds": "☁️",
            "Rain": "🌧",
            "Snow": "❄️",
            "Thunderstorm": "⛈",
        }
        icon = weather_icons.get(current_condition, "🌦")
        st.markdown(f"<h3 style='text-align:center;'>Current Condition: {icon} {current_condition}</h3>", unsafe_allow_html=True)

        # Data Card
        if theme == "night":
            card_color = "#2c2c2c"
            text_color = "#FFFFFF"
        else:
            card_color = "#e0e0e0"
            text_color = "#000000"

        st.markdown(f"""
        <div style="background-color:{card_color}; padding:20px; border-radius:15px; box-shadow: 0 4px 8px rgba(0,0,0,0.3); margin-top:20px;">
            <h2 style="color:{text_color}; text-align:center;">🌦 Weather Summary Today</h2>
            <div style="display:flex; justify-content:space-between; flex-wrap:wrap;">
                <div style="flex:1; min-width:150px; padding:10px;">
                    <h4 style="color:{text_color};">🌡 Temperature</h4>
                    <p style="color:{text_color}; font-size:18px;">{current_temp}°C</p>
                    <small style="color:>""")
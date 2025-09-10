import requests
import pandas as pd
import matplotlib.pyplot as plt
import gradio as gr

plt.rcParams['figure.figsize'] = (8,4)
API_KEY = "ff78d14b3ca440a592461901250809"

# --- Fetch data ---
def fetch_weather(city):
    url = "http://api.weatherapi.com/v1/forecast.json"
    params = {"key": API_KEY, "q": f"{city}, India", "days": 5, "aqi": "no", "alerts": "no"}
    resp = requests.get(url, params=params, timeout=15)
    resp.raise_for_status()
    return resp.json()

# --- Generate plots & summary ---
def get_weather(city):
    try:
        data = fetch_weather(city)
        curr = data["current"]
        summary = (
            f"🌤 **Current weather in {city}**\n\n"
            f"- Temp: {curr['temp_c']}°C (Feels like {curr['feelslike_c']}°C)\n"
            f"- Condition: {curr['condition']['text']}\n"
            f"- Humidity: {curr['humidity']}%\n"
            f"- Wind: {curr['wind_kph']} kph\n"
        )
        # Forecast dataframe
        days = data["forecast"]["forecastday"]
        df = pd.DataFrame([
            {
                "date": d["date"],
                "Max Temp (°C)": d["day"]["maxtemp_c"],
                "Min Temp (°C)": d["day"]["mintemp_c"],
                "Avg Temp (°C)": d["day"]["avgtemp_c"],
                "Max Wind (kph)": d["day"]["maxwind_kph"],
                "Precip (mm)": d["day"]["totalprecip_mm"],
            }
            for d in days
        ])

        # Plot temperature
        fig1, ax1 = plt.subplots()
        ax1.plot(df["date"], df["Max Temp (°C)"], marker='o', label="Max Temp")
        ax1.plot(df["date"], df["Min Temp (°C)"], marker='o', label="Min Temp")
        ax1.plot(df["date"], df["Avg Temp (°C)"], marker='o', label="Avg Temp")
        ax1.set_title(f"5-Day Temp Forecast for {city}")
        ax1.set_xlabel("Date"); ax1.set_ylabel("Temp (°C)")
        ax1.legend(); ax1.grid(True)

        # Plot wind speed
        fig2, ax2 = plt.subplots()
        ax2.bar(df["date"], df["Max Wind (kph)"], color="skyblue")
        ax2.set_title(f"Wind Speed Forecast for {city}")
        ax2.set_xlabel("Date"); ax2.set_ylabel("Wind (kph)")
        ax2.grid(axis="y")

        return summary, df, fig1, fig2

    except Exception as e:
        return f"⚠️ Error: {e}", None, None, None

# --- Build Gradio UI ---
with gr.Blocks(theme="default") as demo:
    gr.Markdown("# 🌦 Indian Cities Weather Dashboard")
    gr.Markdown("Enter a city (e.g., **Kolkata**, **Delhi**, **Mumbai**) to view weather analytics.")

    city_input = gr.Textbox(label="City", placeholder="Type city name...")
    btn = gr.Button("Get Weather")
    summary = gr.Markdown()
    table = gr.Dataframe()
    plot1 = gr.Plot()
    plot2 = gr.Plot()

    btn.click(fn=get_weather, inputs=city_input, outputs=[summary, table, plot1, plot2])

demo.launch(share=True)

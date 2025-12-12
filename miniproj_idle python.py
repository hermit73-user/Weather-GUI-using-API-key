import tkinter as tk
from tkinter import messagebox
import requests
import datetime
from PIL import Image, ImageTk
import io
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


API_KEY = "7dc804bc349c86896464935c40f556f2"
BASE_URL = "http://api.openweathermap.org/data/2.5/weather?"
FORECAST_URL = "http://api.openweathermap.org/data/2.5/forecast?"

def get_weather(city):
    """Fetch current weather data"""
    complete_url = f"{BASE_URL}q={city}&appid={API_KEY}&units=metric"
    try:
        response = requests.get(complete_url)
        weather_data = response.json()

        if weather_data.get("cod") != 200:
            return None, weather_data.get("message", "City not found or invalid API key.")

        main = weather_data['main']
        sys = weather_data['sys']
        weather = weather_data['weather'][0]

        info = {
            "city": weather_data['name'],
            "country": sys['country'],
            "temperature": f"{main['temp']}°C",
            "pressure": f"{main['pressure']} hPa",
            "humidity": f"{main['humidity']}%",
            "description": weather['description'].title(),
            "icon": weather['icon']
        }
        return info, None

    except requests.exceptions.RequestException:
        return None, "Network Error: Check your internet connection or API URL."
    except Exception as e:
        return None, f"An unexpected error occurred: {e}"

def get_forecast(city):
    """Fetch 5-day forecast (every 3 hours) and return today's hourly temps"""
    complete_url = f"{FORECAST_URL}q={city}&appid={API_KEY}&units=metric"
    try:
        response = requests.get(complete_url)
        forecast_data = response.json()

        if forecast_data.get("cod") != "200":
            return None, None, forecast_data.get("message", "Forecast not available.")

        temps = []
        times = []
        today = datetime.date.today()

        for entry in forecast_data['list']:
            dt_txt = entry['dt_txt']
            dt = datetime.datetime.strptime(dt_txt, "%Y-%m-%d %H:%M:%S")
            if dt.date() == today:
                temps.append(entry['main']['temp'])
                times.append(dt.strftime("%H:%M"))

        return times, temps, None

    except Exception as e:
        return None, None, f"Error fetching forecast: {e}"

def plot_forecast(times, temps):
    """Plot temperature trend chart"""
    fig, ax = plt.subplots(figsize=(5,3))
    ax.plot(times, temps, marker='o', linestyle='-', color='orange')
    ax.set_title("Temperature Trend (Today)")
    ax.set_xlabel("Time (HH:MM)")
    ax.set_ylabel("Temperature (°C)")
    ax.grid(True)
    return fig

def get_weather_icon(icon_code):
    """Fetch weather icon from OpenWeatherMap"""
    url = f"http://openweathermap.org/img/wn/{icon_code}@2x.png"
    response = requests.get(url)
    img_data = response.content
    img = Image.open(io.BytesIO(img_data))
    return ImageTk.PhotoImage(img)

def update_background(condition):
    """Change background color based on weather condition"""
    condition = condition.lower()
    if "cloud" in condition:
        root.config(bg="#d3d3d3")  # light gray
    elif "rain" in condition:
        root.config(bg="#87ceeb")  # sky blue
    elif "clear" in condition:
        root.config(bg="#f0f8ff")  # light azure
    else:
        root.config(bg="#ffe4b5")  # moccasin

def search_weather():
    city_name = city_input.get()
    if not city_name:
        messagebox.showerror("Input Error", "Please enter a city name.")
        return

    weather_info, error = get_weather(city_name)

    if weather_info:
        location_label.config(text=f"Location: {weather_info['city']}, {weather_info['country']}")
        temp_label.config(text=f"Temperature: {weather_info['temperature']}")
        desc_label.config(text=f"Condition: {weather_info['description']}")
        humidity_label.config(text=f"Humidity: {weather_info['humidity']}")
        pressure_label.config(text=f"Pressure: {weather_info['pressure']}")

       
        update_background(weather_info['description'])

        
        icon_img = get_weather_icon(weather_info['icon'])
        icon_label.config(image=icon_img)
        icon_label.image = icon_img  # keep reference

       
        times, temps, forecast_error = get_forecast(city_name)
        if times and temps:
            fig = plot_forecast(times, temps)
            canvas = FigureCanvasTkAgg(fig, master=root)
            canvas.draw()
            canvas.get_tk_widget().pack(pady=10)
        else:
            messagebox.showerror("Forecast Error", forecast_error)

    else:
        location_label.config(text="Location: ---")
        temp_label.config(text="Temperature: ---")
        desc_label.config(text="Condition: ---")
        humidity_label.config(text="Humidity: ---")
        pressure_label.config(text="Pressure: ---")
        icon_label.config(image="")
        messagebox.showerror("Weather Error", error)


root = tk.Tk()
root.title("Weather App 🌤")
root.geometry("550x700")
root.resizable(False, False)
root.config(bg="#f0f8ff")  

tk.Label(root, text="Enter City Name:", font=('Arial', 11), bg=root['bg']).pack(pady=10)
city_input = tk.Entry(root, width=30, font=('Arial', 10))
city_input.pack(pady=5)
tk.Button(root, text="Get Weather", command=search_weather,
          font=('Arial', 10, 'bold'), bg='#4CAF50', fg='white').pack(pady=10)

tk.Label(root, text="--- Current Weather ---", font=('Arial', 12, 'bold'), bg=root['bg']).pack(pady=10)
location_label = tk.Label(root, text="Location: ---", font=('Arial', 10), bg=root['bg'])
location_label.pack()
temp_label = tk.Label(root, text="Temperature: ---", font=('Arial', 10), bg=root['bg'])
temp_label.pack()
desc_label = tk.Label(root, text="Condition: ---", font=('Arial', 10), bg=root['bg'])
desc_label.pack()
humidity_label = tk.Label(root, text="Humidity: ---", font=('Arial', 10), bg=root['bg'])
humidity_label.pack()
pressure_label = tk.Label(root, text="Pressure: ---", font=('Arial', 10), bg=root['bg'])
pressure_label.pack()

icon_label = tk.Label(root, bg=root['bg'])
icon_label.pack(pady=10)

tk.Label(root, text="--- Temperature Trend ---", font=('Arial', 12, 'bold'), bg=root['bg']).pack(pady=10)

root.mainloop()
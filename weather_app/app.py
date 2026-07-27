"""Tkinter-based weather application."""

from __future__ import annotations

from datetime import datetime
from io import BytesIO
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

import requests
from PIL import Image, ImageTk

from config import DEFAULT_CITY
from utils import format_datetime, format_timestamp, to_fahrenheit
from weather_api import WeatherAPIError, get_weather


class WeatherApp(tk.Tk):
    """Main application window."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Professional Weather App")
        self.geometry("980x700")
        self.minsize(900, 650)
        self.configure(bg="#f4f7fb")

        self.search_history: list[str] = []
        self.current_unit = "C"
        self.dark_mode = False
        self.icon_photo: Optional[ImageTk.PhotoImage] = None
        self.last_temp_c = 0.0
        self.last_temp_f = 0.0
        self.last_feels_c = 0.0
        self.last_feels_f = 0.0

        self._build_ui()
        self._update_clock()
        self._load_default_weather()

    def _build_ui(self) -> None:
        """Create the user interface widgets."""
        self.header_frame = tk.Frame(self, bg="#1f3c88")
        self.header_frame.pack(fill=tk.X)

        self.title_label = tk.Label(
            self.header_frame,
            text="Professional Weather App",
            fg="white",
            bg="#1f3c88",
            font=("Segoe UI", 22, "bold"),
            pady=18,
        )
        self.title_label.pack()

        self.controls_frame = tk.Frame(self, bg="#f4f7fb")
        self.controls_frame.pack(fill=tk.X, padx=24, pady=16)

        self.city_entry = tk.Entry(self.controls_frame, width=36, font=("Segoe UI", 12))
        self.city_entry.pack(side=tk.LEFT)
        self.city_entry.bind("<Return>", lambda event: self.fetch_weather())

        ttk.Button(self.controls_frame, text="Get Weather", command=self.fetch_weather).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Button(self.controls_frame, text="Clear", command=self.clear_results).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Button(self.controls_frame, text="Refresh", command=self.fetch_weather).pack(side=tk.LEFT, padx=(10, 0))

        self.unit_var = tk.StringVar(value=self.current_unit)
        unit_menu = ttk.Combobox(self.controls_frame, textvariable=self.unit_var, values=["C", "F"], width=5, state="readonly")
        unit_menu.pack(side=tk.LEFT, padx=(10, 0))
        unit_menu.bind("<<ComboboxSelected>>", lambda event: self.refresh_temperature_display())

        ttk.Button(self.controls_frame, text="Dark Mode", command=self.toggle_theme).pack(side=tk.LEFT, padx=(10, 0))
        ttk.Button(self.controls_frame, text="Copy Summary", command=self.copy_summary).pack(side=tk.LEFT, padx=(10, 0))

        self.status_label = tk.Label(self, text="Enter a city to get started.", bg="#f4f7fb", fg="#4a4a4a", font=("Segoe UI", 11))
        self.status_label.pack(pady=(0, 10))

        self.result_frame = tk.Frame(self, bg="white", bd=1, relief=tk.SOLID)
        self.result_frame.pack(fill=tk.BOTH, expand=True, padx=24, pady=(0, 24))

        self.main_canvas = tk.Canvas(self.result_frame, bg="white", highlightthickness=0)
        self.main_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.scrollbar = ttk.Scrollbar(self.result_frame, orient=tk.VERTICAL, command=self.main_canvas.yview)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.main_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.content_frame = tk.Frame(self.main_canvas, bg="white")
        self.main_canvas.create_window((0, 0), window=self.content_frame, anchor="nw")
        self.content_frame.bind("<Configure>", lambda event: self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all")))

        self._create_result_widgets()

        self.clock_var = tk.StringVar(value="")
        self.clock_label = tk.Label(self, textvariable=self.clock_var, fg="#1f3c88", bg="#f4f7fb", font=("Segoe UI", 10, "bold"))
        self.clock_label.pack(anchor="se", padx=24, pady=(0, 10))

        self._apply_theme()

    def _create_result_widgets(self) -> None:
        """Create labels for weather details."""
        self.weather_icon_label = tk.Label(self.content_frame, bg="white", font=("Segoe UI", 36))
        self.weather_icon_label.grid(row=0, column=0, rowspan=3, padx=(20, 20), pady=20, sticky="n")

        self.summary_label = tk.Label(self.content_frame, text="", font=("Segoe UI", 20, "bold"), bg="white", fg="#1f3c88")
        self.summary_label.grid(row=0, column=1, padx=10, pady=(20, 5), sticky="w")

        self.city_label = tk.Label(self.content_frame, text="", font=("Segoe UI", 13), bg="white", fg="#4a4a4a")
        self.city_label.grid(row=1, column=1, padx=10, pady=2, sticky="w")

        self.time_label = tk.Label(self.content_frame, text="", font=("Segoe UI", 10), bg="white", fg="#6c757d")
        self.time_label.grid(row=2, column=1, padx=10, pady=2, sticky="w")

        self.details_frame = tk.Frame(self.content_frame, bg="white")
        self.details_frame.grid(row=3, column=0, columnspan=3, padx=20, pady=20, sticky="w")

        fields = [
            ("Temperature", "temperature"),
            ("Feels Like", "feels_like"),
            ("Humidity", "humidity"),
            ("Wind Speed", "wind_speed"),
            ("Pressure", "pressure"),
            ("Visibility", "visibility"),
            ("Weather Condition", "condition"),
            ("Country", "country"),
            ("Sunrise", "sunrise"),
            ("Sunset", "sunset"),
            ("Last Updated", "last_updated"),
        ]
        self.detail_labels = {}
        for idx, (label_text, key) in enumerate(fields):
            label = tk.Label(self.details_frame, text=label_text + ":", font=("Segoe UI", 11, "bold"), bg="white", fg="#1f3c88")
            label.grid(row=idx // 2, column=(idx % 2) * 2, sticky="w", padx=(0, 10), pady=6)
            value = tk.Label(self.details_frame, text="", font=("Segoe UI", 11), bg="white", fg="#333333")
            value.grid(row=idx // 2, column=(idx % 2) * 2 + 1, sticky="w", padx=(0, 20), pady=6)
            self.detail_labels[key] = value

        self.history_label = tk.Label(self.content_frame, text="", font=("Segoe UI", 10), bg="white", fg="#6c757d")
        self.history_label.grid(row=4, column=0, columnspan=3, padx=20, pady=(10, 20), sticky="w")

    def _apply_theme(self) -> None:
        """Switch between light and dark visual themes."""
        if self.dark_mode:
            bg = "#101820"
            panel = "#1f2937"
            text = "#f7f8fc"
            muted = "#bfc7d5"
            accent = "#4fc3f7"
        else:
            bg = "#f4f7fb"
            panel = "white"
            text = "#1f3c88"
            muted = "#6c757d"
            accent = "#1f3c88"

        self.configure(bg=bg)
        self.header_frame.configure(bg=accent)
        self.title_label.configure(bg=accent, fg="white")
        self.controls_frame.configure(bg=bg)
        self.status_label.configure(bg=bg, fg=muted)
        self.result_frame.configure(bg=panel)
        self.content_frame.configure(bg=panel)
        self.main_canvas.configure(bg=panel)
        self.weather_icon_label.configure(bg=panel)
        self.summary_label.configure(bg=panel, fg=accent)
        self.city_label.configure(bg=panel, fg=muted)
        self.time_label.configure(bg=panel, fg=muted)
        self.details_frame.configure(bg=panel)
        self.history_label.configure(bg=panel, fg=muted)
        self.clock_label.configure(bg=bg, fg=accent)

        for label in self.detail_labels.values():
            label.configure(bg=panel, fg=text if self.dark_mode else "#333333")

        for child in self.details_frame.winfo_children():
            if isinstance(child, tk.Label):
                child.configure(bg=panel, fg=accent)

    def toggle_theme(self) -> None:
        """Toggle between light and dark mode."""
        self.dark_mode = not self.dark_mode
        button_text = "Light Mode" if self.dark_mode else "Dark Mode"
        self.controls_frame.winfo_children()[5].configure(text=button_text)
        self._apply_theme()

    def _update_clock(self) -> None:
        """Update the current date/time display."""
        self.clock_var.set(datetime.now().strftime("%A, %d %B %Y %H:%M:%S"))
        self.after(1000, self._update_clock)

    def _load_default_weather(self) -> None:
        """Load weather for the default city on startup."""
        self.city_entry.insert(0, DEFAULT_CITY)
        self.fetch_weather()

    def fetch_weather(self) -> None:
        """Fetch and display weather data."""
        city = self.city_entry.get().strip()
        if not city:
            messagebox.showwarning("Input required", "Please enter a city name.")
            return

        self.status_label.config(text="Loading weather data...")
        self.update_idletasks()

        try:
            data = get_weather(city)
        except WeatherAPIError as exc:
            self.status_label.config(text=str(exc))
            messagebox.showerror("Weather Error", str(exc))
            return
        except Exception as exc:  # pragma: no cover - defensive
            self.status_label.config(text="Unexpected error occurred.")
            messagebox.showerror("Unexpected Error", str(exc))
            return

        self._display_weather(data)
        self._save_history(city)

    def _display_weather(self, data: dict) -> None:
        """Render weather details into the UI."""
        self._clear_previous_result()

        weather = data.get("weather", [{}])[0]
        main = data.get("main", {})
        wind = data.get("wind", {})
        sys_data = data.get("sys", {})
        timezone = data.get("timezone", 0)
        visibility = data.get("visibility", 0)

        temperature_c = float(main.get("temp", 0))
        feels_like_c = float(main.get("feels_like", 0))
        temp_f = to_fahrenheit(temperature_c)
        feels_like_f = to_fahrenheit(feels_like_c)
        self.last_temp_c, self.last_temp_f = temperature_c, temp_f
        self.last_feels_c, self.last_feels_f = feels_like_c, feels_like_f

        weather_desc = weather.get("description", "N/A").capitalize()
        icon_id = weather.get("icon", "01d")
        icon_url = f"https://openweathermap.org/img/wn/{icon_id}@2x.png"

        try:
            image_data = requests.get(icon_url, timeout=10)
            image_data.raise_for_status()
            image = Image.open(BytesIO(image_data.content)).convert("RGBA")
            image = image.resize((120, 120))
            self.icon_photo = ImageTk.PhotoImage(image)
            self.weather_icon_label.config(image=self.icon_photo)
        except Exception:
            self.weather_icon_label.config(text="🌤️")

        self.summary_label.config(text=f"{weather_desc} • {self._current_temperature(temperature_c, temp_f)}")
        self.city_label.config(text=f"{data.get('name', 'N/A')}, {sys_data.get('country', 'N/A')}")
        self.time_label.config(text=f"Last updated: {format_datetime(datetime.now())}")

        self.detail_labels["temperature"].config(text=f"{self._current_temperature(temperature_c, temp_f)}")
        self.detail_labels["feels_like"].config(text=f"{self._current_temperature(feels_like_c, feels_like_f)}")
        self.detail_labels["humidity"].config(text=f"{main.get('humidity', 'N/A')} %")
        self.detail_labels["wind_speed"].config(text=f"{wind.get('speed', 'N/A')} m/s")
        self.detail_labels["pressure"].config(text=f"{main.get('pressure', 'N/A')} hPa")
        self.detail_labels["visibility"].config(text=f"{visibility} m")
        self.detail_labels["condition"].config(text=weather_desc)
        self.detail_labels["country"].config(text=sys_data.get("country", "N/A"))
        self.detail_labels["sunrise"].config(text=format_timestamp(sys_data.get("sunrise"), timezone))
        self.detail_labels["sunset"].config(text=format_timestamp(sys_data.get("sunset"), timezone))
        self.detail_labels["last_updated"].config(text=format_datetime(datetime.now()))

        self.status_label.config(text="Weather loaded successfully.")
        self._update_history_text()

    def _clear_previous_result(self) -> None:
        """Reset labels before showing new content."""
        for label in self.detail_labels.values():
            label.config(text="")
        self.summary_label.config(text="")
        self.city_label.config(text="")
        self.time_label.config(text="")
        self.weather_icon_label.config(image="")
        self.weather_icon_label.config(text="")

    def clear_results(self) -> None:
        """Clear the current weather results and input."""
        self.city_entry.delete(0, tk.END)
        self._clear_previous_result()
        self.status_label.config(text="Cleared.")

    def copy_summary(self) -> None:
        """Copy a weather summary to the clipboard."""
        if not self.summary_label.cget("text"):
            messagebox.showinfo("No data", "There is no weather data to copy yet.")
            return
        summary = (
            f"{self.city_label.cget('text')} | {self.summary_label.cget('text')} | "
            f"Humidity: {self.detail_labels['humidity'].cget('text')}"
        )
        self.clipboard_clear()
        self.clipboard_append(summary)
        messagebox.showinfo("Copied", "Weather summary copied to clipboard.")

    def _save_history(self, city: str) -> None:
        """Store successful searches in recent history."""
        city = city.strip().title()
        if city not in self.search_history:
            self.search_history.insert(0, city)
        else:
            self.search_history.remove(city)
            self.search_history.insert(0, city)
        self._update_history_text()

    def _update_history_text(self) -> None:
        """Show recent search history."""
        history = "Recent searches: " + ", ".join(self.search_history[:6]) if self.search_history else "No recent searches yet."
        self.history_label.config(text=history)

    def refresh_temperature_display(self) -> None:
        """Refresh displayed temperature values after unit toggle."""
        if not self.detail_labels["temperature"].cget("text"):
            return
        self.detail_labels["temperature"].config(text=self._current_temperature(self.last_temp_c, self.last_temp_f))
        self.detail_labels["feels_like"].config(text=self._current_temperature(self.last_feels_c, self.last_feels_f))
        self.summary_label.config(text=f"{self.summary_label.cget('text').split(' • ')[0]} • {self._current_temperature(self.last_temp_c, self.last_temp_f)}")

    def _current_temperature(self, celsius: float, fahrenheit: float) -> str:
        """Return the current temperature in the selected unit."""
        if self.unit_var.get() == "F":
            return f"{fahrenheit}°F"
        return f"{celsius}°C"

    def run(self) -> None:
        """Start the Tkinter main loop."""
        self.mainloop()


if __name__ == "__main__":
    app = WeatherApp()
    app.run()

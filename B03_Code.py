import serial
import time
import csv
from datetime import datetime
import numpy as np
import customtkinter as ctk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# 1. Using a Class (Project Requirement)
class SmartDashboard(ctk.CTk):
    def __init__(self, com_port='COM5', baud_rate=9600):
        super().__init__()
        
        # Lists to store data for graphs and NumPy arrays
        self.timestamps = []
        self.hum_data = []
        self.temp_data = []
        self.light_data = []
        self.temp_limit_data = []
        self.light_limit_data = []
        self.recent_temps = [] 
        
        self.start_time = time.time()
        self.csv_filename = 'room_data.csv'
        
        # Serial Connection Setup (Error Handling included)
        try:
            self.arduino = serial.Serial(com_port, baud_rate, timeout=0.1)
            print(f"Connected to {com_port} successfully!\n")
            self.init_csv() # Initialize the CSV file
        except Exception as e:
            print(f"Error: Cannot find the Arduino on {com_port}. Error: {e}")
            self.arduino = None

        # UI Setup
        self.setup_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Start core functions
        self.update_time()
        self.after(100, self.update_data)

    def init_csv(self):
        # 2. Data Logging to CSV (Project Requirement)
        with open(self.csv_filename, 'w', newline='') as file:
            writer = csv.writer(file)
            # Add HeatIndex(C) to the headers
            writer.writerow(["Time", "Humidity(%)", "Temp(C)", "HeatIndex(C)", "Light", "TempLim", "LightLim"])

    def setup_ui(self):
        # Set Dark Mode Theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.geometry("1000x900") 
        self.title("Smart Room Ultimate Dashboard (AI Enabled)")

        # --- Top Section: Title & Date/Time ---
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(pady=10, padx=20, fill="x")

        title_label = ctk.CTkLabel(header_frame, text="Classroom Environment Status", font=("Arial", 24, "bold"))
        title_label.pack(side="left", padx=10)

        self.date_time_label = ctk.CTkLabel(header_frame, text="Loading Date & Time...", font=("Arial", 16, "bold"), text_color="#00BFFF")
        self.date_time_label.pack(side="right", padx=10)

        # --- Middle Section 1: Main Data Dashboard ---
        top_frame = ctk.CTkFrame(self, corner_radius=15)
        top_frame.pack(pady=10, padx=20, fill="x")

        self.temp_label = ctk.CTkLabel(top_frame, text="-- °C", font=("Helvetica", 60, "bold"), text_color="#FF9D00")
        self.temp_label.grid(row=0, column=0, padx=40, pady=20)

        self.status_label = ctk.CTkLabel(top_frame, text="Status: Normal\nTemp Limit: --", font=("Arial", 16), justify="left")
        self.status_label.grid(row=0, column=1, padx=20, pady=20)

        self.hum_label = ctk.CTkLabel(top_frame, text="Humidity\n-- %", font=("Arial", 18), text_color="#00BFFF")
        self.hum_label.grid(row=0, column=2, padx=40, pady=20)

        self.light_label = ctk.CTkLabel(top_frame, text="Light Level\n--", font=("Arial", 18), text_color="#FFD700")
        self.light_label.grid(row=0, column=3, padx=40, pady=20)

        # --- Middle Section 2: AI Insights & Predictions ---
        ai_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#1E1E1E", border_width=2, border_color="#8A2BE2")
        ai_frame.pack(pady=(10, 5), padx=20, fill="x")

        ai_title = ctk.CTkLabel(ai_frame, text="🧠 AI Insights & Predictions", font=("Arial", 16, "bold"), text_color="#8A2BE2")
        ai_title.pack(pady=(10, 5))

        ai_info_frame = ctk.CTkFrame(ai_frame, fg_color="transparent")
        ai_info_frame.pack(pady=5, padx=20, fill="x")

        self.feels_like_label = ctk.CTkLabel(ai_info_frame, text="Feels Like (Heat Index): -- °C", font=("Arial", 16), text_color="#FF6347")
        self.feels_like_label.pack(side="left", padx=40)

        self.prediction_label = ctk.CTkLabel(ai_info_frame, text="AI Prediction: Gathering data...", font=("Arial", 16))
        self.prediction_label.pack(side="right", padx=40)

        # --- Middle Section 3: NumPy Analytics (Now visible on UI) ---
        numpy_frame = ctk.CTkFrame(self, corner_radius=10, fg_color="#2b2b2b")
        numpy_frame.pack(pady=(0, 10), padx=20, fill="x")

        self.numpy_stat_label = ctk.CTkLabel(numpy_frame, text="📊 NumPy Analytics: Gathering data...", font=("Arial", 14, "bold"), text_color="#ADD8E6")
        self.numpy_stat_label.pack(pady=8)

        # --- Bottom Section: Matplotlib Graphs ---
        graph_frame = ctk.CTkFrame(self, corner_radius=15)
        graph_frame.pack(pady=5, padx=20, fill="both", expand=True)

        self.fig = Figure(figsize=(9, 5), dpi=100)
        self.fig.patch.set_facecolor('#2b2b2b') 

        self.ax1 = self.fig.add_subplot(311)
        self.ax2 = self.fig.add_subplot(312)
        self.ax3 = self.fig.add_subplot(313)
        self.fig.tight_layout(pad=3.0)

        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=5)

        self.style_axis(self.ax1)
        self.style_axis(self.ax2)
        self.style_axis(self.ax3)
        self.canvas.draw()

        # Exit Button
        exit_button = ctk.CTkButton(self, text="Disconnect & Exit", font=("Arial", 14, "bold"), 
                                    fg_color="#D22B2B", hover_color="#8B0000", command=self.on_closing)
        exit_button.pack(pady=5)

    def style_axis(self, ax):
        # Custom function to style the graph axes for dark mode
        ax.set_facecolor('#2b2b2b')
        ax.tick_params(colors='white')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')
        for spine in ax.spines.values():
            spine.set_edgecolor('gray')

    def update_time(self):
        # Update the live clock in the UI
        current_time = datetime.now().strftime("%Y-%m-%d  |  %I:%M:%S %p")
        self.date_time_label.configure(text=current_time)
        self.after(1000, self.update_time)

    def update_data(self):
        if self.arduino and self.arduino.in_waiting > 0:
            try:
                line = ""
                # Clear buffer to get only the latest data line
                while self.arduino.in_waiting > 0:
                    line = self.arduino.readline().decode('utf-8').strip()
                
                # Ignore the CSV header text if it gets sent from Arduino
                if line and "Hum" not in line:
                    values = line.split(',')
                    
                    # 6 values expected now: Humidity, Temp, HeatIndex, Light, TempLim, LightLim
                    if len(values) == 6:
                        current_time_sec = time.time() - self.start_time
                        current_time_str = datetime.now().strftime("%H:%M:%S")
                        
                        h = float(values[0])
                        t = float(values[1])
                        heat_index = float(values[2]) # Arduino එකෙන් එන Heat Index එක
                        l = int(float(values[3]))
                        t_lim = float(values[4])
                        l_lim = int(float(values[5]))
                        
                        # Append the latest data to the CSV file
                        with open(self.csv_filename, 'a', newline='') as file:
                            writer = csv.writer(file)
                            writer.writerow([current_time_str, h, t, heat_index, l, t_lim, l_lim])
                        
                        # Update Main Dashboard UI text
                        self.temp_label.configure(text=f"{t:.1f} °C")
                        self.hum_label.configure(text=f"Humidity\n{h} %")
                        self.light_label.configure(text=f"Light Level\n{l}\nLimit: {l_lim}")
                        
                        # Alert Logic Updates (Now uses heat_index instead of normal temp)
                        if heat_index >= t_lim or l <= l_lim:
                            self.status_label.configure(text=f"⚠️ Alert Active!\nTemp Limit: {t_lim} °C", text_color="red")
                            self.temp_label.configure(text_color="red")
                        else:
                            self.status_label.configure(text=f"All Good ☁️\nTemp Limit: {t_lim} °C", text_color="white")
                            self.temp_label.configure(text_color="#FF9D00")

                        # Update AI Insights using Arduino's actual Heat Index
                        self.feels_like_label.configure(text=f"Feels Like (Heat Index): {heat_index:.1f} °C")

                        # Collect data points for plotting and analysis
                        self.timestamps.append(current_time_sec)
                        self.temp_data.append(t)
                        self.light_data.append(l)
                        self.hum_data.append(h)
                        self.temp_limit_data.append(t_lim)
                        self.light_limit_data.append(l_lim)
                        self.recent_temps.append(t)

                        # 3. NumPy Data Processing (Now updates the UI directly)
                        if len(self.temp_data) > 0:
                            np_temps = np.array(self.temp_data)
                            np_lights = np.array(self.light_data)
                            
                            avg_temp = np.mean(np_temps)
                            max_temp = np.max(np_temps)
                            max_light = np.max(np_lights)
                            
                            # Update the UI label instead of the terminal
                            self.numpy_stat_label.configure(text=f"📊 Data Analytics  >>  Avg Temp: {avg_temp:.1f} °C  |  Max Temp: {max_temp:.1f} °C  |  Max Light: {max_light}")

                        # AI Trend Prediction Logic (Updated to 60 readings & 0.3 °C threshold)
                        if len(self.recent_temps) > 60:
                            self.recent_temps.pop(0) 
                        
                        if len(self.recent_temps) == 60:
                            temp_trend = self.recent_temps[-1] - self.recent_temps[0]
                            if temp_trend >= 0.3:
                                self.prediction_label.configure(text="AI Warning: Temp rising fast!", text_color="red")
                            elif temp_trend <= -0.3:
                                self.prediction_label.configure(text="AI Note: Room cooling down.", text_color="#00BFFF")
                            else:
                                self.prediction_label.configure(text="AI Note: Temperature is stable.", text_color="#32CD32")

                        # Limit lists to the last 50 entries to keep graphs neat
                        del self.timestamps[:-50]
                        del self.temp_data[:-50]
                        del self.light_data[:-50]
                        del self.hum_data[:-50]
                        del self.temp_limit_data[:-50]
                        del self.light_limit_data[:-50]

                        # Clear and redraw all 3 graphs
                        self.ax1.cla()
                        self.ax2.cla()
                        self.ax3.cla()

                        # Temperature Plot
                        self.style_axis(self.ax1)
                        self.ax1.plot(self.timestamps, self.temp_data, '#FF4500', linewidth=2, label='Current Temp')
                        self.ax1.plot(self.timestamps, self.temp_limit_data, 'w--', linewidth=1.5, label='Limit')
                        self.ax1.set_title('Temperature vs Limit (°C)', fontsize=10)
                        self.ax1.legend(loc='upper right', facecolor='#2b2b2b', edgecolor='gray', labelcolor='white')

                        # Light Intensity Plot
                        self.style_axis(self.ax2)
                        self.ax2.plot(self.timestamps, self.light_data, '#FFD700', linewidth=2, label='Current Light')
                        self.ax2.plot(self.timestamps, self.light_limit_data, 'w--', linewidth=1.5, label='Limit')
                        self.ax2.set_title('Light Intensity', fontsize=10)
                        self.ax2.legend(loc='upper right', facecolor='#2b2b2b', edgecolor='gray', labelcolor='white')

                        # Humidity Plot
                        self.style_axis(self.ax3)
                        self.ax3.plot(self.timestamps, self.hum_data, '#00BFFF', linewidth=2, label='Humidity')
                        self.ax3.set_title('Humidity (%)', fontsize=10)
                        self.ax3.set_xlabel('Time (seconds)')
                        self.ax3.legend(loc='upper right', facecolor='#2b2b2b', edgecolor='gray', labelcolor='white')

                        self.canvas.draw()
                        
            except ValueError:
                pass # Ignore formatting errors during serial reading
            except Exception as e:
                print(f"\nRead Error: {e}")
                
        # Schedule the next data read
        self.after(100, self.update_data)

    def on_closing(self):
        # Safely close the serial connection when exiting
        if self.arduino and self.arduino.is_open:
            self.arduino.close()
            print("\nArduino safely disconnected!")
        self.quit()
        self.destroy()

# Main Execution
if __name__ == "__main__":
    # Make sure to set your correct COM port here
    app = SmartDashboard(com_port='COM5') 
    app.mainloop()
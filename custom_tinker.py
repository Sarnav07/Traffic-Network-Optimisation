
# -------------------------
# Traffic Simulator GUI (Full Integrated Version)
# -------------------------

import customtkinter as ctk
from PIL import Image
import threading
import time
import networkx as nx
from traffic_animation_pygame_ver105 import run_pygame_animation
import subprocess
import json
import networkx as nx
from networkx.readwrite import json_graph

# -------------------------
# Helper: Pulsating glow animation
# -------------------------
def pulse_button(button, base_color, hover_color, stop_event, speed=0.02):
    """Smoothly pulse a button between base_color and hover_color."""
    def rgb(hex_color):
        hex_color = hex_color.lstrip("#")
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

    def hex_rgb(rgb_tuple):
        return '#%02x%02x%02x' % rgb_tuple

    base_rgb = rgb(base_color)
    hover_rgb = rgb(hover_color)
    direction = 1
    step = 3

    while not stop_event.is_set():
        new_rgb = []
        for b, h in zip(base_rgb, hover_rgb):
            val = b + direction * step
            val = min(max(val, min(b, h)), max(b, h))
            new_rgb.append(val)
        try:
            button.configure(fg_color=hex_rgb(tuple(new_rgb)))
        except:
            break
        if new_rgb == list(hover_rgb):
            direction = -1
        elif new_rgb == list(base_rgb):
            direction = 1
        time.sleep(speed)

# -------------------------
# Main App
# -------------------------
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Traffic Simulator")
        self.geometry("1000x700")
        self.resizable(False, False)
        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")
        self.current_frame = None
        self.switch_frame(MainWindow)
        self.city_graphs = {}

        def create_city_graph(file):
            """
            Loads a city graph from a JSON file saved using
            networkx.readwrite.json_graph.node_link_data().
            """
            with open(file, "r") as f:
                data = json.load(f)

            G = json_graph.node_link_graph(data)
            print(f"✅ Loaded city graph: {len(G.nodes())} nodes, {len(G.edges())} edges")
            return G

        # Example: initialize empty graphs for each city
        self.city_graphs["City 1"] = create_city_graph("pre_compute_data/map1/graph.json")  # populate later
        self.city_graphs["City 2"] = create_city_graph("pre_compute_data/map2/graph.json")
        self.city_graphs["City 3"] = create_city_graph("pre_compute_data/map3/graph.json")
        
    def switch_frame(self, new_frame_class):
        if self.current_frame is not None:
            self.current_frame.destroy()
        self.current_frame = new_frame_class(self)
        self.current_frame.pack(fill="both", expand=True)

# -------------------------
# Main Window
# -------------------------
class MainWindow(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        self.stop_event = threading.Event()

        # Gradient background using CTkCanvas
        self.bg_canvas = ctk.CTkCanvas(self, width=1000, height=700, highlightthickness=0)
        self.bg_canvas.pack(fill="both", expand=True)
        self.bg_canvas.create_rectangle(0, 0, 2000, 550, outline="",
                                        fill="#a8edea")  # base color
        self.bg_canvas.create_rectangle(0, 550, 2000, 2000, outline="",
                                        fill="#fed6e3")  # bottom gradient

        # Foreground card
        self.fg_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=5)
        self.fg_frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.8, relheight=0.8)

        # Title
        self.title_label = ctk.CTkLabel(self.fg_frame,
                                        text="🚦 Traffic Simulator",
                                        font=("Segoe UI", 36, "bold"),
                                        text_color="#222")
        self.title_label.pack(pady=(40, 10))

        # Subtitle
        self.subtitle_label = ctk.CTkLabel(self.fg_frame,
                                           text="Explore, simulate and visualize smart city traffic flow",
                                           font=("Segoe UI", 16, "italic"),
                                           text_color="#444")
        self.subtitle_label.pack(pady=(0, 20))

        # Buttons section
        button_frame = ctk.CTkFrame(self.fg_frame, fg_color="transparent")
        button_frame.pack(pady=40)

        # Custom Map Button
        self.map_button = ctk.CTkButton(button_frame,
                                        text="🗺  Customize Your Own Map",
                                        font=("Segoe UI", 18, "bold"),
                                        height=80, width=250,
                                        corner_radius=15,
                                        fg_color="#27ae60",
                                        hover_color="#2ecc71",
                                        command=self.launch_main_py)
        self.map_button.grid(row=0, column=0, padx=30)

        # Gallery Button
        self.gallery_button = ctk.CTkButton(button_frame,
                                            text="🖼  Open City Gallery",
                                            font=("Segoe UI", 18, "bold"),
                                            height=80, width=250,
                                            corner_radius=15,
                                            fg_color="#2980b9",
                                            hover_color="#3498db",
                                            command=lambda: master.switch_frame(SettingsWindow))
        self.gallery_button.grid(row=0, column=1, padx=30)

        # Exit button (bottom)
        ctk.CTkButton(self.fg_frame,
                      text="Exit",
                      fg_color="#c0392b",
                      hover_color="#e74c3c",
                      font=("Segoe UI", 14, "bold"),
                      corner_radius=10,
                      command=master.destroy).pack(side="bottom", pady=25)
    def launch_main_py(self):
    #Launch the external main.py file
        try:
            subprocess.Popen(["python", "main.py"])
        except Exception as e:
            print(f"Error launching main.py: {e}")

    def destroy(self):
        self.stop_event.set()  # Stop pulsating threads safely
        super().destroy()

# -------------------------
# Dashboard / Map Page
# -------------------------
class DashboardWindow(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        ctk.CTkLabel(self, text="🗺 Customize Map Page (Coming Soon)",
                     font=("Segoe UI", 24)).pack(pady=50)
        ctk.CTkButton(self, text="Back to Home",
                      command=lambda: master.switch_frame(MainWindow)).pack(pady=20)

# -------------------------
# Gallery Page with 3 City Blocks
# Each block has Optimized and Unoptimized images stacked
# -------------------------
# -------------------------
# Gallery Page with 3 City Blocks (Combined Approach)
# One image per city, city name, two buttons stacked vertically
# -------------------------
class SettingsWindow(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)

        # Background gradient (match MainWindow)
        self.bg_canvas = ctk.CTkCanvas(self, width=1000, height=700, highlightthickness=0)
        self.bg_canvas.pack(fill="both", expand=True)
        self.bg_canvas.create_rectangle(0, 0, 2000, 550, outline="", fill="#a8edea")
        self.bg_canvas.create_rectangle(0, 550, 2000, 2000, outline="", fill="#fed6e3")

        # Foreground card (white, centered)
        self.fg_frame = ctk.CTkFrame(self, fg_color="white", corner_radius=25)
        self.fg_frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.8, relheight=0.8)

        # Title
        ctk.CTkLabel(self.fg_frame, text="🖼 City Map Gallery",
                     font=("Segoe UI", 28, "bold"), text_color="#222").pack(pady=20)

        # Gallery frame (transparent to show fg_frame background)
        gallery_frame = ctk.CTkFrame(self.fg_frame, fg_color="transparent")
        gallery_frame.pack(pady=20, padx=20)


        # Define cities with images and JSON
        cities = [
            {"name": "City 1",
             "image": r"pre_compute_data/map1/thumb.png",
             "optimized": "pre_compute_data/map1/optimized2.json",
             "unoptimized": "pre_compute_data/map1/unoptimized2.json",
             "optimized_wait_times":115.457,
             "unoptimized_wait_times":127.183,
                "efficiency":9.25,
             "seed":43},
            {"name": "City 2",
             "image": r"pre_compute_data/map2/thumb.png",
             "optimized": "pre_compute_data/map2/optimized2.json",
             "unoptimized": "pre_compute_data/map2/unoptimized2.json",
             "seed": 42,
             "optimized_wait_times":92.450,
             "unoptimized_wait_times":105.059,
             "efficiency":12.23
             },
            {"name": "City 3",
             "image": r"pre_compute_data/map3/thumb.png",
             "optimized": "pre_compute_data/map3/optimized2.json",
             "unoptimized": "pre_compute_data/map3/unoptimized2.json",
             "optimized_wait_times":87.383,
             "unoptimized_wait_times":98.356,
             "efficiency":11.22,
             "seed":39}
        ]

        self.city_imgs = []

        for col, city in enumerate(cities):
            city_frame = ctk.CTkFrame(gallery_frame, fg_color="transparent")
            city_frame.grid(row=0, column=col, padx=20, pady=10)

            # Load city image
            try:
                img = ctk.CTkImage(
                    light_image=Image.open(city["image"]),
                    dark_image=Image.open(city["image"]),
                    size=(200, 150)
                )
                self.city_imgs.append(img)
                ctk.CTkLabel(city_frame, image=img, text="").pack(pady=5)
            except:
                img = None

            # City name
            ctk.CTkLabel(city_frame, text=city["name"], font=("Segoe UI", 18, "bold"),text_color="#222").pack(pady=(5,2))

            # Buttons stacked vertically
            ctk.CTkButton(city_frame, text="Optimized",
                          fg_color="#27ae60", hover_color="#2ecc71",
                          command=lambda c=city: run_pygame_animation(master.city_graphs[c["name"]], c["optimized"],seed =  c["seed"], average_wait_time= c["optimized_wait_times"] )
                          ).pack(pady=5, ipadx=10, ipady=10)

            ctk.CTkButton(city_frame, text="Unoptimized",
                          fg_color="#e67e22", hover_color="#f39c12",
                          command=lambda c=city: run_pygame_animation(master.city_graphs[c["name"]], c["unoptimized"],seed =  c["seed"], average_wait_time= c["unoptimized_wait_times"])
                          ).pack(pady=5, ipadx=10, ipady=10)
            ctk.CTkLabel(city_frame, 
                         text=f"Efficiency: {city['efficiency']}%",
                         font=("Segoe UI", 14, "italic"),text_color="#262027").pack(pady=(5,0))
            
            

        # Back button
        ctk.CTkButton(self, text="⬅ Back to Home",
                      font=("Segoe UI", 14,"bold"),
                      fg_color="#2980b9", hover_color="#3498db",
                      command=lambda: master.switch_frame(MainWindow)).pack(pady=30)


# -------------------------
# Run the App
# -------------------------
if __name__ == "__main__":
    app = App()
    app.mainloop()

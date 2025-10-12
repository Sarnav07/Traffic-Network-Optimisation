import sys
import customtkinter as ctk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class EndPage(ctk.CTk):
    def __init__(self, awu, awo):
        super().__init__()

        # ---- Window Setup ----
        self.title("Simulation Results")
        self.geometry("800x600")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # ---- Calculations ----
        percent_improvement = ((awu - awo) / awu) * 100 if awu != 0 else 0

        # ---- Title ----
        title = ctk.CTkLabel(
            self,
            text="🚦 Simulation Summary",
            font=("Segoe UI", 32, "bold"),
        )
        title.pack(pady=(30, 10))

        # ---- Stats Frame ----
        stats_frame = ctk.CTkFrame(self, corner_radius=15)
        stats_frame.pack(pady=20, padx=20, fill="x")

        ctk.CTkLabel(
            stats_frame, text=f"Unoptimized Avg Wait Time: {awu:.2f} s", font=("Segoe UI", 20)
        ).pack(pady=5)
        ctk.CTkLabel(
            stats_frame, text=f"Optimized Avg Wait Time: {awo:.2f} s", font=("Segoe UI", 20)
        ).pack(pady=5)
        ctk.CTkLabel(
            stats_frame,
            text=f"Improvement: {percent_improvement:.2f}%",
            font=("Segoe UI", 22, "bold"),
            text_color="green" if percent_improvement > 0 else "red",
        ).pack(pady=10)

        # ---- Graph Section ----
        try:
            df = pd.read_csv("results_log.csv")
            fig, ax = plt.subplots(figsize=(6.5, 3.5), dpi=100)
            ax.plot(df["generation"], df["mean_wait"], marker="o", linewidth=2)

            ax.set_title("Mean Wait Time vs Generation", fontsize=14, fontweight="bold")
            ax.set_xlabel("Generation", fontsize=12)
            ax.set_ylabel("Mean Wait Time (s)", fontsize=12)
            ax.grid(True, linestyle="--", alpha=0.5)

            # Integrate plot into Tkinter
            canvas = FigureCanvasTkAgg(fig, master=self)
            canvas.draw()
            canvas.get_tk_widget().pack(pady=10)
        except Exception as e:
            ctk.CTkLabel(
                self,
                text=f"⚠️ Could not load results_log.csv\n({e})",
                font=("Segoe UI", 16),
                text_color="red",
            ).pack(pady=10)

        # ---- Close Button ----
        ctk.CTkButton(
            self,
            text="Close",
            width=160,
            height=45,
            fg_color="#3B8ED0",
            font=("Segoe UI", 18, "bold"),
            command=self.destroy,
        ).pack(pady=25)

        self.mainloop()


# ---- Run Standalone ----
if __name__ == "__main__":
    awu = float(sys.argv[1])
    awo = float(sys.argv[2])
    EndPage(awu, awo)


import customtkinter as ctk
from main import *

class EndPage(ctk.CTk):
    def __init__(self, awu, awo):
        super().__init__()

        self.title("Simulation Results")
        self.geometry("600x400")

        # Calculate percent improvement
        percent_improvement = ((awu - awo) / awu) * 100 if awu != 0 else 0

        # Title
        ctk.CTkLabel(
            self,
            text="🚦 Simulation Summary",
            font=("Segoe UI", 28, "bold")
        ).pack(pady=(40, 20))

        # Results display
        ctk.CTkLabel(
            self,
            text=f"Unoptimized Average Wait Time: {awu:.2f} seconds",
            font=("Segoe UI", 20)
        ).pack(pady=10)

        ctk.CTkLabel(
            self,
            text=f"Optimized Average Wait Time: {awo:.2f} seconds",
            font=("Segoe UI", 20)
        ).pack(pady=10)

        ctk.CTkLabel(
            self,
            text=f"Improvement: {percent_improvement:.2f}%",
            font=("Segoe UI", 22, "bold"),
            text_color="green" if percent_improvement > 0 else "red"
        ).pack(pady=30)

        # Close button
        ctk.CTkButton(
            self,
            text="Close",
            width=140,
            height=40,
            fg_color="#3B8ED0",
            font=("Segoe UI", 18, "bold"),
            command=self.destroy
        ).pack(pady=20)

        self.mainloop()


# Example standalone run
if __name__ == "__main__":
    awu = sum(unoptimized_times)/5
    awo = best_score
    EndPage(awu, awo)
    

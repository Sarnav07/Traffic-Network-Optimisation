import sys
import customtkinter as ctk

class EndPage(ctk.CTk):
    def __init__(self, awu, awo):
        super().__init__()
        self.title("Simulation Results")
        self.geometry("600x400")

        percent_improvement = ((awu - awo) / awu) * 100 if awu != 0 else 0

        ctk.CTkLabel(self, text="🚦 Simulation Summary", font=("Segoe UI", 28, "bold")).pack(pady=(40, 20))
        ctk.CTkLabel(self, text=f"Unoptimized Average Wait Time: {awu:.2f} s", font=("Segoe UI", 20)).pack(pady=10)
        ctk.CTkLabel(self, text=f"Optimized Average Wait Time: {awo:.2f} s", font=("Segoe UI", 20)).pack(pady=10)
        ctk.CTkLabel(self, text=f"Improvement: {percent_improvement:.2f}%", 
                     font=("Segoe UI", 22, "bold"), 
                     text_color="green" if percent_improvement > 0 else "red").pack(pady=30)

        ctk.CTkButton(self, text="Close", width=140, height=40, fg_color="#3B8ED0",
                      font=("Segoe UI", 18, "bold"), command=self.destroy).pack(pady=20)

        self.mainloop()

if __name__ == "__main__":
    awu = float(sys.argv[1])
    awo = float(sys.argv[2])
    EndPage(awu, awo)

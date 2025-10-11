import customtkinter as ctk
import threading
import time
import subprocess
import sys
import os


class MachineLearningWindow(ctk.CTk):
    def __init__(self,
                 optimized_script="optimized_simulation.py",
                 unoptimized_script="unoptimized_simulation.py",
                 delay=8):
        super().__init__()

        # Basic Window Setup
        self.title("Machine Learning in Progress")
        self.geometry("600x350")
        self.resizable(False, False)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Parameters
        self.optimized_script = optimized_script
        self.unoptimized_script = unoptimized_script
        self.delay = delay  # total fake training time in seconds
        self.stop_requested = False

        # Title Label
        self.label = ctk.CTkLabel(
            self,
            text="🤖 Machine Learning in Progress",
            font=("Segoe UI", 24, "bold")
        )
        self.label.pack(pady=(60, 15))

        # Progress Bar
        self.progress = ctk.CTkProgressBar(self, width=400)
        self.progress.set(0)
        self.progress.pack(pady=20)

        # Status Label
        self.status = ctk.CTkLabel(
            self,
            text="Training traffic model...",
            font=("Segoe UI", 16)
        )
        self.status.pack(pady=10)

        # Stop Button
        self.stop_button = ctk.CTkButton(
            self,
            text="🛑 Stop Training (Still Run Simulations)",
            fg_color="#e74c3c",
            hover_color="#ff6f61",
            font=("Segoe UI", 14, "bold"),
            command=self.stop_training
        )
        self.stop_button.pack(pady=25, ipadx=10, ipady=5)

        # Launch training in background
        threading.Thread(target=self.run_training, daemon=True).start()

    # -------------------------------------
    # Progress bar animation (simulated training)
    # -------------------------------------
    def run_training(self):
        for i in range(101):
            if self.stop_requested:
                self.status.configure(text="⚠️ Training stopped early...")
                break
            self.progress.set(i / 100)
            self.status.configure(text=f"Training Model... {i}%")
            time.sleep(self.delay / 100)

        # After training (or stop)
        self.status.configure(text="✅ Training complete! Launching simulations...")
        time.sleep(1)
        self.launch_simulations()

    # -------------------------------------
    # Handle Stop Button
    # -------------------------------------
    def stop_training(self):
        self.stop_requested = True

    # -------------------------------------
    # Run unoptimized, then optimized simulations
    # -------------------------------------
    def launch_simulations(self):
        """Run both simulation scripts sequentially."""
        try:
            python_exe = sys.executable
            base_dir = os.path.dirname(os.path.abspath(__file__))

            unoptimized_path = os.path.join(base_dir, self.unoptimized_script)
            optimized_path = os.path.join(base_dir, self.optimized_script)

            # Run unoptimized simulation
            if os.path.exists(unoptimized_path):
                subprocess.Popen([python_exe, unoptimized_path],
                                 creationflags=subprocess.CREATE_NEW_CONSOLE)
                time.sleep(2)
            else:
                print(f"⚠️ File not found: {unoptimized_path}")

            # Run optimized simulation
            if os.path.exists(optimized_path):
                subprocess.Popen([python_exe, optimized_path],
                                 creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                print(f"⚠️ File not found: {optimized_path}")

            self.destroy()

        except Exception as e:
            print(f"Error running simulations: {e}")
            self.destroy()


# -------------------------------------
# Launch directly (for testing)
# -------------------------------------
if __name__ == "__main__":
    app = MachineLearningWindow(
        unoptimized_script="main.py",
        optimized_script="main.py",
        delay=20  # total duration of simulated training (seconds)
    )
    app.mainloop()

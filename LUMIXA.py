import os
import sys
import subprocess
import threading
import minecraft_launcher_lib
import customtkinter as ctk
from tkinter import messagebox

# ─────────────────────────────────────────────────────────────
# PATH LOGIC (PRESERVED)
# ─────────────────────────────────────────────────────────────
if getattr(sys, 'frozen', False):
    SCRIPT_DIR = os.path.dirname(sys.executable)
else:
    SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

MC_DIR = os.path.join(SCRIPT_DIR, ".portable_mc")

# ─────────────────────────────────────────────────────────────
# UI CONFIGURATION
# ─────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
PRIMARY_RED = "#D7263D"
BG_DARK = "#0B132B"
CARD_BG = "#141E3C"
TEXT_WHITE = "#FFFFFF"
TEXT_GRAY = "#8E94A2"

class LumixaLauncher(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Setup
        self.title("LUMIXA")
        self.geometry("400x550")
        self.configure(fg_color=BG_DARK)
        self.resizable(False, False)

        # Variables (PRESERVED)
        self.username_var = ctk.StringVar(value="Student")
        self.version_var = ctk.StringVar(value="1.21.10")
        self.use_fabric_var = ctk.BooleanVar(value=True)
        self.status_var = ctk.StringVar(value="Ready to play")

        self.build_ui()

    def build_ui(self):
        # --- Header Section ---
        self.title_label = ctk.CTkLabel(
            self, text="LUMIXA", 
            font=("Inter", 32, "bold"), 
            text_color=PRIMARY_RED
        )
        self.title_label.pack(pady=(40, 0))

        self.subtitle_label = ctk.CTkLabel(
            self, text="Optimization!", 
            font=("Inter", 14), 
            text_color=TEXT_GRAY
        )
        self.subtitle_label.pack(pady=(0, 20))

        # Accent Glow Line
        self.glow_line = ctk.CTkFrame(self, height=2, width=100, fg_color=PRIMARY_RED)
        self.glow_line.pack(pady=(0, 30))

        # --- Main Card ---
        self.card = ctk.CTkFrame(
            self, 
            fg_color=CARD_BG, 
            corner_radius=20,
            border_width=1,
            border_color="#1C2A4D"
        )
        self.card.pack(padx=40, fill="both", expand=True)

        # Username Input
        self.u_label = ctk.CTkLabel(self.card, text="USERNAME", font=("Inter", 10, "bold"), text_color=TEXT_GRAY)
        self.u_label.pack(anchor="w", padx=25, pady=(20, 0))
        
        self.user_entry = ctk.CTkEntry(
            self.card, 
            textvariable=self.username_var,
            height=40,
            fg_color=BG_DARK,
            border_color="#1C2A4D",
            placeholder_text="Enter Username",
            corner_radius=10
        )
        self.user_entry.pack(fill="x", padx=20, pady=(5, 15))

        # Version Input
        self.v_label = ctk.CTkLabel(self.card, text="VERSION", font=("Inter", 10, "bold"), text_color=TEXT_GRAY)
        self.v_label.pack(anchor="w", padx=25, pady=(0, 0))
        
        self.version_entry = ctk.CTkEntry(
            self.card, 
            textvariable=self.version_var,
            height=40,
            fg_color=BG_DARK,
            border_color="#1C2A4D",
            placeholder_text="e.g. 1.20.1",
            corner_radius=10
        )
        self.version_entry.pack(fill="x", padx=20, pady=(5, 15))

        # Fabric Toggle
        self.fabric_switch = ctk.CTkSwitch(
            self.card, 
            text="Use Fabric Loader", 
            variable=self.use_fabric_var,
            progress_color=PRIMARY_RED,
            button_color="#FFFFFF",
            button_hover_color="#EEEEEE",
            font=("Inter", 12)
        )
        self.fabric_switch.pack(pady=(5, 20))

        # --- Footer Section ---
        
        # Progress Bar
        self.progress = ctk.CTkProgressBar(
            self, 
            orientation="horizontal", 
            height=4, 
            progress_color=PRIMARY_RED,
            fg_color="#1C2A4D"
        )
        self.progress.set(0)
        self.progress.pack(fill="x", padx=60, pady=(25, 5))

        # Status Label
        self.status_label = ctk.CTkLabel(
            self, 
            textvariable=self.status_var, 
            font=("Inter", 11), 
            text_color=TEXT_GRAY
        )
        self.status_label.pack()

        # Premium Play Button
        self.play_btn = ctk.CTkButton(
            self, 
            text="PLAY", 
            font=("Inter", 18, "bold"),
            fg_color=PRIMARY_RED,
            hover_color="#FF3B54",
            height=50,
            corner_radius=15,
            command=self.on_play_clicked
        )
        self.play_btn.pack(fill="x", padx=40, pady=(15, 40))

    # ─────────────────────────────────────────────────────────────
    # LOGIC (PRESERVED & WRAPPED)
    # ─────────────────────────────────────────────────────────────
    
    def on_play_clicked(self):
        username = self.username_var.get().strip()
        version = self.version_var.get().strip()
        
        if not username or not version:
            messagebox.showerror("Error", "Please enter a username and version!")
            return
            
        self.play_btn.configure(state="disabled", fg_color="#4A1018")
        threading.Thread(target=self.launch_game, args=(username, version), daemon=True).start()

    def launch_game(self, username, version):
        use_fabric = self.use_fabric_var.get()
        
        def set_status(msg): self.status_var.set(msg)
        def set_progress(val): self.progress.set(val / self.progress_max if hasattr(self, 'progress_max') else 0)
        def set_max(max_val): self.progress_max = max_val

        callback = {
            "setStatus": lambda msg: self.after(0, set_status, msg),
            "setProgress": lambda val: self.after(0, set_progress, val),
            "setMax": lambda max_val: self.after(0, set_max, max_val)
        }

        try:
            target_version = version
            if use_fabric:
                self.status_var.set("Checking Fabric...")
                minecraft_launcher_lib.fabric.install_fabric(version, MC_DIR, callback=callback)
                installed = minecraft_launcher_lib.utils.get_installed_versions(MC_DIR)
                for v in installed:
                    if "fabric" in v["id"] and version in v["id"]:
                        target_version = v["id"]
                        break
            else:
                self.status_var.set("Installing Assets...")
                minecraft_launcher_lib.install.install_minecraft_version(version, MC_DIR, callback=callback)

            options = {"username": username, "uuid": "0" * 32, "token": ""}
            cmd = minecraft_launcher_lib.command.get_minecraft_command(target_version, MC_DIR, options)

            self.status_var.set("Launching...")
            self.progress.set(1.0)
            
            subprocess.Popen(
                cmd, 
                cwd=MC_DIR, 
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0,
                stdin=subprocess.DEVNULL, 
                stdout=subprocess.DEVNULL, 
                stderr=subprocess.DEVNULL
            )
            
            self.after(2000, lambda: self.status_var.set("Game Running!"))
            self.after(2000, lambda: self.play_btn.configure(state="normal", fg_color=PRIMARY_RED))
            
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Launch Error", str(e)))
            self.after(0, lambda: self.play_btn.configure(state="normal", fg_color=PRIMARY_RED))
            self.after(0, lambda: self.status_var.set("Ready to play"))

if __name__ == "__main__":
    app = LumixaLauncher()
    app.mainloop()
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import threading
import queue
import time
from assistant import VoiceAssistant, SR_AVAILABLE

class AssistantGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("J.A.R.V.I.S. Voice Assistant")
        self.root.geometry("500x680")
        self.root.resizable(False, False)
        
        # Main theme colors (Premium Cyberpunk/Dark Glassmorphic)
        self.color_bg = "#0f1016"        # Deep void black
        self.color_card = "#161824"      # Dark slate card background
        self.color_accent = "#00f0ff"    # Cyber neon cyan
        self.color_text = "#ffffff"      # Crisp white
        self.color_muted = "#7a829a"     # Slate gray for secondary text
        self.color_user = "#ff007f"      # Cyber neon pink for user messages
        self.color_jarvis = "#00f0ff"    # Neon cyan for Jarvis messages
        
        # Configure root style
        self.root.configure(bg=self.color_bg)
        
        # Queue for thread-safe UI updates (Initialize first so callbacks work during assistant startup)
        self.update_queue = queue.Queue()
        self.root.after(100, self.process_ui_queue)

        # Assistant core instance
        self.assistant = VoiceAssistant(
            config_path="config.json",
            status_callback=self.set_status_safe,
            log_callback=self.add_log_safe
        )

        # Pulse animation state variables
        self.pulse_radius = 50
        self.pulse_growing = True
        self.animation_active = True
        self.current_status = "Idle"
        
        # Build layout
        self.create_widgets()
        
        # Start background canvas animation
        self.animate_orb()
        
        # Predefined initial greeting in logs
        self.add_log_safe(f"System: J.A.R.V.I.S. loaded successfully. Speech Recognition: {'Available' if SR_AVAILABLE else 'Unavailable'}")
        self.add_log_safe(f"Jarvis: Welcome back. Type a command below or tap the microphone button to speak.")

    def create_widgets(self):
        # 1. Header Frame (Title and Status)
        header_frame = tk.Frame(self.root, bg=self.color_bg, pady=10)
        header_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            header_frame, 
            text="J.A.R.V.I.S.", 
            font=("Segoe UI Black", 24, "italic"), 
            fg=self.color_accent, 
            bg=self.color_bg
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            header_frame, 
            text="PERSONAL VOICE ASSISTANT", 
            font=("Segoe UI", 8, "bold"), 
            fg=self.color_muted, 
            bg=self.color_bg
        )
        subtitle_label.pack()

        # 2. Glowing Orb Canvas
        self.canvas_size = 140
        self.canvas = tk.Canvas(
            self.root, 
            width=self.canvas_size, 
            height=self.canvas_size, 
            bg=self.color_bg, 
            highlightthickness=0
        )
        self.canvas.pack(pady=10)

        # 3. Status Label
        self.status_label = tk.Label(
            self.root, 
            text="STATUS: IDLE", 
            font=("Segoe UI", 10, "bold"), 
            fg=self.color_muted, 
            bg=self.color_bg
        )
        self.status_label.pack()

        # 4. Conversation Log / Log Terminal
        log_container = tk.Frame(self.root, bg=self.color_card, padx=2, pady=2, highlightthickness=1, highlightbackground=self.color_accent)
        log_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Custom Scrollbar
        scrollbar = tk.Scrollbar(log_container, bg=self.color_card, troughcolor=self.color_bg, activebackground=self.color_accent)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.log_text = tk.Text(
            log_container, 
            font=("Consolas", 10), 
            bg=self.color_card, 
            fg=self.color_text,
            insertbackground=self.color_accent, 
            wrap=tk.WORD, 
            yscrollcommand=scrollbar.set,
            borderwidth=0,
            padx=10,
            pady=10,
            state=tk.DISABLED
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.log_text.yview)
        
        # Setup specific text tags for coloring
        self.log_text.tag_config("user", foreground=self.color_user, font=("Consolas", 10, "bold"))
        self.log_text.tag_config("jarvis", foreground=self.color_jarvis, font=("Consolas", 10, "bold"))
        self.log_text.tag_config("system", foreground=self.color_muted, font=("Consolas", 10, "italic"))

        # 5. Bottom Controls (Mic and Text Input)
        controls_frame = tk.Frame(self.root, bg=self.color_bg, pady=10)
        controls_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=20)

        # Keyboard Input frame
        input_frame = tk.Frame(controls_frame, bg=self.color_card, highlightthickness=1, highlightbackground="#2e3040")
        input_frame.pack(fill=tk.X, side=tk.TOP, pady=5)
        
        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(
            input_frame, 
            textvariable=self.entry_var,
            font=("Segoe UI", 11), 
            bg=self.color_card, 
            fg=self.color_text,
            insertbackground=self.color_accent,
            borderwidth=0,
            highlightthickness=0
        )
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10, pady=8)
        self.entry.bind("<Return>", lambda event: self.send_text_command())
        
        # Placeholder behavior
        self.entry_var.set("Type a command and press Enter...")
        self.entry.bind("<FocusIn>", self.clear_placeholder)
        self.entry.bind("<FocusOut>", self.restore_placeholder)

        # Microphone Button
        self.mic_btn = tk.Button(
            controls_frame, 
            text="🎙  TAP TO SPEAK", 
            font=("Segoe UI", 11, "bold"), 
            bg=self.color_accent, 
            fg=self.color_bg,
            activebackground="#00c8d6",
            activeforeground=self.color_bg,
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2",
            command=self.trigger_voice_listening
        )
        self.mic_btn.pack(fill=tk.X, side=tk.TOP, pady=5)
        
        # Hover animations for Mic Button
        self.mic_btn.bind("<Enter>", lambda e: self.mic_btn.config(bg="#a6f7ff"))
        self.mic_btn.bind("<Leave>", lambda e: self.mic_btn.config(bg=self.color_accent))

    # Placeholder handlers
    def clear_placeholder(self, event):
        if self.entry_var.get() == "Type a command and press Enter...":
            self.entry_var.set("")
            self.entry.config(fg=self.color_text)

    def restore_placeholder(self, event):
        if not self.entry_var.get().strip():
            self.entry_var.set("Type a command and press Enter...")
            self.entry.config(fg=self.color_muted)

    # Thread-safe UI update handlers
    def set_status_safe(self, status):
        self.update_queue.put(("status", status))

    def add_log_safe(self, message):
        self.update_queue.put(("log", message))

    def process_ui_queue(self):
        """Processes messages sent from background worker threads to keep Tkinter thread-safe."""
        try:
            while True:
                task_type, data = self.update_queue.get_nowait()
                if task_type == "status":
                    self.current_status = data
                    self.status_label.config(text=f"STATUS: {data.upper()}")
                    if data == "Listening...":
                        self.status_label.config(fg=self.color_accent)
                    elif data == "Processing...":
                        self.status_label.config(fg=self.color_user)
                    elif data == "Speaking...":
                        self.status_label.config(fg="#39ff14") # Neon green
                    else:
                        self.status_label.config(fg=self.color_muted)
                elif task_type == "log":
                    self.log_text.config(state=tk.NORMAL)
                    
                    # Apply specific tags based on message prefix
                    if data.startswith("You said:") or data.startswith("User:"):
                        self.log_text.insert(tk.END, f"{data}\n", "user")
                    elif data.startswith("Jarvis:"):
                        self.log_text.insert(tk.END, f"{data}\n", "jarvis")
                    elif data.startswith("System:") or data.startswith("Warning:") or data.startswith("Error:"):
                        self.log_text.insert(tk.END, f"{data}\n", "system")
                    else:
                        self.log_text.insert(tk.END, f"{data}\n")
                        
                    self.log_text.see(tk.END)
                    self.log_text.config(state=tk.DISABLED)
                self.update_queue.task_done()
        except queue.Empty:
            pass
        self.root.after(100, self.process_ui_queue)

    # User Input Handlers
    def send_text_command(self):
        cmd = self.entry_var.get().strip()
        if not cmd or cmd == "Type a command and press Enter...":
            return
        
        self.entry_var.set("")
        self.add_log_safe(f"User: {cmd}")
        
        # Process command in a background thread to prevent GUI lockup
        t = threading.Thread(target=self.assistant.process_command, args=(cmd,), daemon=True)
        t.start()

    def trigger_voice_listening(self):
        """Launches a background thread to listen to voice, then process it."""
        if not SR_AVAILABLE:
            messagebox.showwarning(
                "Speech Recognition Unavailable", 
                "Speech recognition libraries or PyAudio are not installed correctly on this system. "
                "Please use the text bar to input commands."
            )
            return

        def listen_and_process():
            self.mic_btn.config(state=tk.DISABLED, bg=self.color_muted, text="🎙  LISTENING...")
            try:
                query = self.assistant.listen()
                if query:
                    self.add_log_safe(f"You said: {query}")
                    self.assistant.process_command(query)
            except Exception as e:
                self.add_log_safe(f"Error during listening: {e}")
            finally:
                self.mic_btn.config(state=tk.NORMAL, bg=self.color_accent, text="🎙  TAP TO SPEAK")
                self.set_status_safe("Idle")

        t = threading.Thread(target=listen_and_process, daemon=True)
        t.start()

    # Visual animations
    def animate_orb(self):
        """Animates a glowing holographic AI core orb on the Canvas."""
        if not self.animation_active:
            return

        self.canvas.delete("all")
        
        # Center coordinates
        cx = self.canvas_size // 2
        cy = self.canvas_size // 2
        
        # Base colors depending on assistant status
        if self.current_status == "Listening...":
            color = self.color_accent       # Glowing Cyan
            speed = 3
        elif self.current_status == "Processing...":
            color = self.color_user         # Pulsing Neon Pink
            speed = 5
        elif self.current_status == "Speaking...":
            color = "#39ff14"               # Glowing Neon Green
            speed = 4
        else:
            color = "#1f2d3d"               # Dim Blue-Gray for idle
            speed = 1

        # Calculate animated pulse radius
        if self.pulse_growing:
            self.pulse_radius += 0.5 * speed
            if self.pulse_radius >= 55:
                self.pulse_growing = False
        else:
            self.pulse_radius -= 0.5 * speed
            if self.pulse_radius <= 40:
                self.pulse_growing = True

        r = self.pulse_radius

        # Draw glow ring effects (multiple concentric circles with varying transparency/weights)
        self.canvas.create_oval(cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10, outline=color, width=1)
        self.canvas.create_oval(cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4, outline=color, width=2)
        
        # Draw main core orb
        self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline=self.color_text, width=1, fill=color)
        
        # Draw central battery/reactor core
        self.canvas.create_oval(cx - 15, cy - 15, cx + 15, cy + 15, fill=self.color_text, outline=color, width=2)
        
        # Rotating geometric crosshair overlays for tech aesthetic
        angle = (time.time() * (speed * 0.5)) % (2 * 3.14159)
        import math
        line_len = r - 5
        for i in range(4):
            rot_angle = angle + (i * 3.14159 / 2)
            lx = cx + line_len * math.cos(rot_angle)
            ly = cy + line_len * math.sin(rot_angle)
            self.canvas.create_line(cx, cy, lx, ly, fill=self.color_bg, width=2)

        self.root.after(30, self.animate_orb)

    def close(self):
        self.animation_active = False
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = AssistantGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()

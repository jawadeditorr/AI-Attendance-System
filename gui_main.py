"""
gui_main.py - GUI: Main Dashboard Window.
This is the main window with buttons to navigate to all features.
Uses CustomTkinter for modern look.
"""

import customtkinter as ctk
from gui_register import open_register_window
from gui_attendance import open_attendance_window
from gui_records import open_records_window
from face_encoder import encode_all_faces, get_encoding_stats
import threading
from tkinter import messagebox


class MainApp(ctk.CTk):
    """Main Dashboard Window for AI Attendance System."""

    def __init__(self):
        super().__init__()

        # Window setup
        self.title("AI Attendance System")
        self.geometry("700x550")
        self.resizable(False, False)

        # Theme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self._build_ui()

    def _build_ui(self):
        """Build the main dashboard UI."""

        # ===== Title Frame =====
        title_frame = ctk.CTkFrame(self, fg_color="transparent")
        title_frame.pack(pady=(30, 10))

        title_label = ctk.CTkLabel(
            title_frame,
            text="🎓 AI Attendance System",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack()

        subtitle_label = ctk.CTkLabel(
            title_frame,
            text="Face Recognition Based Attendance Management",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        subtitle_label.pack(pady=(5, 0))

        # ===== Buttons Frame (2x2 Grid) =====
        buttons_frame = ctk.CTkFrame(self, fg_color="transparent")
        buttons_frame.pack(pady=30, padx=40, fill="both", expand=True)

        # Configure grid
        buttons_frame.grid_columnconfigure(0, weight=1)
        buttons_frame.grid_columnconfigure(1, weight=1)
        buttons_frame.grid_rowconfigure(0, weight=1)
        buttons_frame.grid_rowconfigure(1, weight=1)

        # Button 1: Register Students
        btn_register = ctk.CTkButton(
            buttons_frame,
            text="👤  Register Students",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=100,
            corner_radius=15,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=lambda: open_register_window(self)
        )
        btn_register.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        # Button 2: Mark Attendance
        btn_attendance = ctk.CTkButton(
            buttons_frame,
            text="📸  Mark Attendance",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=100,
            corner_radius=15,
            fg_color="#059669",
            hover_color="#047857",
            command=lambda: open_attendance_window(self)
        )
        btn_attendance.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

        # Button 3: View Records
        btn_records = ctk.CTkButton(
            buttons_frame,
            text="📋  View Records",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=100,
            corner_radius=15,
            fg_color="#7C3AED",
            hover_color="#6D28D9",
            command=lambda: open_records_window(self)
        )
        btn_records.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")

        # Button 4: Encode Faces
        btn_encode = ctk.CTkButton(
            buttons_frame,
            text="🔄  Encode Faces",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=100,
            corner_radius=15,
            fg_color="#DC2626",
            hover_color="#B91C1C",
            command=self._encode_faces
        )
        btn_encode.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")

        # ===== Status Bar =====
        self.status_frame = ctk.CTkFrame(self, height=40, corner_radius=10)
        self.status_frame.pack(pady=(0, 20), padx=40, fill="x")

        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="Ready",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(pady=8)

        # Show encoding stats
        self._update_status()

    def _update_status(self):
        """Update status bar with current encoding stats."""
        try:
            total, students = get_encoding_stats()
            self.status_label.configure(
                text=f"📊 Encodings: {total} faces from {students} students loaded"
            )
        except Exception:
            self.status_label.configure(text="Ready — No encodings found. Register students and encode faces.")

    def _encode_faces(self):
        """Run face encoding in a background thread."""
        self.status_label.configure(text="⏳ Encoding faces... Please wait.")
        self.update()

        def run():
            try:
                total, students = encode_all_faces()
                self.after(0, lambda: messagebox.showinfo(
                    "Encoding Complete",
                    f"Successfully encoded {total} faces from {students} students."
                ))
                self.after(0, self._update_status)
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", f"Encoding failed:\n{e}"))
                self.after(0, lambda: self.status_label.configure(text="❌ Encoding failed."))

        thread = threading.Thread(target=run, daemon=True)
        thread.start()

if __name__ == "__main__":
    from database import init_db
    init_db()
    app = MainApp()
    app.mainloop()

"""
gui_attendance.py - GUI: Mark Attendance Window.
User selects a photo, system detects and recognizes faces,
then marks attendance for recognized students.
Uses CustomTkinter for modern look.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import threading
import cv2
import os

from detector import detect_and_recognize, mark_attendance_for_recognized


def open_attendance_window(parent):
    """Open the attendance marking window."""
    AttendanceWindow(parent)


class AttendanceWindow(ctk.CTkToplevel):
    """Attendance Marking Window."""

    def __init__(self, parent):
        super().__init__(parent)

        self.title("Mark Attendance")
        self.geometry("800x650")
        self.resizable(False, False)

        self.recognized_faces = []
        self._build_ui()

        self.grab_set()
        self.focus()

    def _build_ui(self):
        """Build the attendance marking UI."""

        # ===== Title =====
        title = ctk.CTkLabel(
            self, text="📸 Mark Attendance from Photo",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        title.pack(pady=(20, 10))

        # ===== Select Image Button =====
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=5)

        self.select_btn = ctk.CTkButton(
            btn_frame, text="📁 Select Image",
            font=ctk.CTkFont(size=14),
            width=180, height=40,
            command=self._select_and_detect
        )
        self.select_btn.pack(side="left", padx=5)

        self.mark_btn = ctk.CTkButton(
            btn_frame, text="✅ Mark Attendance",
            font=ctk.CTkFont(size=14, weight="bold"),
            width=180, height=40,
            fg_color="#059669", hover_color="#047857",
            command=self._mark_attendance,
            state="disabled"
        )
        self.mark_btn.pack(side="left", padx=5)

        # ===== Image Display =====
        self.image_frame = ctk.CTkFrame(self, corner_radius=15, width=700, height=350)
        self.image_frame.pack(padx=30, pady=10, fill="both", expand=True)
        self.image_frame.pack_propagate(False)

        self.image_label = ctk.CTkLabel(
            self.image_frame,
            text="No image selected\n\nClick 'Select Image' to choose a photo",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        self.image_label.pack(expand=True)

        # ===== Results Frame =====
        results_label = ctk.CTkLabel(
            self, text="Detection Results:",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        results_label.pack(pady=(5, 0), anchor="w", padx=30)

        self.results_frame = ctk.CTkScrollableFrame(self, height=120, corner_radius=10)
        self.results_frame.pack(padx=30, pady=(5, 15), fill="x")

        self.status_label = ctk.CTkLabel(
            self.results_frame,
            text="Waiting for image...",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
        self.status_label.pack()

    def _select_and_detect(self):
        """Select an image and run detection."""
        filepath = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[
                ("Image Files", "*.jpg *.jpeg *.png *.bmp"),
                ("All Files", "*.*")
            ]
        )
        if not filepath:
            return

        # Update UI
        self.status_label.configure(text="⏳ Detecting faces... Please wait.")
        self.select_btn.configure(state="disabled")
        self.mark_btn.configure(state="disabled")
        self.update()

        def run_detection():
            try:
                recognized, annotated = detect_and_recognize(filepath)
                self.recognized_faces = recognized

                # Display annotated image
                if annotated is not None:
                    self.after(0, lambda: self._display_image(annotated))

                # Show results
                self.after(0, lambda: self._show_results(recognized))

                if recognized:
                    self.after(0, lambda: self.mark_btn.configure(state="normal"))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", f"Detection failed:\n{e}"))
                self.after(0, lambda: self.status_label.configure(text="❌ Detection failed."))
            finally:
                self.after(0, lambda: self.select_btn.configure(state="normal"))

        thread = threading.Thread(target=run_detection, daemon=True)
        thread.start()

    def _display_image(self, cv_image):
        """Display an OpenCV image in the image frame."""
        # Convert BGR to RGB
        rgb = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(rgb)

        # Resize to fit the frame
        max_w, max_h = 680, 330
        pil_image.thumbnail((max_w, max_h), Image.LANCZOS)

        # Convert to CTkImage
        ctk_image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image,
                                 size=pil_image.size)

        self.image_label.configure(image=ctk_image, text="")
        self.image_label._image = ctk_image  # Keep reference

    def _show_results(self, recognized):
        """Show detection results in the results frame."""
        # Clear previous results
        for widget in self.results_frame.winfo_children():
            widget.destroy()

        if not recognized:
            ctk.CTkLabel(
                self.results_frame,
                text="No faces detected in this image.",
                font=ctk.CTkFont(size=13),
                text_color="orange"
            ).pack(pady=5)
            return

        for name, bbox, conf in recognized:
            color = "lightgreen" if name != "Unknown" else "#FF6B6B"
            icon = "✅" if name != "Unknown" else "🚨"

            row = ctk.CTkFrame(self.results_frame, fg_color="transparent")
            row.pack(fill="x", pady=2)

            ctk.CTkLabel(
                row,
                text=f"  {icon}  {name}",
                font=ctk.CTkFont(size=13),
                text_color=color
            ).pack(side="left", padx=10)

    def _mark_attendance(self):
        """Mark attendance for recognized faces."""
        if not self.recognized_faces:
            messagebox.showwarning("No Faces", "No faces detected to mark attendance for.")
            return

        results = mark_attendance_for_recognized(self.recognized_faces)

        # Build result message
        msg = ""
        for name, status in results:
            msg += f"{name}: {status}\n"

        messagebox.showinfo("Attendance Results", msg)

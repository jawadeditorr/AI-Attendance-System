"""
gui_register.py - GUI: Student Registration Window.
Register new students, browse face images, view/delete students.
Uses CustomTkinter for modern look.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import tkinter.ttk as ttk
import os
import shutil

from database import add_student, get_all_students, delete_student

# Dataset folder path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")


def open_register_window(parent):
    """Open the student registration window."""
    RegisterWindow(parent)


class RegisterWindow(ctk.CTkToplevel):
    """Student Registration Window."""

    def __init__(self, parent):
        super().__init__(parent)

        self.title("Register Students")
        self.geometry("750x550")
        self.resizable(False, False)

        # Make sure dataset directory exists
        os.makedirs(DATASET_DIR, exist_ok=True)

        self.selected_folder = None
        self._build_ui()
        self._refresh_student_list()

        # Bring window to front
        self.grab_set()
        self.focus()

    def _build_ui(self):
        """Build the registration form UI."""

        # ===== Title =====
        title = ctk.CTkLabel(
            self, text="👤 Register New Student",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        title.pack(pady=(20, 15))

        # ===== Form Frame =====
        form_frame = ctk.CTkFrame(self, corner_radius=15)
        form_frame.pack(padx=30, fill="x")

        # Row 1: Name
        ctk.CTkLabel(form_frame, text="Student Name:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=0, padx=15, pady=(15, 5), sticky="w"
        )
        self.name_entry = ctk.CTkEntry(form_frame, width=250, placeholder_text="e.g. jawad")
        self.name_entry.grid(row=0, column=1, padx=15, pady=(15, 5), sticky="w")

        # Row 2: Roll Number
        ctk.CTkLabel(form_frame, text="Roll Number:", font=ctk.CTkFont(size=14)).grid(
            row=1, column=0, padx=15, pady=5, sticky="w"
        )
        self.roll_entry = ctk.CTkEntry(form_frame, width=250, placeholder_text="e.g. FA24-BCS-000")
        self.roll_entry.grid(row=1, column=1, padx=15, pady=5, sticky="w")

        # Row 3: Department
        ctk.CTkLabel(form_frame, text="Department:", font=ctk.CTkFont(size=14)).grid(
            row=2, column=0, padx=15, pady=5, sticky="w"
        )
        self.dept_entry = ctk.CTkEntry(form_frame, width=250, placeholder_text="e.g. Computer Science")
        self.dept_entry.grid(row=2, column=1, padx=15, pady=5, sticky="w")

        # Row 4: Image Folder
        ctk.CTkLabel(form_frame, text="Face Images:", font=ctk.CTkFont(size=14)).grid(
            row=3, column=0, padx=15, pady=5, sticky="w"
        )
        folder_btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        folder_btn_frame.grid(row=3, column=1, padx=15, pady=5, sticky="w")

        self.folder_btn = ctk.CTkButton(
            folder_btn_frame, text="📁 Browse Folder", width=150,
            command=self._browse_folder
        )
        self.folder_btn.pack(side="left")

        self.folder_label = ctk.CTkLabel(
            folder_btn_frame, text="No folder selected",
            font=ctk.CTkFont(size=11), text_color="gray"
        )
        self.folder_label.pack(side="left", padx=10)

        # Register Button
        self.register_btn = ctk.CTkButton(
            form_frame, text="✅ Register Student",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#059669", hover_color="#047857",
            height=40, command=self._register_student
        )
        self.register_btn.grid(row=4, column=0, columnspan=2, padx=15, pady=15)

        # ===== Students List =====
        list_label = ctk.CTkLabel(
            self, text="📋 Registered Students",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        list_label.pack(pady=(15, 5))

        # Treeview for student list (using ttk inside customtkinter)
        tree_frame = ctk.CTkFrame(self, corner_radius=10)
        tree_frame.pack(padx=30, pady=(0, 10), fill="both", expand=True)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview",
                        background="#2B2B2B", foreground="white",
                        fieldbackground="#2B2B2B", rowheight=28,
                        font=("Segoe UI", 11))
        style.configure("Treeview.Heading",
                        background="#1F1F1F", foreground="white",
                        font=("Segoe UI", 11, "bold"))
        style.map("Treeview", background=[("selected", "#2563EB")])

        columns = ("ID", "Name", "Roll Number", "Department")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=6)

        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")
        self.tree.column("ID", width=50)

        self.tree.pack(padx=10, pady=10, fill="both", expand=True)

        # Delete Button
        del_btn = ctk.CTkButton(
            self, text="🗑️ Delete Selected Student",
            fg_color="#DC2626", hover_color="#B91C1C",
            command=self._delete_student
        )
        del_btn.pack(pady=(0, 15))

    def _browse_folder(self):
        """Open folder dialog to select face images folder."""
        folder = filedialog.askdirectory(title="Select Folder with Face Images")
        if folder:
            self.selected_folder = folder
            folder_name = os.path.basename(folder)
            self.folder_label.configure(text=f"✅ {folder_name}", text_color="lightgreen")

    def _register_student(self):
        """Register a new student."""
        name = self.name_entry.get().strip()
        roll = self.roll_entry.get().strip()
        dept = self.dept_entry.get().strip()

        if not name or not roll or not dept:
            messagebox.showwarning("Missing Info", "Please fill in all fields.")
            return

        if not self.selected_folder:
            messagebox.showwarning("No Images", "Please select a folder with face images.")
            return

        # Add student to database
        student_id = add_student(name, roll, dept)
        if student_id is None:
            messagebox.showerror("Error", f"Roll number '{roll}' already exists!")
            return

        # Copy images to dataset/{student_name}/ folder
        dest_dir = os.path.join(DATASET_DIR, name)
        os.makedirs(dest_dir, exist_ok=True)

        img_count = 0
        for f in os.listdir(self.selected_folder):
            if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                src = os.path.join(self.selected_folder, f)
                dst = os.path.join(dest_dir, f)
                shutil.copy2(src, dst)
                img_count += 1

        messagebox.showinfo(
            "Success",
            f"Student '{name}' registered!\n{img_count} images copied.\n\n"
            f"⚠️ Remember to click 'Encode Faces' from the main menu."
        )

        # Clear form
        self.name_entry.delete(0, "end")
        self.roll_entry.delete(0, "end")
        self.dept_entry.delete(0, "end")
        self.selected_folder = None
        self.folder_label.configure(text="No folder selected", text_color="gray")

        self._refresh_student_list()

    def _refresh_student_list(self):
        """Refresh the student list treeview."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        students = get_all_students()
        for s in students:
            self.tree.insert("", "end", values=s)

    def _delete_student(self):
        """Delete the selected student."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a student to delete.")
            return

        item = self.tree.item(selected[0])
        student_id = item["values"][0]
        student_name = item["values"][1]

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Delete student '{student_name}' and all their records?"
        )
        if confirm:
            delete_student(student_id)

            # Also remove their dataset folder
            dataset_path = os.path.join(DATASET_DIR, student_name)
            if os.path.exists(dataset_path):
                shutil.rmtree(dataset_path)

            messagebox.showinfo("Deleted", f"Student '{student_name}' deleted.")
            self._refresh_student_list()

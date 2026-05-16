"""
gui_records.py - GUI: Attendance Records Viewer Window.
View, filter by date, and export attendance records to CSV.
Uses CustomTkinter for modern look.
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import tkinter.ttk as ttk
from datetime import date

from database import get_attendance_records, export_to_csv


def open_records_window(parent):
    """Open the attendance records window."""
    RecordsWindow(parent)


class RecordsWindow(ctk.CTkToplevel):
    """Attendance Records Viewer Window."""

    def __init__(self, parent):
        super().__init__(parent)

        self.title("Attendance Records")
        self.geometry("850x550")
        self.resizable(False, False)

        self._build_ui()
        self._load_records()

        self.grab_set()
        self.focus()

    def _build_ui(self):
        """Build the records viewer UI."""

        # ===== Title =====
        title = ctk.CTkLabel(
            self, text="📋 Attendance Records",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        title.pack(pady=(20, 10))

        # ===== Filter Frame =====
        filter_frame = ctk.CTkFrame(self, corner_radius=10)
        filter_frame.pack(padx=30, fill="x")

        ctk.CTkLabel(
            filter_frame, text="Filter by Date:",
            font=ctk.CTkFont(size=13)
        ).pack(side="left", padx=(15, 5), pady=10)

        self.date_entry = ctk.CTkEntry(
            filter_frame, width=150,
            placeholder_text="YYYY-MM-DD"
        )
        self.date_entry.pack(side="left", padx=5, pady=10)

        # Pre-fill with today's date
        self.date_entry.insert(0, date.today().isoformat())

        filter_btn = ctk.CTkButton(
            filter_frame, text="🔍 Filter", width=100,
            command=self._filter_records
        )
        filter_btn.pack(side="left", padx=5, pady=10)

        show_all_btn = ctk.CTkButton(
            filter_frame, text="📋 Show All", width=100,
            fg_color="#7C3AED", hover_color="#6D28D9",
            command=self._load_records
        )
        show_all_btn.pack(side="left", padx=5, pady=10)

        export_btn = ctk.CTkButton(
            filter_frame, text="📥 Export CSV", width=120,
            fg_color="#059669", hover_color="#047857",
            command=self._export_csv
        )
        export_btn.pack(side="right", padx=15, pady=10)

        # ===== Records Table =====
        table_frame = ctk.CTkFrame(self, corner_radius=10)
        table_frame.pack(padx=30, pady=15, fill="both", expand=True)

        # Style the treeview
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Records.Treeview",
                        background="#2B2B2B", foreground="white",
                        fieldbackground="#2B2B2B", rowheight=28,
                        font=("Segoe UI", 11))
        style.configure("Records.Treeview.Heading",
                        background="#1F1F1F", foreground="white",
                        font=("Segoe UI", 11, "bold"))
        style.map("Records.Treeview", background=[("selected", "#2563EB")])

        columns = ("ID", "Name", "Roll No", "Department", "Date", "Time", "Status")
        self.tree = ttk.Treeview(
            table_frame, columns=columns, show="headings",
            style="Records.Treeview"
        )

        # Configure columns
        col_widths = {"ID": 40, "Name": 130, "Roll No": 110,
                      "Department": 120, "Date": 100, "Time": 80, "Status": 80}
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=col_widths.get(col, 100), anchor="center")

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", padx=(10, 0), pady=10, fill="both", expand=True)
        scrollbar.pack(side="right", fill="y", pady=10, padx=(0, 10))

        # ===== Count Label =====
        self.count_label = ctk.CTkLabel(
            self, text="",
            font=ctk.CTkFont(size=12), text_color="gray"
        )
        self.count_label.pack(pady=(0, 15))

    def _load_records(self, date_filter=None):
        """Load and display attendance records."""
        # Clear table
        for item in self.tree.get_children():
            self.tree.delete(item)

        records = get_attendance_records(date_filter)

        for r in records:
            self.tree.insert("", "end", values=r)

        # Update count
        filter_text = f" for {date_filter}" if date_filter else ""
        self.count_label.configure(text=f"Total records{filter_text}: {len(records)}")

    def _filter_records(self):
        """Filter records by the entered date."""
        date_str = self.date_entry.get().strip()
        if not date_str:
            messagebox.showwarning("No Date", "Please enter a date (YYYY-MM-DD).")
            return
        self._load_records(date_filter=date_str)

    def _export_csv(self):
        """Export records to CSV file."""
        filepath = filedialog.asksaveasfilename(
            title="Save CSV",
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialname=f"attendance_{date.today().isoformat()}.csv"
        )
        if not filepath:
            return

        date_str = self.date_entry.get().strip() or None
        count = export_to_csv(filepath, date_str)
        messagebox.showinfo("Exported", f"Exported {count} records to:\n{filepath}")

from database import init_db
from gui_main import MainApp


def main():
    """Initialize database and start the application."""
    print("[INFO] Initializing database...")
    init_db()

    print("[INFO] Starting AI Attendance System...")
    app = MainApp()
    app.mainloop()


if __name__ == "__main__":
    main()

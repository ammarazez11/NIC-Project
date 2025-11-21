import customtkinter as ctk
from ui.main_window import NICApp

def main():
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    
    app = NICApp()
    app.mainloop()

if __name__ == "__main__":
    main()

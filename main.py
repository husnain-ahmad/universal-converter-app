"""Main application file for the Universal Converter.

This file initializes the main application window, sets up the UI frames for
image conversion, compression, and PDF tools, and handles navigation and
drag-and-drop functionality.
"""

import customtkinter
import windnd
import os
import ctypes
import sys
def enforce_single_instance():
    mutex_name = "Global\\UniversalConverter_Unique_Mutex_Lock"
    kernel32 = ctypes.windll.kernel32
    user32 = ctypes.windll.user32
    mutex = kernel32.CreateMutexW(None, False, mutex_name)
    if kernel32.GetLastError() == 183:
        hwnd = user32.FindWindowW(None, "Universal Converter")
        if hwnd:
            user32.ShowWindow(hwnd, 9)
            user32.SetForegroundWindow(hwnd)
        sys.exit(0)
enforce_single_instance()

from theme_fonts import Theme, Fonts
from image_converter import setup_image_converter
from image_compressor import setup_image_compressor
from pdf_tools import setup_pdf_tools


# --- Main App ---
customtkinter.set_appearance_mode("dark")
app = customtkinter.CTk(fg_color=Theme.APP_BG)
app.title("Universal Converter")
app.minsize(950, 650)

# --- Main Layout ---
app.grid_columnconfigure(0, weight=1)
app.grid_rowconfigure(1, weight=1)

# --- Top Bar ---
top_bar_frame = customtkinter.CTkFrame(app, corner_radius=0, fg_color=Theme.SIDEBAR_BG)
top_bar_frame.grid(row=0, column=0, sticky="ew")
top_bar_frame.grid_columnconfigure(0, weight=1)

app_title = customtkinter.CTkLabel(top_bar_frame, text="Universal Converter", font=Fonts.TITLE, anchor="w")
app_title.grid(row=0, column=0, padx=20, pady=10)

# --- Tabbed Interface ---
tab_view = customtkinter.CTkTabview(app, fg_color=Theme.CONTENT_BG)
tab_view.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)

tab_view.add("Home")
tab_view.add("Converter")
tab_view.add("Compressor")
tab_view.add("PDF")
tab_view.add("Settings")
tab_view.add("About")

# --- Home Dashboard ---
home_tab = tab_view.tab("Home")
home_tab.grid_columnconfigure(0, weight=1)
home_tab.grid_rowconfigure(1, weight=1)


home_title = customtkinter.CTkLabel(home_tab, text="Welcome to Universal Converter", font=Fonts.TITLE, anchor="center")
home_title.grid(row=0, column=0, padx=20, pady=20, sticky="ew")


action_buttons_frame = customtkinter.CTkFrame(home_tab, fg_color="transparent")
action_buttons_frame.grid(row=1, column=0, sticky="nsew")
action_buttons_frame.grid_columnconfigure(0, weight=1)
action_buttons_frame.grid_columnconfigure(1, weight=1)
action_buttons_frame.grid_columnconfigure(2, weight=1)


def create_action_button(frame, text, command):
    button = customtkinter.CTkButton(
        frame, text=text, command=command,
        font=Fonts.BUTTON, height=100, corner_radius=Theme.CORNER_RADIUS,
        fg_color=Theme.BUTTON_COLOR, hover_color=Theme.BUTTON_HOVER
    )
    return button


image_converter_button = create_action_button(action_buttons_frame, "🖼️ Image Converter", lambda: tab_view.set("Converter"))
image_converter_button.grid(row=0, column=0, padx=20, pady=20, sticky="ew")

image_compressor_button = create_action_button(action_buttons_frame, "🗜️ Image Compressor", lambda: tab_view.set("Compressor"))
image_compressor_button.grid(row=0, column=1, padx=20, pady=20, sticky="ew")

pdf_tools_button = create_action_button(action_buttons_frame, "📄 PDF Tools", lambda: tab_view.set("PDF"))
pdf_tools_button.grid(row=0, column=2, padx=20, pady=20, sticky="ew")

footer_label = customtkinter.CTkLabel(home_tab, text="Developed by Husnain Ahmad", font=Fonts.SMALL, anchor="center")
footer_label.grid(row=2, column=0, padx=20, pady=10, sticky="ew")



# --- Global Status Bar ---
status_bar_frame = customtkinter.CTkFrame(app, height=30, corner_radius=0, fg_color=Theme.SIDEBAR_BG)
status_bar_frame.grid(row=2, column=0, sticky="ew")
status_bar_frame.grid_columnconfigure(0, weight=1)

status_bar_label = customtkinter.CTkLabel(status_bar_frame, text="", font=Fonts.SMALL, anchor="w")
status_bar_label.grid(row=0, column=0, padx=10, pady=5, sticky="ew")

def update_status_bar(message, color="gray"):
    status_bar_label.configure(text=message, text_color=color)
    app.update_idletasks()

# --- Content Frames ---
converter_tab = tab_view.tab("Converter")
converter_tab.grid_columnconfigure(0, weight=1)
converter_tab.grid_rowconfigure(0, weight=1)
image_converter_frame, converter_select_frame, \
    handle_converter_file_selection, show_converter_select_screen = setup_image_converter(app, converter_tab, update_status_bar)
image_converter_frame.grid(row=0, column=0, sticky="nsew")
show_converter_select_screen()

compressor_tab = tab_view.tab("Compressor")
compressor_tab.grid_columnconfigure(0, weight=1)
compressor_tab.grid_rowconfigure(0, weight=1)
image_compressor_frame, compressor_select_frame, \
    handle_compressor_file_selection, show_compressor_select_screen = \
    setup_image_compressor(app, compressor_tab, update_status_bar)
image_compressor_frame.grid(row=0, column=0, sticky="nsew")
show_compressor_select_screen()

pdf_tab = tab_view.tab("PDF")
pdf_tab.grid_columnconfigure(0, weight=1)
pdf_tab.grid_rowconfigure(0, weight=1)
(
    pdf_tools_frame, pdf_compress_select_frame, pdf_splitter_select_frame,
    pdf_unlocker_select_frame, pdf_extract_select_frame, pdf_merge_select_frame,
    pdf_merge_images_select_frame,
    handle_pdf_compress_file_selection, handle_pdf_splitter_file_selection,
    handle_pdf_unlocker_file_selection, handle_pdf_extract_file_selection,
    handle_pdf_merge_file_selection, handle_pdf_merge_images_file_selection,
    show_pdf_menu_screen, open_pdf_compressor_func, open_pdf_splitter_func,
    open_pdf_unlocker_func, open_pdf_extractor_func, open_pdf_merger_func,
    open_pdf_images_merger_func, get_active_pdf_tool_name
) = setup_pdf_tools(app, pdf_tab, update_status_bar)
pdf_tools_frame.grid(row=0, column=0, sticky="nsew")
show_pdf_menu_screen()


# --- About Tab ---
about_tab = tab_view.tab("About")
about_tab.grid_columnconfigure(0, weight=1)

about_title = customtkinter.CTkLabel(about_tab, text="About Universal Converter", font=Fonts.TITLE, anchor="center")
about_title.pack(pady=20)

version_label = customtkinter.CTkLabel(about_tab, text="Version: 1.0.0", font=Fonts.NORMAL, anchor="center")
version_label.pack(pady=5)

developer_label = customtkinter.CTkLabel(about_tab, text="Developer: Husnain Ahmad", font=Fonts.NORMAL, anchor="center")
developer_label.pack(pady=5)

github_label = customtkinter.CTkLabel(about_tab, text="GitHub: github.com/your-repo", font=Fonts.NORMAL, anchor="center")
github_label.pack(pady=5)

lindedin_label = customtkinter.CTkLabel(about_tab, text="LinkedIn: linkedin.com/in/your-profile", font=Fonts.NORMAL, anchor="center")
lindedin_label.pack(pady=5)

# --- Settings Tab ---
settings_tab = tab_view.tab("Settings")
settings_tab.grid_columnconfigure(0, weight=1)
settings_tab.grid_rowconfigure(0, weight=1)

settings_title = customtkinter.CTkLabel(settings_tab, text="Settings", font=Fonts.TITLE, anchor="w")
settings_title.grid(row=0, column=0, padx=20, pady=20, sticky="ew")

settings_frame = customtkinter.CTkFrame(settings_tab, fg_color="transparent")
settings_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
settings_frame.grid_columnconfigure(0, weight=1)
settings_frame.grid_columnconfigure(1, weight=1)

# Theme Setting
customtkinter.CTkLabel(settings_frame, text="Theme:", font=Fonts.NORMAL).grid(row=0, column=0, padx=10, pady=10, sticky="w")
theme_optionmenu = customtkinter.CTkOptionMenu(settings_frame, values=["System", "Dark", "Light"], command=customtkinter.set_appearance_mode)
theme_optionmenu.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
theme_optionmenu.set(customtkinter.get_appearance_mode())

# Accent Color Setting
customtkinter.CTkLabel(settings_frame, text="Accent Color:", font=Fonts.NORMAL).grid(row=1, column=0, padx=10, pady=10, sticky="w")
accent_color_optionmenu = customtkinter.CTkOptionMenu(settings_frame, values=["Blue", "Green", "Dark-blue"], command=customtkinter.set_default_color_theme)
accent_color_optionmenu.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
accent_color_optionmenu.set("Blue") # Default to Blue, as Theme.ACCENT_COLOR is a hex code

# --- Initial Display ---
tab_view.set("Home")

# --- Run App ---

app.mainloop()

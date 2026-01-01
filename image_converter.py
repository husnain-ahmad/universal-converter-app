"""Module for image conversion functionality."""

import ctypes.util
import os
from tkinter import filedialog

import customtkinter
from PIL import Image

from theme_fonts import Theme, Fonts
from utils import add_recent_file, create_drag_drop_frame, threadsafe_drop_handler

# Check for GhostScript
ghostscript_library = ctypes.util.find_library("gs")

# Globals specific to image converter
SELECTED_CONVERTER_FILEPATH = ""
THUMBNAIL_IMAGE = None # To prevent garbage collection
FORMAT_BUTTONS = [] # List to hold format buttons
SELECTED_CONVERTER_FILEPATHS = []

def setup_image_converter(app_instance, content_frame_instance, update_status_bar):
    """Sets up the UI and logic for the image converter feature."""
    global SELECTED_CONVERTER_FILEPATH, THUMBNAIL_IMAGE, FORMAT_BUTTONS

    image_converter_frame = customtkinter.CTkScrollableFrame(content_frame_instance, fg_color="transparent")

    # --- Image Converter Logic & UI ---
    def hide_all_converter_frames():
        """Hides all converter-related frames."""
        converter_select_frame.grid_forget()
        converter_options_frame.grid_forget()

    def show_converter_select_screen():
        """Displays the converter file selection screen."""
        hide_all_converter_frames()
        converter_select_frame.grid(row=0, column=0, sticky="nsew")

    def show_converter_options_screen():
        """Displays the converter options screen."""
        hide_all_converter_frames()
        converter_options_frame.grid(row=0, column=0, sticky="nsew")
    def handle_converter_file_selection(filepaths):
        """Handles the selection of files for conversion."""
        global SELECTED_CONVERTER_FILEPATHS, THUMBNAIL_IMAGE
        SELECTED_CONVERTER_FILEPATHS.extend(filepaths)
        update_selected_files_textbox()
        if SELECTED_CONVERTER_FILEPATHS:
            try:
                # Display the first image as a preview
                img = Image.open(SELECTED_CONVERTER_FILEPATHS[0])
                img.thumbnail((200, 200)) # Resize for thumbnail
                THUMBNAIL_IMAGE = customtkinter.CTkImage(light_image=img, dark_image=img, size=(img.width, img.height))
                image_preview_label.configure(image=THUMBNAIL_IMAGE, text="")
            except Exception as e:
                image_preview_label.configure(image=None, text=f"Error loading preview: {e}")
        show_converter_options_screen()

    def update_selected_files_textbox():
        """Updates the textbox with the list of selected files."""
        selected_files_textbox.delete("1.0", "end")
        for f in SELECTED_CONVERTER_FILEPATHS:
            selected_files_textbox.insert("end", os.path.basename(f) + "\n")

    def clear_selected_files():
        """Clears the list of selected files."""
        global SELECTED_CONVERTER_FILEPATHS, THUMBNAIL_IMAGE
        SELECTED_CONVERTER_FILEPATHS = []
        THUMBNAIL_IMAGE = None
        image_preview_label.configure(image=None, text="")
        update_selected_files_textbox()

    def select_converter_file():
        """Opens a file dialog to select image files for conversion."""
        filepaths = filedialog.askopenfilenames(
            title="Select an Image File",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp *.gif *.webp *.tiff"), ("All Files", "*.*")])
        if filepaths:
            for filepath in filepaths:
                add_recent_file(filepath)
            handle_converter_file_selection(filepaths)

    def convert_image(target_format):
        """Initiates the image conversion process."""
        global SELECTED_CONVERTER_FILEPATHS
        if not SELECTED_CONVERTER_FILEPATHS: return
        try:
            for button in format_buttons: button.configure(state="disabled")
            converter_progress.grid(row=2, column=0, sticky="ew", padx=10, pady=(10,0))
            converter_progress.start()
            update_status_bar("Converting...", "gray")
            app_instance.update_idletasks()
            app_instance.after(100, lambda: perform_image_conversion(target_format))
        except Exception as e:
            update_status_bar(f"Error: {e}", Theme.ERROR_COLOR)

    def perform_image_conversion(target_format):
        """Performs the actual image conversion and saving."""
        global SELECTED_CONVERTER_FILEPATHS
        try:
            output_folder = filedialog.askdirectory(title="Select Folder to Save Converted Images")
            if not output_folder: raise ValueError("Save cancelled.")

            for filepath in SELECTED_CONVERTER_FILEPATHS:
                image = Image.open(filepath)
                if image.mode in ("RGBA", "P") and \
                        target_format.upper() in ["JPG", "JPEG", "BMP"]:
                    image = image.convert("RGB")
                save_path = os.path.join(
                    output_folder,
                    f"{os.path.splitext(os.path.basename(filepath))[0]}.{target_format.lower()}"
                )
                image.save(save_path)

            update_status_bar(
                "Conversion Complete!", Theme.SUCCESS_COLOR
            )
            clear_selected_files()
        except ValueError as e:
            update_status_bar(str(e), "gray")
        except Exception as e:
            update_status_bar(f"Error: {e}", Theme.ERROR_COLOR)
        finally:
            converter_progress.stop()
            converter_progress.grid_forget()
            for button in format_buttons: button.configure(state="normal")
            app_instance.after(5000, lambda: update_status_bar(""))

    image_converter_frame.grid_rowconfigure(1, weight=1)
    image_converter_frame.grid_columnconfigure(0, weight=1)
    converter_select_frame = customtkinter.CTkFrame(image_converter_frame, fg_color="transparent")
    converter_options_frame = customtkinter.CTkFrame(image_converter_frame, fg_color="transparent")
    converter_select_frame = create_drag_drop_frame(
        image_converter_frame,
        on_choose_file=select_converter_file,
        title_text="Image Converter",
        drop_text="Drag & Drop Image Here",
        on_drop=threadsafe_drop_handler(app_instance, handle_converter_file_selection)
    )

    converter_options_frame.grid_columnconfigure(0, weight=1)
    converter_options_frame.grid_columnconfigure(1, weight=3)
    converter_options_frame.grid_rowconfigure(0, weight=1)
    options_left_frame = customtkinter.CTkFrame(
        converter_options_frame, fg_color=Theme.SIDEBAR_BG, corner_radius=Theme.CORNER_RADIUS
    )
    options_left_frame.grid(row=0, column=0, padx=(0,20), pady=10, sticky="nsew")

    customtkinter.CTkLabel(options_left_frame, text="Selected Files", font=Fonts.SUBTITLE).pack(pady=10, padx=20)

    image_preview_label = customtkinter.CTkLabel(options_left_frame, text="", fg_color=Theme.CONTENT_BG, corner_radius=Theme.CORNER_RADIUS)
    image_preview_label.pack(pady=(0, 10), padx=20, fill="both", expand=True)

    selected_files_textbox = customtkinter.CTkTextbox(
        options_left_frame, font=Fonts.NORMAL, height=200
    )
    selected_files_textbox.pack(pady=10, padx=20, fill="both", expand=True)
    
    options_right_frame = customtkinter.CTkFrame(converter_options_frame, fg_color="transparent")
    options_right_frame.grid(row=0, column=1, pady=10, sticky="nsew")
    options_right_frame.grid_rowconfigure(2, weight=1)
    options_right_frame.grid_columnconfigure(0, weight=1)

    back_button = customtkinter.CTkButton(
        options_right_frame, text="< Select New File", command=show_converter_select_screen,
        fg_color="transparent", hover_color=Theme.SIDEBAR_ACTIVE_BG, font=Fonts.NORMAL, anchor="w"
    )
    back_button.grid(row=0, column=0, sticky="w", pady=(0, 20))

    supported_title = customtkinter.CTkLabel(options_right_frame, text="Convert To:", font=Fonts.TITLE, anchor="w")
    supported_title.grid(row=1, column=0, sticky="ew")
    supported_grid = customtkinter.CTkFrame(options_right_frame, fg_color="transparent")
    supported_grid.grid(row=2, column=0, sticky="ew")
    formats = ["PNG", "JPG", "BMP", "WEBP", "ICO", "GIF", "TIFF", "EPS"]
    format_buttons = []
    for i, fmt in enumerate(formats):
        col = i % 4
        row = i // 4
        supported_grid.grid_columnconfigure(col, weight=1)
        fmt_button = customtkinter.CTkButton(
            supported_grid, text=fmt, command=lambda f=fmt: convert_image(f),
            fg_color=Theme.SIDEBAR_BG, corner_radius=Theme.CORNER_RADIUS,
            hover_color=Theme.BUTTON_HOVER, height=60, font=Fonts.NORMAL
        )
        if fmt == "EPS" and not ghostscript_library:
            fmt_button.configure(
                state="disabled", text="EPS (requires GhostScript)"
            )
        fmt_button.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
        format_buttons.append(fmt_button)
    converter_progress = customtkinter.CTkProgressBar(options_right_frame, mode="indeterminate")

    return (
        image_converter_frame, converter_select_frame,
        handle_converter_file_selection, show_converter_select_screen
    )
    customtkinter.CTkButton(
        options_left_frame, text="Clear List", command=clear_selected_files,
        fg_color=Theme.ERROR_COLOR, hover_color="#D32F2F"
    ).pack(side="bottom", pady=10, padx=20, fill="x")

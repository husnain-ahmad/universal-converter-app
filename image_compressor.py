"""Module for image compression functionality."""

import os
import io
from tkinter import filedialog

import customtkinter
from PIL import Image

from theme_fonts import Theme, Fonts
from utils import add_recent_file, create_drag_drop_frame, threadsafe_drop_handler

# Globals specific to image compressor
COMPRESSOR_FILEPATH = ""
SELECTED_COMPRESSOR_FILEPATHS = []
# thumbnail_image is shared, so it will remain in main or be passed

def setup_image_compressor(app_instance, content_frame_instance, update_status_bar):
    """Sets up the UI and logic for the image compressor feature."""
    global COMPRESSOR_FILEPATH, SELECTED_COMPRESSOR_FILEPATHS
    # thumbnail_image = None # Local to this setup, will be updated by handle_compressor_file_selection

    image_compressor_frame = customtkinter.CTkFrame(
        content_frame_instance, fg_color="transparent"
    )

    # --- Image Compressor Logic & UI ---
    def hide_all_compressor_frames():
        """Hides all compressor-related frames."""
        compressor_select_frame.grid_forget()
        compressor_options_frame.grid_forget()

    def show_compressor_select_screen():
        """Displays the compressor file selection screen."""
        hide_all_compressor_frames()
        compressor_select_frame.grid(row=0, column=0, sticky="nsew")

    def show_compressor_options_screen():
        """Displays the compressor options screen."""
        hide_all_compressor_frames()
        compressor_options_frame.grid(row=0, column=0, sticky="nsew")

    # selected_compressor_filepaths = [] # This is now a global variable, no redefinition needed.
    def handle_compressor_file_selection(filepaths):
        """Handles the selection of files for compression."""
        global SELECTED_COMPRESSOR_FILEPATHS, THUMBNAIL_IMAGE
        SELECTED_COMPRESSOR_FILEPATHS.extend(filepaths)
        update_selected_files_textbox()
        if SELECTED_COMPRESSOR_FILEPATHS:
            try:
                # Display the first image as a preview
                img = Image.open(SELECTED_COMPRESSOR_FILEPATHS[0])
                img.thumbnail((200, 200)) # Resize for thumbnail
                THUMBNAIL_IMAGE = customtkinter.CTkImage(light_image=img, dark_image=img, size=(img.width, img.height))
                image_preview_label.configure(image=THUMBNAIL_IMAGE, text="")
            except Exception as e:
                image_preview_label.configure(image=None, text=f"Error loading preview: {e}")
        show_compressor_options_screen()

    def update_selected_files_textbox():
        """Updates the textbox with the list of selected files."""
        selected_files_textbox.delete("1.0", "end")
        for f in SELECTED_COMPRESSOR_FILEPATHS:
            selected_files_textbox.insert("end", os.path.basename(f) + "\n")

    def clear_selected_files():
        """Clears the list of selected files."""
        global SELECTED_COMPRESSOR_FILEPATHS, THUMBNAIL_IMAGE
        SELECTED_COMPRESSOR_FILEPATHS = []
        THUMBNAIL_IMAGE = None
        image_preview_label.configure(image=None, text="")
        update_selected_files_textbox()

    def select_for_compression():
        """Opens a file dialog to select images for compression."""
        filepaths = filedialog.askopenfilenames(
            title="Select Image to Compress",
            filetypes=[("JPEG/PNG Images", "*.jpg *.jpeg *.png")]
        )
        if filepaths:
            for filepath in filepaths:
                add_recent_file(filepath)
            handle_compressor_file_selection(filepaths)

    def compress_and_save():
        """Initiates the image compression process and saves the output."""
        global SELECTED_COMPRESSOR_FILEPATHS, THUMBNAIL_IMAGE
        mode = compression_mode_segmented_button.get()
        quality = quality_slider.get()
        target_size = target_size_entry.get()
        unit = unit_segmented_button.get()

        if not SELECTED_COMPRESSOR_FILEPATHS:
            update_status_bar(
                "Please select an image first.", Theme.ERROR_COLOR
            )
            return
        
        output_folder = filedialog.askdirectory(
            title="Select Folder to Save Compressed Images"
        )
        if not output_folder:
            update_status_bar("Save cancelled.", "gray")
            return

        try:
            compress_button.configure(state="disabled")
            compressor_progress.grid(row=4, column=0, pady=10, padx=20, sticky="ew")
            compressor_progress.start()
            update_status_bar("Compressing...", "gray")
            app_instance.update_idletasks()
            app_instance.after(
                100, lambda: perform_compression(output_folder, mode, quality, target_size, unit, compressor_progress)
            )
        except Exception as e:
            update_status_bar(f"Error: {e}", Theme.ERROR_COLOR)
            compress_button.configure(state="normal")
            compressor_progress.grid_forget()

    def perform_compression(output_folder, mode, quality, target_size, unit, progress_bar):
        """Performs the actual image compression and saving."""
        global SELECTED_COMPRESSOR_FILEPATHS, THUMBNAIL_IMAGE
        try:
            if mode == "Quality":
                quality_map = {0: 50, 1: 75, 2: 90}
                jpeg_quality = quality_map.get(quality, 75)

                for filepath in SELECTED_COMPRESSOR_FILEPATHS:
                    img = Image.open(filepath)
                    if img.mode in ["RGBA", "P"]:
                        img = img.convert("RGB")
                    
                    save_path = os.path.join(
                        output_folder, f"{os.path.splitext(os.path.basename(filepath))[0]}_compressed.jpg"
                    )
                    img.save(save_path, format="JPEG", quality=jpeg_quality)
            else: # Target Size mode
                try:
                    target = float(target_size)
                    if unit == "KB":
                        target_bytes = target * 1024
                    else: # MB
                        target_bytes = target * 1024 * 1024
                except ValueError:
                    update_status_bar("Invalid target size.", Theme.ERROR_COLOR)
                    return

                for filepath in SELECTED_COMPRESSOR_FILEPATHS:
                    img = Image.open(filepath)
                    if img.mode in ["RGBA", "P"]:
                        img = img.convert("RGB")

                    # Iterative compression
                    quality = 95
                    step = 5
                    while quality > 0:
                        buffer = io.BytesIO()
                        img.save(buffer, format="JPEG", quality=quality)
                        if buffer.tell() <= target_bytes:
                            break
                        quality -= step

                    save_path = os.path.join(
                        output_folder, f"{os.path.splitext(os.path.basename(filepath))[0]}_compressed.jpg"
                    )
                    with open(save_path, "wb") as f:
                        f.write(buffer.getvalue())

            update_status_bar(
                f"Compressed {len(SELECTED_COMPRESSOR_FILEPATHS)} images!",
                Theme.SUCCESS_COLOR
            )
            clear_selected_files()
        except Exception as e:
            update_status_bar(f"Error: {e}", Theme.ERROR_COLOR)
        finally:
            progress_bar.stop()
            progress_bar.grid_forget()
            compress_button.configure(state="normal")
            app_instance.after(
                5000, lambda: update_status_bar("")
            )

    image_compressor_frame.grid_rowconfigure(0, weight=1)
    image_compressor_frame.grid_columnconfigure(0, weight=1)
    compressor_select_frame = customtkinter.CTkFrame(image_compressor_frame, fg_color="transparent")
    compressor_options_frame = customtkinter.CTkFrame(image_compressor_frame, fg_color="transparent")
    compressor_select_frame = create_drag_drop_frame(
        image_compressor_frame,
        on_choose_file=select_for_compression,
        title_text="Image Compressor",
        drop_text="Drag & Drop Image Here",
        on_drop=threadsafe_drop_handler(app_instance, handle_compressor_file_selection)
    )

    compressor_options_frame.grid_columnconfigure(0, weight=1)
    compressor_options_frame.grid_columnconfigure(1, weight=3)
    compressor_options_frame.grid_rowconfigure(0, weight=1)
    compressor_left_frame = customtkinter.CTkFrame(compressor_options_frame, fg_color=Theme.SIDEBAR_BG, corner_radius=Theme.CORNER_RADIUS)
    compressor_left_frame.grid(row=0, column=0, padx=(0,20), pady=10, sticky="nsew")

    customtkinter.CTkLabel(compressor_left_frame, text="Selected Files", font=Fonts.SUBTITLE).pack(pady=10, padx=20)

    image_preview_label = customtkinter.CTkLabel(compressor_left_frame, text="", fg_color=Theme.CONTENT_BG, corner_radius=Theme.CORNER_RADIUS)
    image_preview_label.pack(pady=(0, 10), padx=20, fill="both", expand=True)

    selected_files_textbox = customtkinter.CTkTextbox(compressor_left_frame, font=Fonts.NORMAL, height=200)
    selected_files_textbox.pack(pady=10, padx=20, fill="both", expand=True)
    
    compressor_right_frame = customtkinter.CTkFrame(compressor_options_frame, fg_color="transparent")
    compressor_right_frame.grid(row=0, column=1, pady=10, sticky="nsew")
    compressor_right_frame.grid_columnconfigure(0, weight=1)

    back_button = customtkinter.CTkButton(compressor_right_frame, text="< Select New File", command=show_compressor_select_screen, fg_color="transparent", hover_color=Theme.SIDEBAR_ACTIVE_BG, font=Fonts.NORMAL, anchor="w")
    back_button.grid(row=0, column=0, sticky="w", pady=(0, 20))

    def switch_compression_mode(mode):
        if mode == "Quality":
            quality_frame.grid(row=2, column=0, pady=10, padx=20, sticky="ew")
            target_size_frame.grid_forget()
        else:
            quality_frame.grid_forget()
            target_size_frame.grid(row=2, column=0, pady=10, padx=20, sticky="ew")

    compression_mode_segmented_button = customtkinter.CTkSegmentedButton(
        compressor_right_frame,
        values=["Quality", "Target Size"],
        command=switch_compression_mode,
        font=Fonts.NORMAL
    )
    compression_mode_segmented_button.grid(row=1, column=0, pady=(10,0), padx=20, sticky="ew")
    compression_mode_segmented_button.set("Quality")

    # --- Quality Frame ---
    quality_frame = customtkinter.CTkFrame(compressor_right_frame, fg_color="transparent")
    quality_frame.grid(row=2, column=0, pady=10, padx=20, sticky="ew")
    quality_frame.grid_columnconfigure(0, weight=1)

    quality_slider = customtkinter.CTkSlider(quality_frame, from_=0, to=2, number_of_steps=2)
    quality_slider.grid(row=0, column=0, pady=10, padx=20, sticky="ew")
    quality_slider.set(1)

    quality_labels_frame = customtkinter.CTkFrame(quality_frame, fg_color="transparent")
    quality_labels_frame.grid(row=1, column=0, padx=20, sticky="ew")
    quality_labels_frame.grid_columnconfigure(0, weight=1)
    quality_labels_frame.grid_columnconfigure(1, weight=1)
    quality_labels_frame.grid_columnconfigure(2, weight=1)

    customtkinter.CTkLabel(quality_labels_frame, text="Low", font=Fonts.SMALL).grid(row=0, column=0, sticky="w")
    customtkinter.CTkLabel(quality_labels_frame, text="Medium", font=Fonts.SMALL).grid(row=0, column=1, sticky="")
    customtkinter.CTkLabel(quality_labels_frame, text="High", font=Fonts.SMALL).grid(row=0, column=2, sticky="e")

    # --- Target Size Frame ---
    target_size_frame = customtkinter.CTkFrame(compressor_right_frame, fg_color="transparent")
    target_size_frame.grid_columnconfigure(0, weight=1)

    customtkinter.CTkLabel(target_size_frame, text="Target Size:", font=Fonts.NORMAL).grid(row=0, column=0, pady=(10,0), padx=20, sticky="w")
    target_size_entry = customtkinter.CTkEntry(target_size_frame, font=Fonts.NORMAL)
    target_size_entry.grid(row=1, column=0, pady=5, padx=20, sticky="ew")

    unit_segmented_button = customtkinter.CTkSegmentedButton(
        target_size_frame,
        values=["KB", "MB"],
        font=Fonts.NORMAL
    )
    unit_segmented_button.grid(row=1, column=1, pady=5, padx=(0, 20), sticky="ew")
    unit_segmented_button.set("KB")


    compress_button = customtkinter.CTkButton(compressor_right_frame, text="Compress & Save", command=compress_and_save, height=50, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.SUCCESS_COLOR, hover_color="#00E676")
    compress_button.grid(row=4, column=0, pady=20, padx=100, sticky="ew")
    compressor_progress = customtkinter.CTkProgressBar(compressor_right_frame, mode="indeterminate")
    customtkinter.CTkButton(compressor_left_frame, text="Clear List", command=clear_selected_files, fg_color=Theme.ERROR_COLOR, hover_color="#D32F2F").pack(side="bottom", pady=10, padx=20, fill="x")

    return image_compressor_frame, compressor_select_frame, handle_compressor_file_selection, show_compressor_select_screen

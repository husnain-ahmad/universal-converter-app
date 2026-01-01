import windnd
import os
import customtkinter
from theme_fonts import Theme, Fonts

def threadsafe_drop_handler(app_instance, handler):
    def wrapper(files):
        filepaths = [f.decode('utf-8') for f in files]
        if not filepaths:
            return
        for filepath in filepaths:
            add_recent_file(filepath)
        app_instance.after(10, lambda: handler(filepaths))
    return wrapper

def create_drag_drop_frame(parent, on_choose_file, title_text, drop_text, on_drop):
    frame = customtkinter.CTkFrame(parent, fg_color="transparent")
    frame.grid_rowconfigure(1, weight=1)
    frame.grid_columnconfigure(0, weight=1)

    title = customtkinter.CTkLabel(frame, text=title_text, font=Fonts.TITLE, anchor="w")
    title.grid(row=0, column=0, padx=10, pady=10, sticky="ew")

    drag_drop_frame = customtkinter.CTkFrame(
        frame, fg_color=Theme.DRAG_DROP_BG, corner_radius=Theme.CORNER_RADIUS,
        height=200, border_width=2, border_color=Theme.DRAG_DROP_BORDER
    )
    drag_drop_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew")
    drag_drop_frame.grid_rowconfigure(0, weight=1)
    drag_drop_frame.grid_columnconfigure(0, weight=1)

    windnd.hook_dropfiles(drag_drop_frame.winfo_id(), func=on_drop)

    dashed_line_frame = customtkinter.CTkFrame(drag_drop_frame, fg_color="transparent", height=2, border_width=1, border_color=Theme.DRAG_DROP_BORDER)
    dashed_line_frame.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.8)

    drag_drop_content = customtkinter.CTkFrame(drag_drop_frame, fg_color="transparent")
    drag_drop_content.place(relx=0.5, rely=0.5, anchor="center")

    cloud_icon_label = customtkinter.CTkLabel(
        drag_drop_content, text="☁️", font=("Segoe UI", 50),
        text_color=Theme.DRAG_DROP_TEXT
    )
    cloud_icon_label.grid(row=0, column=0, pady=(0, 10))

    drag_drop_label = customtkinter.CTkLabel(
        drag_drop_content, text=drop_text, font=Fonts.NORMAL,
        text_color=Theme.DRAG_DROP_TEXT
    )
    drag_drop_label.grid(row=1, column=0, pady=(0,10))

    choose_file_button = customtkinter.CTkButton(
        drag_drop_content, text="Choose File", command=on_choose_file,
        height=40, font=Fonts.NORMAL, corner_radius=Theme.CORNER_RADIUS,
        fg_color=Theme.BUTTON_COLOR, hover_color=Theme.BUTTON_HOVER
    )
    choose_file_button.grid(row=2, column=0, pady=(10,0))

    return frame


# --- Safe Path Logic ---
app_data_dir = os.path.join(os.getenv('APPDATA'), "UniversalConverter")
if not os.path.exists(app_data_dir):
    try:
        os.makedirs(app_data_dir)
    except OSError:
        pass # Fallback to current dir if AppData fails (rare)

RECENT_FILES_PATH = os.path.join(app_data_dir, "recent_files.txt")

MAX_RECENT_FILES = 5

def add_recent_file(filepath):
    filepath = os.path.abspath(filepath)
    recent_files = get_recent_files()
    if filepath in recent_files:
        recent_files.remove(filepath)
    recent_files.insert(0, filepath)
    with open(RECENT_FILES_PATH, "w", encoding="utf-8") as f:
        for fpath in recent_files[:MAX_RECENT_FILES]:
            f.write(fpath + "\n")

def get_recent_files():
    if not os.path.exists(RECENT_FILES_PATH):
        return []
    with open(RECENT_FILES_PATH, "r", encoding="utf-8") as f:
        return [fpath.strip() for fpath in f.readlines() if fpath.strip()]

def main_drop_handler(files, app_instance, active_frame_name_var, converter_select_frame_instance, compressor_select_frame_instance, pdf_unlocker_select_frame_instance, pdf_splitter_select_frame_instance, pdf_compress_select_frame_instance, pdf_extract_select_frame_instance, pdf_merge_select_frame_instance, pdf_merge_images_select_frame_instance, handle_converter_func, handle_compressor_func, handle_pdf_unlocker_func, handle_pdf_splitter_func, handle_pdf_compress_func, handle_pdf_extract_func, handle_pdf_merge_func, handle_pdf_merge_images_func, get_active_pdf_tool_name):
    # windnd provides file paths as bytes, so we decode them
    filepaths = [f.decode('utf-8') for f in files]
    if not filepaths:
        return

    for filepath in filepaths:
        add_recent_file(filepath)

    # Because the drop event happens in a separate thread,
    # we use app.after() to safely pass the file to the main UI thread.
    # We route the dropped file to the correct handler based on the active view.
    if active_frame_name_var == "Converter":
            app_instance.after(10, lambda: handle_converter_func(filepaths))
    elif active_frame_name_var == "Compressor":
            app_instance.after(10, lambda: handle_compressor_func(filepaths))
    elif active_frame_name_var == "PDF":
            active_pdf_tool = get_active_pdf_tool_name()
            if active_pdf_tool == "unlocker":
                app_instance.after(10, lambda: handle_pdf_unlocker_func(filepaths[0]))
            elif active_pdf_tool == "splitter":
                app_instance.after(10, lambda: handle_pdf_splitter_func(filepaths[0]))
            elif active_pdf_tool == "compress":
                app_instance.after(10, lambda: handle_pdf_compress_func(filepaths[0]))
            elif active_pdf_tool == "extract":
                app_instance.after(10, lambda: handle_pdf_extract_func(filepaths[0]))
            elif active_pdf_tool == "merge":
                app_instance.after(10, lambda: handle_pdf_merge_func(filepaths))
            elif active_pdf_tool == "merge_images":
                app_instance.after(10, lambda: handle_pdf_merge_images_func(filepaths))

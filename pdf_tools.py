import customtkinter
import os
import io
from tkinter import filedialog
from PIL import Image
import fitz  # PyMuPDF
from theme_fonts import Theme, Fonts
from utils import add_recent_file, create_drag_drop_frame, threadsafe_drop_handler

# Globals specific to PDF tools
pdf_compress_filepath = ""
pdf_splitter_filepath = ""
pdf_unlocker_filepath = ""
pdf_merge_filepaths = []
pdf_merge_images_filepaths = []
active_pdf_tool_name = ""
THUMBNAIL_IMAGE = None # To prevent garbage collection

def setup_pdf_tools(app_instance, content_frame_instance, update_status_bar):
    global pdf_compress_filepath, pdf_splitter_filepath, pdf_unlocker_filepath, pdf_merge_filepaths, pdf_merge_images_filepaths, active_pdf_tool_name

    pdf_tools_frame = customtkinter.CTkScrollableFrame(content_frame_instance, fg_color="transparent")

    # 1. FRAME DEFINITIONS
    pdf_tools_frame.grid_rowconfigure(0, weight=1)
    pdf_tools_frame.grid_columnconfigure(0, weight=1)
    pdf_menu_frame = customtkinter.CTkFrame(pdf_tools_frame, fg_color="transparent")
    pdf_compress_select_frame = customtkinter.CTkFrame(pdf_tools_frame, fg_color="transparent")
    pdf_compress_options_frame = customtkinter.CTkFrame(pdf_tools_frame, fg_color="transparent")
    pdf_splitter_select_frame = customtkinter.CTkFrame(pdf_tools_frame, fg_color="transparent")
    pdf_splitter_options_frame = customtkinter.CTkFrame(pdf_tools_frame, fg_color="transparent")
    pdf_unlocker_select_frame = customtkinter.CTkFrame(pdf_tools_frame, fg_color="transparent")
    pdf_unlocker_options_frame = customtkinter.CTkFrame(pdf_tools_frame, fg_color="transparent")
    pdf_extract_select_frame = customtkinter.CTkFrame(pdf_tools_frame, fg_color="transparent")
    pdf_merge_select_frame = customtkinter.CTkFrame(pdf_tools_frame, fg_color="transparent")
    pdf_merge_images_select_frame = customtkinter.CTkFrame(pdf_tools_frame, fg_color="transparent")

    # 2. NAVIGATION LOGIC
    def hide_all_pdf_frames():
        pdf_menu_frame.grid_forget()
        pdf_compress_select_frame.grid_forget()
        pdf_compress_options_frame.grid_forget()
        pdf_splitter_select_frame.grid_forget()
        pdf_splitter_options_frame.grid_forget()
        pdf_unlocker_select_frame.grid_forget()
        pdf_unlocker_options_frame.grid_forget()
        pdf_extract_select_frame.grid_forget()
        pdf_merge_select_frame.grid_forget()
        pdf_merge_images_select_frame.grid_forget()

    def open_pdf_images_merger():
        global active_pdf_tool_name
        active_pdf_tool_name = "merge_images"
        hide_all_pdf_frames()
        pdf_merge_images_select_frame.grid(row=0, column=0, sticky="nsew")

    def open_pdf_merger():
        global active_pdf_tool_name
        active_pdf_tool_name = "merge"
        hide_all_pdf_frames()
        pdf_merge_select_frame.grid(row=0, column=0, sticky="nsew")

    def open_pdf_extractor():
        global active_pdf_tool_name
        active_pdf_tool_name = "extract"
        hide_all_pdf_frames()
        pdf_extract_select_frame.grid(row=0, column=0, sticky="nsew")

    def show_pdf_menu_screen():
        hide_all_pdf_frames()
        pdf_menu_frame.grid(row=0, column=0, sticky="nsew")

    def open_pdf_compressor():
        global active_pdf_tool_name
        active_pdf_tool_name = "compress"
        hide_all_pdf_frames()
        pdf_compress_select_frame.grid(row=0, column=0, sticky="nsew")

    def open_pdf_splitter():
        global active_pdf_tool_name
        active_pdf_tool_name = "splitter"
        hide_all_pdf_frames()
        pdf_splitter_select_frame.grid(row=0, column=0, sticky="nsew")

    def show_pdf_compress_options_screen():
        hide_all_pdf_frames()
        pdf_compress_options_frame.grid(row=0, column=0, sticky="nsew")

    def show_pdf_splitter_options_screen():
        hide_all_pdf_frames()
        pdf_splitter_options_frame.grid(row=0, column=0, sticky="nsew")

    def open_pdf_unlocker():
        global active_pdf_tool_name
        active_pdf_tool_name = "unlocker"
        hide_all_pdf_frames()
        pdf_unlocker_select_frame.grid(row=0, column=0, sticky="nsew")

    def show_pdf_unlocker_options_screen():
        hide_all_pdf_frames()
        pdf_unlocker_options_frame.grid(row=0, column=0, sticky="nsew")

    # 3. BACKEND LOGIC
    def merge_images_to_pdf(image_paths):
        if not image_paths:
            update_status_bar("No images selected.", "gray")
            app_instance.after(5000, lambda: update_status_bar(""))
            return
        save_path = filedialog.asksaveasfilename(title="Save PDF As...",defaultextension=".pdf", filetypes=[("PDF Documents", "*.pdf")])
        if not save_path:
            update_status_bar("Save cancelled.", "gray")
            app_instance.after(5000, lambda: update_status_bar(""))
            return
        try:
            images = [Image.open(path).convert("RGB") for path in image_paths]
            if images:
                images[0].save(save_path, save_all=True, append_images=images[1:])
                update_status_bar(f"Successfully merged {len(images)} images!", Theme.SUCCESS_COLOR)
            else:
                raise ValueError("No valid images.")
        except Exception as e:
            update_status_bar(f"Error: {e}", Theme.ERROR_COLOR)
        finally:
            app_instance.after(5000, lambda: update_status_bar(""))

    def handle_pdf_merge_images_file_selection(filepaths):
        pdf_merge_images_filepaths.extend(filepaths)
        update_merge_images_listbox()

    def select_images_for_merging():
        filepaths = filedialog.askopenfilenames(title="Select Images to Merge", filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp *.gif *.webp")])
        if filepaths:
            for filepath in filepaths:
                add_recent_file(filepath)
            handle_pdf_merge_images_file_selection(filepaths)

    def update_merge_images_listbox():
        pdf_merge_images_listbox.delete("1.0", "end")
        for f in pdf_merge_images_filepaths:
            pdf_merge_images_listbox.insert("end", os.path.basename(f) + "\n")

    def clear_merge_images_list():
        pdf_merge_images_filepaths.clear()
        update_merge_images_listbox()

    def extract_pdf_to_images(pdf_path):
        if not pdf_path:
            update_status_bar("No PDF selected.", "gray")
            app_instance.after(5000, lambda: update_status_bar(""))
            return
        output_folder = filedialog.askdirectory(title="Select Folder to Save Images")
        if not output_folder:
            update_status_bar("No folder selected.", "gray")
            app_instance.after(5000, lambda: update_status_bar(""))
            return
        try:
            doc = fitz.open(pdf_path)
            page_count = len(doc)
            if page_count == 0: raise ValueError("PDF is empty.")
            for i, page in enumerate(doc):
                pix = page.get_pixmap()
                pix.save(os.path.join(output_folder, f"page_{i+1}.png"))
            update_status_bar(f"Successfully extracted {page_count} pages.", Theme.SUCCESS_COLOR)
        except Exception as e:
            update_status_bar(f"Error: {e}", Theme.ERROR_COLOR)
        finally:
            app_instance.after(5000, lambda: update_status_bar(""))

    def handle_pdf_extract_file_selection(filepath):
        global THUMBNAIL_IMAGE
        global pdf_extract_filepath
        pdf_extract_filepath = filepath
        try:
            doc = fitz.open(filepath)
            if len(doc) > 0:
                pix = doc[0].get_pixmap(alpha=False)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                img.thumbnail((200, 200)) # Resize for thumbnail
                THUMBNAIL_IMAGE = customtkinter.CTkImage(light_image=img, dark_image=img, size=(img.width, img.height))
                pdf_extract_preview_label.configure(image=THUMBNAIL_IMAGE, text="")
            else:
                pdf_extract_preview_label.configure(image=None, text="PDF is empty")
        except Exception as e:
            pdf_extract_preview_label.configure(image=None, text=f"Error loading preview: {e}")
            pdf_extract_filepath = "" # Reset filepath

    def select_pdf_for_extraction():
        filepath = filedialog.askopenfilename(title="Select a PDF to Extract", filetypes=[("PDF Documents", "*.pdf")])
        if filepath:
            add_recent_file(filepath)
            handle_pdf_extract_file_selection(filepath)

    def handle_pdf_compress_file_selection(filepath):
        global pdf_compress_filepath
        pdf_compress_filepath = filepath
        pdf_compress_selected_label.configure(text=f"Selected: {os.path.basename(pdf_compress_filepath)}")
        show_pdf_compress_options_screen()

    def select_pdf_for_compression():
        filepath = filedialog.askopenfilename(title="Select PDF to Compress", filetypes=[("PDF Files", "*.pdf")])
        if filepath:
            add_recent_file(filepath)
            handle_pdf_compress_file_selection(filepath)

    def compress_pdf(level):
        global pdf_compress_filepath
        if not pdf_compress_filepath:
            update_status_bar("No PDF selected.", "gray")
            return
        save_path = filedialog.asksaveasfilename(title="Save Compressed PDF As...",defaultextension=".pdf", initialfile=f"{os.path.splitext(os.path.basename(pdf_compress_filepath))[0]}_compressed", filetypes=[("PDF Documents", "*.pdf")])
        if not save_path:
            update_status_bar("Save cancelled.", "gray")
            return
        try:
            garbage = 4 if level == "high" else 3 if level == "medium" else 1
            doc = fitz.open(pdf_compress_filepath)
            doc.save(save_path, garbage=garbage, deflate=True)
            original_size = os.path.getsize(pdf_compress_filepath) / 1024
            new_size = os.path.getsize(save_path) / 1024
            reduction = 100 - (new_size / original_size * 100)
            update_status_bar(f"Compressed by {reduction:.1f}%", Theme.SUCCESS_COLOR)
        except Exception as e:
            update_status_bar(f"Error: {e}", Theme.ERROR_COLOR)
        finally:
            app_instance.after(5000, lambda: update_status_bar(""))

    def merge_pdfs(pdf_paths):
        if not pdf_paths:
            update_status_bar("No PDFs selected.", "gray")
            app_instance.after(5000, lambda: update_status_bar(""))
            return
        save_path = filedialog.asksaveasfilename(title="Save Merged PDF As...",defaultextension=".pdf", filetypes=[("PDF Documents", "*.pdf")])
        if not save_path:
            update_status_bar("Save cancelled.", "gray")
            app_instance.after(5000, lambda: update_status_bar(""))
            return
        try:
            output_pdf = fitz.open()
            for pdf_path in pdf_paths:
                input_pdf = fitz.open(pdf_path)
                output_pdf.insert_pdf(input_pdf)
                input_pdf.close()
            output_pdf.save(save_path)
            output_pdf.close()
            update_status_bar(f"Successfully merged {len(pdf_paths)} PDFs!", Theme.SUCCESS_COLOR)
        except Exception as e:
            update_status_bar(f"Error: {e}", Theme.ERROR_COLOR)
        finally:
            app_instance.after(5000, lambda: update_status_bar(""))

    def handle_pdf_merge_file_selection(filepaths):
        global THUMBNAIL_IMAGE
        pdf_merge_filepaths.extend(filepaths)
        update_merge_listbox()
        if pdf_merge_filepaths:
            try:
                # Display the first image as a preview
                doc = fitz.open(pdf_merge_filepaths[0])
                pix = doc[0].get_pixmap(alpha=False)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                img.thumbnail((200, 200)) # Resize for thumbnail
                THUMBNAIL_IMAGE = customtkinter.CTkImage(light_image=img, dark_image=img, size=(img.width, img.height))
                pdf_merge_preview_label.configure(image=THUMBNAIL_IMAGE, text="")
                doc.close()
            except Exception as e:
                pdf_merge_preview_label.configure(image=None, text=f"Error loading preview: {e}")

    def select_pdfs_for_merging():
        filepaths = filedialog.askopenfilenames(title="Select PDFs to Merge", filetypes=[("PDF Documents", "*.pdf")])
        if filepaths:
            for filepath in filepaths:
                add_recent_file(filepath)
            handle_pdf_merge_file_selection(filepaths)

    def update_merge_listbox():
        pdf_merge_listbox.delete("1.0", "end")
        for f in pdf_merge_filepaths:
            pdf_merge_listbox.insert("end", os.path.basename(f) + "\n")

    def clear_merge_list():
        pdf_merge_filepaths.clear()
        update_merge_listbox()

    def handle_pdf_unlocker_file_selection(filepath):
        global THUMBNAIL_IMAGE
        global pdf_unlocker_filepath
        pdf_unlocker_filepath = filepath
        try:
            doc = fitz.open(filepath)
            show_pdf_unlocker_options_screen()  # Move to options screen regardless

            page_count = 0
            try:
                page_count = len(doc)
            except Exception:
                # Some encrypted PDFs might not even reveal page count
                pass

            if doc.is_encrypted:
                pdf_unlocker_thumbnail_label.configure(image=None, text="Encrypted PDF\n(No preview available)")
                update_status_bar("Enter password to unlock.", "gray")
            elif page_count > 0:
                pix = doc[0].get_pixmap(alpha=False)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                img.thumbnail((250, 250))
                THUMBNAIL_IMAGE = customtkinter.CTkImage(light_image=img, dark_image=img, size=(img.width, img.height))
                pdf_unlocker_thumbnail_label.configure(image=thumbnail_image, text="")
                update_status_bar("PDF is not encrypted.", "gray")
            else:
                pdf_unlocker_thumbnail_label.configure(image=None, text="PDF is empty")
                update_status_bar("", "gray")

            pdf_unlocker_filename_label.configure(text=f"{os.path.basename(filepath)}\n({page_count} pages)")
            doc.close()
            # Clear status message after 5s
            app_instance.after(5000, lambda: update_status_bar(""))

        except Exception as e:
            show_pdf_menu_screen()
            update_status_bar(f"Error opening PDF: {e}", Theme.ERROR_COLOR)
            pdf_unlocker_filepath = ""

    def select_pdf_for_unlocking():
        filepath = filedialog.askopenfilename(title="Select PDF to Unlock", filetypes=[("PDF Files", "*.pdf")])
        if filepath:
            add_recent_file(filepath)
            handle_pdf_unlocker_file_selection(filepath)

    def unlock_pdf():
        global pdf_unlocker_filepath
        password = pdf_unlocker_password_entry.get()
        if not pdf_unlocker_filepath:
            update_status_bar("Please select a PDF first.", "gray")
            return
        if not password:
            update_status_bar("Please enter a password.", "gray")
            return

        save_path = filedialog.asksaveasfilename(title="Save Unlocked PDF As...",defaultextension=".pdf", initialfile=f"{os.path.splitext(os.path.basename(pdf_unlocker_filepath))[0]}_unlocked", filetypes=[("PDF Documents", "*.pdf")])
        if not save_path:
            update_status_bar("Save cancelled.", "gray")
            return

        try:
            doc = fitz.open(pdf_unlocker_filepath)
            if doc.is_encrypted:
                if doc.authenticate(password):
                    doc.save(save_path)
                    update_status_bar("PDF unlocked successfully!", Theme.SUCCESS_COLOR)
                else:
                    update_status_bar("Incorrect password.", Theme.ERROR_COLOR)
            else:
                # If the user tries to unlock a non-encrypted file, just save it as a copy.
                doc.save(save_path)
                update_status_bar("PDF was not encrypted. Saved a copy.", "gray")

            doc.close()
        except Exception as e:
            update_status_bar(f"Error: {e}", Theme.ERROR_COLOR)
        finally:
            app_instance.after(5000, lambda: update_status_bar(""))

    def parse_page_string(page_string, max_pages):
        pages_to_extract = set()
        try:
            parts = page_string.split(',')
            for part in parts:
                part = part.strip()
                if not part: continue
                if '-' in part:
                    start, end = map(int, part.split('-'))
                    if start < 1 or end > max_pages or start > end: raise ValueError("Invalid page range")
                    pages_to_extract.update(range(start - 1, end))
                else:
                    page = int(part)
                    if page < 1 or page > max_pages: raise ValueError("Invalid page number")
                    pages_to_extract.add(page - 1)
            return sorted(list(pages_to_extract))
        except Exception as e:
            update_status_bar(f"Error: Invalid page format (e.g., 1, 3-5, 8).", Theme.ERROR_COLOR)
            return None

    def handle_pdf_split_by_range():
        global pdf_splitter_filepath
        page_string = pdf_splitter_range_entry.get()
        if not pdf_splitter_filepath or not page_string:
            update_status_bar("Please select a PDF and enter pages.", "gray")
            return

        try:
            doc = fitz.open(pdf_splitter_filepath)
            pages_to_extract = parse_page_string(page_string, len(doc))
            if pages_to_extract is None: return

            save_path = filedialog.asksaveasfilename(title="Save Split PDF As...",defaultextension=".pdf", initialfile=f"{os.path.splitext(os.path.basename(pdf_splitter_filepath))[0]}_split", filetypes=[("PDF Documents", "*.pdf")])
            if not save_path:
                update_status_bar("Save cancelled.", "gray")
                return

            new_doc = fitz.open()
            for page_num in pages_to_extract:
                new_doc.insert_pdf(doc, from_page=page_num, to_page=page_num)

            new_doc.save(save_path)
            new_doc.close()
            doc.close()
            update_status_bar("PDF split successfully!", Theme.SUCCESS_COLOR)
        except Exception as e:
            update_status_bar(f"Error: {e}", Theme.ERROR_COLOR)
        finally:
            app_instance.after(5000, lambda: update_status_bar(""))

    def handle_pdf_split_by_amount():
        global pdf_splitter_filepath
        try:
            chunk_size = int(pdf_splitter_amount_entry.get())
        except (ValueError, TypeError):
            update_status_bar("Invalid number. Please enter a positive integer.", Theme.ERROR_COLOR)
            return

        if not pdf_splitter_filepath:
            update_status_bar("Please select a PDF first.", "gray")
            return

        output_folder = filedialog.askdirectory(title="Select Folder to Save Split PDFs")
        if not output_folder:
            update_status_bar("No folder selected.", "gray")
            return

        try:
            doc = fitz.open(pdf_splitter_filepath)
            file_count = 0
            for i in range(0, len(doc), chunk_size):
                new_doc = fitz.open()
                new_doc.insert_pdf(doc, from_page=i, to_page=min(i + chunk_size - 1, len(doc) - 1))
                base_name = os.path.splitext(os.path.basename(pdf_splitter_filepath))[0]
                save_path = os.path.join(output_folder, f"{base_name}_part_{file_count + 1}.pdf")
                new_doc.save(save_path)
                new_doc.close()
                file_count += 1
            doc.close()
            update_status_bar(f"Successfully split into {file_count} files.", Theme.SUCCESS_COLOR)
        except Exception as e:
            update_status_bar(f"Error: {e}", Theme.ERROR_COLOR)
        finally:
            app_instance.after(5000, lambda: update_status_bar(""))

    def handle_pdf_splitter_file_selection(filepath):
        global THUMBNAIL_IMAGE
        global pdf_splitter_filepath
        pdf_splitter_filepath = filepath
        try:
            doc = fitz.open(filepath)
            if len(doc) > 0:
                pix = doc[0].get_pixmap(alpha=False)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                img.thumbnail((250, 250))
                THUMBNAIL_IMAGE = customtkinter.CTkImage(light_image=img, dark_image=img, size=(img.width, img.height))
                pdf_splitter_thumbnail_label.configure(image=thumbnail_image, text="")
            else:
                pdf_splitter_thumbnail_label.configure(image=None, text="PDF is empty")

            pdf_splitter_filename_label.configure(text=f"{os.path.basename(filepath)}\n({len(doc)} pages)")
            doc.close()
            show_pdf_splitter_options_screen()
        except Exception as e:
            update_status_bar(f"Error opening PDF: {e}", Theme.ERROR_COLOR)
            pdf_splitter_filepath = ""  # Reset filepath

    def select_pdf_for_splitting():
        filepath = filedialog.askopenfilename(title="Select PDF to Split", filetypes=[("PDF Files", "*.pdf")])
        if filepath:
            add_recent_file(filepath)
            handle_pdf_splitter_file_selection(filepath)

    # 4. UI WIDGETS
    # PDF Menu Screen
    pdf_menu_frame.grid_columnconfigure(0, weight=1)
    pdf_menu_frame.grid_columnconfigure(1, weight=1)
    pdf_menu_frame.grid_rowconfigure(1, weight=1)
    pdf_menu_frame.grid_rowconfigure(2, weight=1)
    pdf_menu_frame.grid_rowconfigure(3, weight=1)
    pdf_title = customtkinter.CTkLabel(pdf_menu_frame, text="PDF Tools", font=Fonts.TITLE, anchor="w")
    pdf_title.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
    merge_images_button = customtkinter.CTkButton(pdf_menu_frame, text="Merge Images to PDF", command=open_pdf_images_merger, height=60, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.BUTTON_COLOR, hover_color=Theme.BUTTON_HOVER)
    merge_images_button.grid(row=1, column=0, pady=10, padx=20, sticky="nsew")
    extract_button = customtkinter.CTkButton(pdf_menu_frame, text="Extract PDF to Images", command=open_pdf_extractor, height=60, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.BUTTON_COLOR, hover_color=Theme.BUTTON_HOVER)
    extract_button.grid(row=1, column=1, pady=10, padx=20, sticky="nsew")
    compress_pdf_main_button = customtkinter.CTkButton(pdf_menu_frame, text="Compress PDF", command=open_pdf_compressor, height=60, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.BUTTON_COLOR, hover_color=Theme.BUTTON_HOVER)
    compress_pdf_main_button.grid(row=2, column=0, pady=10, padx=20, sticky="nsew")
    split_pdf_button = customtkinter.CTkButton(pdf_menu_frame, text="Split PDF", command=open_pdf_splitter, height=60, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.BUTTON_COLOR, hover_color=Theme.BUTTON_HOVER)
    split_pdf_button.grid(row=2, column=1, pady=10, padx=20, sticky="nsew")
    merge_pdfs_button = customtkinter.CTkButton(pdf_menu_frame, text="Merge PDFs", command=open_pdf_merger, height=60, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.BUTTON_COLOR, hover_color=Theme.BUTTON_HOVER)
    merge_pdfs_button.grid(row=3, column=0, pady=10, padx=20, sticky="nsew")
    unlock_pdf_button = customtkinter.CTkButton(pdf_menu_frame, text="Unlock PDF", command=open_pdf_unlocker, height=60, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.BUTTON_COLOR, hover_color=Theme.BUTTON_HOVER)
    unlock_pdf_button.grid(row=3, column=1, pady=10, padx=20, sticky="nsew")


    pdf_extract_select_frame = create_drag_drop_frame(
        pdf_tools_frame,
        on_choose_file=select_pdf_for_extraction,
        title_text="Extract PDF to Images",
        drop_text="Drag & Drop PDF Here",
        on_drop=threadsafe_drop_handler(app_instance, handle_pdf_extract_file_selection)
    )
    pdf_extract_preview_label = customtkinter.CTkLabel(pdf_extract_select_frame, text="", fg_color=Theme.CONTENT_BG, corner_radius=Theme.CORNER_RADIUS)
    pdf_extract_preview_label.grid(row=2, column=0, pady=(10, 0), padx=20, sticky="ew")

    pdf_merge_select_frame = create_drag_drop_frame(
        pdf_tools_frame,
        on_choose_file=select_pdfs_for_merging,
        title_text="Merge PDFs",
        drop_text="Drag & Drop PDFs Here",
        on_drop=threadsafe_drop_handler(app_instance, handle_pdf_merge_file_selection)
    )
    pdf_merge_preview_label = customtkinter.CTkLabel(pdf_merge_select_frame, text="", fg_color=Theme.CONTENT_BG, corner_radius=Theme.CORNER_RADIUS)
    pdf_merge_preview_label.grid(row=2, column=0, pady=(10, 0), padx=20, sticky="ew")

    pdf_merge_listbox = customtkinter.CTkTextbox(pdf_merge_select_frame, font=Fonts.NORMAL, height=200)
    pdf_merge_select_frame.grid_rowconfigure(3, weight=1)
    pdf_merge_listbox.grid(row=3, column=0, padx=10, pady=10, sticky="nsew")

    pdf_merge_buttons_frame = customtkinter.CTkFrame(pdf_merge_select_frame, fg_color="transparent")
    pdf_merge_buttons_frame.grid(row=4, column=0, padx=10, pady=10, sticky="ew")
    pdf_merge_buttons_frame.grid_columnconfigure(0, weight=1)
    pdf_merge_buttons_frame.grid_columnconfigure(1, weight=1)

    customtkinter.CTkButton(pdf_merge_buttons_frame, text="Clear List", command=clear_merge_list, height=40, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.ERROR_COLOR, hover_color="#D32F2F").grid(row=0, column=0, padx=(0, 5), sticky="ew")
    customtkinter.CTkButton(pdf_merge_buttons_frame, text="Merge PDFs", command=lambda: merge_pdfs(pdf_merge_filepaths), height=40, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.SUCCESS_COLOR, hover_color="#00E676").grid(row=0, column=1, padx=(5, 0), sticky="ew")

    pdf_merge_images_select_frame = create_drag_drop_frame(
        pdf_tools_frame,
        on_choose_file=select_images_for_merging,
        title_text="Merge Images to PDF",
        drop_text="Drag & Drop Images Here",
        on_drop=threadsafe_drop_handler(app_instance, handle_pdf_merge_images_file_selection)
    )

    pdf_merge_images_listbox = customtkinter.CTkTextbox(pdf_merge_images_select_frame, font=Fonts.NORMAL, height=200)
    pdf_merge_images_select_frame.grid_rowconfigure(2, weight=1)
    pdf_merge_images_listbox.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")

    pdf_merge_images_buttons_frame = customtkinter.CTkFrame(pdf_merge_images_select_frame, fg_color="transparent")
    pdf_merge_images_buttons_frame.grid(row=3, column=0, padx=10, pady=10, sticky="ew")
    pdf_merge_images_buttons_frame.grid_columnconfigure(0, weight=1)
    pdf_merge_images_buttons_frame.grid_columnconfigure(1, weight=1)

    customtkinter.CTkButton(pdf_merge_images_buttons_frame, text="Clear List", command=clear_merge_images_list, height=40, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.ERROR_COLOR, hover_color="#D32F2F").grid(row=0, column=0, padx=(0, 5), sticky="ew")
    customtkinter.CTkButton(pdf_merge_images_buttons_frame, text="Merge Images to PDF", command=lambda: merge_images_to_pdf(pdf_merge_images_filepaths), height=40, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.SUCCESS_COLOR, hover_color="#00E676").grid(row=0, column=1, padx=(5, 0), sticky="ew")

    # PDF Splitter Screen
    pdf_splitter_select_frame = create_drag_drop_frame(
        pdf_tools_frame,
        on_choose_file=select_pdf_for_splitting,
        title_text="PDF Splitter",
        drop_text="Drag & Drop PDF Here",
        on_drop=threadsafe_drop_handler(app_instance, handle_pdf_splitter_file_selection)
    )

    pdf_splitter_options_frame.grid_columnconfigure(1, weight=1)
    pdf_splitter_options_frame.grid_rowconfigure(0, weight=1)
    pdf_splitter_left_frame = customtkinter.CTkFrame(pdf_splitter_options_frame, fg_color=Theme.SIDEBAR_BG, corner_radius=Theme.CORNER_RADIUS)
    pdf_splitter_left_frame.grid(row=0, column=0, padx=(0, 20), pady=10, sticky="ns")
    pdf_splitter_thumbnail_label = customtkinter.CTkLabel(pdf_splitter_left_frame, text="")
    pdf_splitter_thumbnail_label.pack(pady=20, padx=20)
    pdf_splitter_filename_label = customtkinter.CTkLabel(pdf_splitter_left_frame, text="", font=Fonts.SMALL, wraplength=200)
    pdf_splitter_filename_label.pack(pady=(0, 20), padx=20)

    pdf_splitter_right_frame = customtkinter.CTkFrame(pdf_splitter_options_frame, fg_color="transparent")
    pdf_splitter_right_frame.grid(row=0, column=1, pady=10, sticky="nsew")
    pdf_splitter_right_frame.grid_rowconfigure(1, weight=1)
    pdf_splitter_right_frame.grid_columnconfigure(0, weight=1)

    back_button = customtkinter.CTkButton(pdf_splitter_right_frame, text="< Back to PDF Tools", command=show_pdf_menu_screen, fg_color="transparent", hover_color=Theme.SIDEBAR_ACTIVE_BG, font=Fonts.NORMAL, anchor="w")
    back_button.grid(row=0, column=0, sticky="w", pady=(0, 20))

    customtkinter.CTkLabel(pdf_splitter_right_frame, text="Split Options", font=Fonts.TITLE, anchor="w").grid(row=1, column=0, sticky="ew")

    tab_view = customtkinter.CTkTabview(pdf_splitter_right_frame, fg_color=Theme.SIDEBAR_BG)
    tab_view.grid(row=1, column=0, sticky="nsew", pady=10)
    tab_view.add("Extract Pages")
    tab_view.add("Split by Amount")

    extract_tab = tab_view.tab("Extract Pages")
    extract_tab.grid_columnconfigure(0, weight=1)
    customtkinter.CTkLabel(extract_tab, text="Enter pages or ranges to extract (e.g., 1, 3-5, 8)", font=Fonts.NORMAL).grid(row=0, column=0, padx=20, pady=10)
    pdf_splitter_range_entry = customtkinter.CTkEntry(extract_tab, font=Fonts.NORMAL)
    pdf_splitter_range_entry.grid(row=1, column=0, padx=20, pady=5, sticky="ew")
    customtkinter.CTkButton(extract_tab, text="Split and Save", command=handle_pdf_split_by_range, height=40, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.SUCCESS_COLOR, hover_color="#00E676").grid(row=2, column=0, padx=100, pady=20, sticky="ew")

    split_tab = tab_view.tab("Split by Amount")
    split_tab.grid_columnconfigure(0, weight=1)
    customtkinter.CTkLabel(split_tab, text="Split into multiple files of 'n' pages each", font=Fonts.NORMAL).grid(row=0, column=0, padx=20, pady=10)
    pdf_splitter_amount_entry = customtkinter.CTkEntry(split_tab, font=Fonts.NORMAL)
    pdf_splitter_amount_entry.grid(row=1, column=0, padx=20, pady=5, sticky="ew")
    customtkinter.CTkButton(split_tab, text="Split and Save to Folder", command=handle_pdf_split_by_amount, height=40, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.BUTTON_COLOR, hover_color="#00E676").grid(row=2, column=0, padx=100, pady=20, sticky="ew")



    # PDF Unlocker Screen
    pdf_unlocker_select_frame = create_drag_drop_frame(
        pdf_tools_frame,
        on_choose_file=select_pdf_for_unlocking,
        title_text="PDF Unlocker",
        drop_text="Drag & Drop PDF Here",
        on_drop=threadsafe_drop_handler(app_instance, handle_pdf_unlocker_file_selection)
    )

    pdf_unlocker_options_frame.grid_columnconfigure(1, weight=1)
    pdf_unlocker_options_frame.grid_rowconfigure(0, weight=1)
    pdf_unlocker_left_frame = customtkinter.CTkFrame(pdf_unlocker_options_frame, fg_color=Theme.SIDEBAR_BG, corner_radius=Theme.CORNER_RADIUS)
    pdf_unlocker_left_frame.grid(row=0, column=0, padx=(0, 20), pady=10, sticky="ns")
    pdf_unlocker_thumbnail_label = customtkinter.CTkLabel(pdf_unlocker_left_frame, text="")
    pdf_unlocker_thumbnail_label.pack(pady=20, padx=20)
    pdf_unlocker_filename_label = customtkinter.CTkLabel(pdf_unlocker_left_frame, text="", font=Fonts.SMALL, wraplength=200)
    pdf_unlocker_filename_label.pack(pady=(0, 20), padx=20)

    pdf_unlocker_right_frame = customtkinter.CTkFrame(pdf_unlocker_options_frame, fg_color="transparent")
    pdf_unlocker_right_frame.grid(row=0, column=1, pady=10, sticky="nsew")
    pdf_unlocker_right_frame.grid_columnconfigure(0, weight=1)

    back_button = customtkinter.CTkButton(pdf_unlocker_right_frame, text="< Back to PDF Tools", command=show_pdf_menu_screen, fg_color="transparent", hover_color=Theme.SIDEBAR_ACTIVE_BG, font=Fonts.NORMAL, anchor="w")
    back_button.grid(row=0, column=0, sticky="w", pady=(0, 20))

    customtkinter.CTkLabel(pdf_unlocker_right_frame, text="Enter Password", font=Fonts.TITLE, anchor="w").grid(row=1, column=0, sticky="ew")
    pdf_unlocker_password_entry = customtkinter.CTkEntry(pdf_unlocker_right_frame, font=Fonts.NORMAL, show="*")
    pdf_unlocker_password_entry.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
    customtkinter.CTkButton(pdf_unlocker_right_frame, text="Unlock and Save", command=unlock_pdf, height=40, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.SUCCESS_COLOR, hover_color="#00E676").grid(row=2, column=0, padx=100, pady=20, sticky="ew")


    pdf_compress_select_frame = create_drag_drop_frame(
        pdf_tools_frame,
        on_choose_file=select_pdf_for_compression,
        title_text="PDF Compressor",
        drop_text="Drag & Drop PDF Here",
        on_drop=threadsafe_drop_handler(app_instance, handle_pdf_compress_file_selection)
    )
    # ... (omitted for brevity)

    # PDF Compressor Options Screen
    pdf_compress_options_frame.grid_columnconfigure(1, weight=1)
    pdf_compress_options_frame.grid_rowconfigure(0, weight=1)
    pdf_compress_left_frame = customtkinter.CTkFrame(pdf_compress_options_frame, fg_color=Theme.SIDEBAR_BG, corner_radius=Theme.CORNER_RADIUS)
    pdf_compress_left_frame.grid(row=0, column=0, padx=(0, 20), pady=10, sticky="ns")
    pdf_compress_selected_label = customtkinter.CTkLabel(pdf_compress_left_frame, text="", font=Fonts.NORMAL, wraplength=200)
    pdf_compress_selected_label.pack(pady=40, padx=20)

    pdf_compress_right_frame = customtkinter.CTkFrame(pdf_compress_options_frame, fg_color="transparent")
    pdf_compress_right_frame.grid(row=0, column=1, pady=10, sticky="nsew")
    pdf_compress_right_frame.grid_columnconfigure(0, weight=1)
    pdf_compress_right_frame.grid_rowconfigure(4, weight=1)

    back_button = customtkinter.CTkButton(pdf_compress_right_frame, text="< Back to PDF Tools", command=show_pdf_menu_screen, fg_color="transparent", hover_color=Theme.SIDEBAR_ACTIVE_BG, font=Fonts.NORMAL, anchor="w")
    back_button.grid(row=0, column=0, sticky="w", pady=(0, 20))

    customtkinter.CTkLabel(pdf_compress_right_frame, text="Choose Compression Level", font=Fonts.TITLE, anchor="w").grid(row=1, column=0, sticky="ew", pady=(0, 20))

    customtkinter.CTkButton(pdf_compress_right_frame, text="High Compression", command=lambda: compress_pdf('high'), height=50, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.BUTTON_COLOR, hover_color=Theme.BUTTON_HOVER).grid(row=1, column=0, pady=10, padx=100, sticky="ew")
    customtkinter.CTkButton(pdf_compress_right_frame, text="Medium Compression", command=lambda: compress_pdf('medium'), height=50, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.BUTTON_COLOR, hover_color=Theme.BUTTON_HOVER).grid(row=2, column=0, pady=10, padx=100, sticky="ew")
    customtkinter.CTkButton(pdf_compress_right_frame, text="Low Compression", command=lambda: compress_pdf('low'), height=50, font=Fonts.BUTTON, corner_radius=Theme.CORNER_RADIUS, fg_color=Theme.BUTTON_COLOR, hover_color=Theme.BUTTON_HOVER).grid(row=3, column=0, pady=10, padx=100, sticky="ew")



    def get_active_pdf_tool_name():
        return active_pdf_tool_name

    return (
        pdf_tools_frame,
        pdf_compress_select_frame,
        pdf_splitter_select_frame,
        pdf_unlocker_select_frame,
        pdf_extract_select_frame,
        pdf_merge_select_frame,
        pdf_merge_images_select_frame,
        handle_pdf_compress_file_selection,
        handle_pdf_splitter_file_selection,
        handle_pdf_unlocker_file_selection,
        handle_pdf_extract_file_selection,
        handle_pdf_merge_file_selection,
        handle_pdf_merge_images_file_selection,
        show_pdf_menu_screen,
        open_pdf_compressor,
        open_pdf_splitter,
        open_pdf_unlocker,
        open_pdf_extractor,
        open_pdf_merger,
        open_pdf_images_merger,
        get_active_pdf_tool_name,
    )
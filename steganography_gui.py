import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText
from PIL import Image, ImageOps


def message_to_bits(message):
    """
    Convert a text message into a string of bits. The text is stored as UTF-8, so any character
    (for example ä, ğ, € or emoji) can be hidden. The first 32 bits store the length of the message in bytes.
    Each byte is represented by eight bits.
    """
    data = message.encode('utf-8')
    length_bits = format(len(data), '032b')
    message_bits = ''.join(format(byte, '08b') for byte in data)
    return length_bits + message_bits


def bits_to_message(bits):
    """
    Convert a string of bits back into the original text message.
    The first 32 bits indicate how many bytes the message contains.
    """
    length = int(bits[:32], 2)
    message_bits = bits[32:32 + length * 8]
    data = bytes(int(message_bits[i:i+8], 2) for i in range(0, len(message_bits), 8))
    try:
        return data.decode('utf-8')
    except UnicodeDecodeError:
        # Images made with older versions stored one byte per character (Latin-1).
        return data.decode('latin-1')


def _open_cover_image(image_path):
    """Open an image as RGB, or RGBA if it has transparency (the alpha channel is kept as it is)."""
    with Image.open(image_path) as img:
        img.load()  # a damaged picture must fail here, not inside the try below
        # Phones store portrait photos sideways plus an EXIF note on how to turn them.
        # The note is not saved with the new image, so the photo has to be turned here.
        try:
            img = ImageOps.exif_transpose(img)
        except Exception:
            pass  # damaged EXIF data (Pillow raises many different errors): use the photo as it is
        has_alpha = 'A' in img.getbands() or 'transparency' in img.info
        return img.convert('RGBA' if has_alpha else 'RGB')


def hide_message_in_image(image_path, message, output_path):
    """
    Embed a secret message into an image using the least significant bit technique.
    Each pixel has three colour channels, and we modify the least significant bit of each channel to store message bits.
    The function writes the modified image to the specified output path as PNG, because lossy formats
    such as JPEG would destroy the hidden bits.
    """
    if not output_path.lower().endswith('.png'):
        raise ValueError("Please save the image as .png. Other formats such as JPEG would destroy the hidden message.")

    img = _open_cover_image(image_path)
    width, height = img.size
    pixels = img.load()

    bitstring = message_to_bits(message)
    total_bits = len(bitstring)

    if total_bits > width * height * 3:
        raise ValueError("The message is too long for the selected image.")

    bit_index = 0
    for y in range(height):
        for x in range(width):
            pixel = pixels[x, y]
            new_colors = []
            for colour in pixel[:3]:
                if bit_index < total_bits:
                    bit = int(bitstring[bit_index])
                    new_colour = (colour & ~1) | bit
                    bit_index += 1
                else:
                    new_colour = colour
                new_colors.append(new_colour)
            pixels[x, y] = tuple(new_colors) + tuple(pixel[3:])
            if bit_index >= total_bits:
                break
        if bit_index >= total_bits:
            break
    img.save(output_path, format='PNG')


def extract_message_from_image(image_path):
    """
    Retrieve a hidden message from an image by reading the least significant bits of its pixels.
    The function reads the first 32 bits to determine the message length and then reads the corresponding number of bits to reconstruct the message.
    Returns an empty string if the image cannot contain a message of that length.
    """
    with Image.open(image_path) as img:
        img = img.convert('RGB')
    width, height = img.size
    pixels = img.load()
    capacity = width * height * 3

    def lsb_bits():
        for y in range(height):
            for x in range(width):
                for colour in pixels[x, y]:
                    yield str(colour & 1)

    bit_source = lsb_bits()
    if capacity < 32:
        return ""
    length_bits = ''.join(next(bit_source) for _ in range(32))
    message_length = int(length_bits, 2)
    total_needed = 32 + message_length * 8
    if total_needed > capacity:
        # The "length" is just random pixel noise: there is no hidden message.
        return ""
    message_bits = ''.join(next(bit_source) for _ in range(message_length * 8))
    return bits_to_message(length_bits + message_bits)


class SteganographyApp(tk.Tk):
    """
    The main application class that sets up the graphical interface with two tabs: one for hiding messages and one for extracting messages.  
    """
    def __init__(self):
        super().__init__()
        self.title("Image Steganography")
        self.geometry("600x400")
        notebook = ttk.Notebook(self)
        self.hide_tab = ttk.Frame(notebook)
        self.extract_tab = ttk.Frame(notebook)
        notebook.add(self.hide_tab, text="Hide")
        notebook.add(self.extract_tab, text="Extract")
        notebook.pack(expand=1, fill="both")
        self._create_hide_tab()
        self._create_extract_tab()
        self.hide_image_path = None
        self.extract_image_path = None

    def _create_hide_tab(self):
        load_button = ttk.Button(self.hide_tab, text="Load Image", command=self.load_hide_image)
        load_button.pack(pady=10)
        self.hide_file_label = tk.StringVar(value="No image loaded")
        ttk.Label(self.hide_tab, textvariable=self.hide_file_label).pack()
        self.message_text = tk.Text(self.hide_tab, height=10)
        self.message_text.pack(padx=10, pady=10, fill="both", expand=True)
        save_button = ttk.Button(self.hide_tab, text="Save", command=self.save_hidden_image)
        save_button.pack(pady=10)

    def _create_extract_tab(self):
        load_button = ttk.Button(self.extract_tab, text="Load Image", command=self.load_extract_image)
        load_button.pack(pady=10)
        self.extract_file_label = tk.StringVar(value="No image loaded")
        ttk.Label(self.extract_tab, textvariable=self.extract_file_label).pack()
        # The button is packed before the text, so it stays visible when the window is made smaller.
        self.extract_button = ttk.Button(self.extract_tab, text="Extract", command=self.extract_message)
        self.extract_button.pack(side="bottom", pady=10)
        self.extract_result = ScrolledText(self.extract_tab, height=10, wrap="word", state="disabled")
        self.extract_result.pack(padx=10, pady=10, fill="both", expand=True)
        # On macOS a read-only text field needs the focus before its text can be copied.
        self.extract_result.bind("<Button-1>", lambda event: self.extract_result.focus_set())

    def _show_result(self, text):
        """Show text in the read-only result field, replacing what was there before."""
        self.extract_result.config(state="normal")
        self.extract_result.delete("1.0", tk.END)
        self.extract_result.insert("1.0", text)
        self.extract_result.config(state="disabled")

    def load_hide_image(self):
        path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
        if path:
            self.hide_image_path = path
            self.hide_file_label.set(f"Loaded: {os.path.basename(path)}")

    def save_hidden_image(self):
        if not self.hide_image_path:
            messagebox.showerror("Error", "Please load an image first.")
            return
        message = self.message_text.get("1.0", tk.END).rstrip("\n")
        if not message:
            messagebox.showerror("Error", "Please enter a message to hide.")
            return
        output_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png")])
        if output_path:
            try:
                hide_message_in_image(self.hide_image_path, message, output_path)
                messagebox.showinfo("Success", "Message hidden and image saved successfully.")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def load_extract_image(self):
        path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
        if path:
            self.extract_image_path = path
            self.extract_file_label.set(f"Loaded: {os.path.basename(path)}")
            # The old result belongs to the previous image.
            self._show_result("")

    def extract_message(self):
        if not self.extract_image_path:
            messagebox.showerror("Error", "Please load an image first.")
            return
        try:
            message = extract_message_from_image(self.extract_image_path)
        except Exception as e:
            messagebox.showerror("Error", f"Could not read the image: {e}")
            return
        if message:
            self._show_result(message)
        else:
            self._show_result("No hidden message found.")


if __name__ == "__main__":
    app = SteganographyApp()
    app.mainloop()

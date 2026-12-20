import tkinter as tk

import pytest
from PIL import Image

import steganography_gui


@pytest.fixture
def app(monkeypatch):
    try:
        gui = steganography_gui.SteganographyApp()
    except tk.TclError:
        pytest.skip("no display available")
    gui.withdraw()
    gui.errors = []
    monkeypatch.setattr(
        steganography_gui.messagebox, "showerror", lambda title, text: gui.errors.append(text)
    )
    yield gui
    gui.destroy()


def test_extract_from_a_file_that_is_not_an_image(app, tmp_path):
    fake = tmp_path / "fake.png"
    fake.write_text("this is not an image")
    app.extract_image_path = str(fake)
    app.extract_message()
    assert len(app.errors) == 1
    assert "Could not read the image" in app.errors[0]


def test_extract_shows_hidden_message(app, tmp_path):
    cover = tmp_path / "cover.png"
    Image.new("RGB", (30, 30)).save(cover)
    out = tmp_path / "out.png"
    steganography_gui.hide_message_in_image(str(cover), "Merhaba ğş", str(out))
    app.extract_image_path = str(out)
    app.extract_message()
    assert app.errors == []
    assert app.extract_result.get() == "Merhaba ğş"


def test_loaded_image_name_is_shown(app, monkeypatch, tmp_path):
    assert app.hide_file_label.get() == "No image loaded"
    assert app.extract_file_label.get() == "No image loaded"

    chosen = str(tmp_path / "holiday.png")
    monkeypatch.setattr(steganography_gui.filedialog, "askopenfilename", lambda **kw: chosen)
    app.load_hide_image()
    assert app.hide_image_path == chosen
    assert app.hide_file_label.get() == "Loaded: holiday.png"

    app.extract_result.set("message of the previous image")
    app.load_extract_image()
    assert app.extract_image_path == chosen
    assert app.extract_file_label.get() == "Loaded: holiday.png"
    assert app.extract_result.get() == ""


def test_cancelled_dialog_keeps_the_previous_image(app, monkeypatch):
    app.hide_image_path = "/old/cover.png"
    app.hide_file_label.set("Loaded: cover.png")
    monkeypatch.setattr(steganography_gui.filedialog, "askopenfilename", lambda **kw: "")
    app.load_hide_image()
    assert app.hide_image_path == "/old/cover.png"
    assert app.hide_file_label.get() == "Loaded: cover.png"

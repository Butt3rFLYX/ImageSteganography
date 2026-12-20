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

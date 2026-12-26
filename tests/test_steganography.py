import pytest
from PIL import Image

from steganography_gui import (
    bits_to_message,
    extract_message_from_image,
    hide_message_in_image,
    message_to_bits,
)


@pytest.fixture
def cover(tmp_path):
    path = tmp_path / "cover.png"
    Image.new("RGB", (40, 30), (120, 200, 33)).save(path)
    return path


@pytest.mark.parametrize(
    "message",
    ["hello", "Grüße aus Mainz", "Türkçe: ğüşiöç İ", "Price: 5 € 🔐🦋", "line 1\nline 2", "a"],
)
def test_round_trip(cover, tmp_path, message):
    out = tmp_path / "out.png"
    hide_message_in_image(str(cover), message, str(out))
    assert extract_message_from_image(str(out)) == message


def test_bits_round_trip_unicode():
    assert bits_to_message(message_to_bits("ğ€🦋")) == "ğ€🦋"


def test_ascii_format_is_unchanged():
    # Images made with the old version must still be readable.
    assert message_to_bits("Hi") == format(2, "032b") + "01001000" + "01101001"


def test_old_latin1_images_still_decode():
    old_bits = format(3, "032b") + "".join(format(ord(c), "08b") for c in "für")
    assert bits_to_message(old_bits) == "für"


def test_message_too_long(cover, tmp_path):
    # 40 * 30 * 3 = 3600 bits, minus the 32-bit header = 446 bytes.
    hide_message_in_image(str(cover), "x" * 446, str(tmp_path / "ok.png"))
    with pytest.raises(ValueError, match="too long"):
        hide_message_in_image(str(cover), "x" * 447, str(tmp_path / "bad.png"))
    with pytest.raises(ValueError, match="too long"):
        hide_message_in_image(str(cover), "ğ" * 224, str(tmp_path / "bad.png"))


@pytest.mark.parametrize("name", ["out.jpg", "out.jpeg", "out.bmp", "out"])
def test_refuses_formats_that_lose_the_message(cover, tmp_path, name):
    with pytest.raises(ValueError, match=".png"):
        hide_message_in_image(str(cover), "secret", str(tmp_path / name))
    assert not (tmp_path / name).exists()


def test_uppercase_png_extension_is_fine(cover, tmp_path):
    out = tmp_path / "OUT.PNG"
    hide_message_in_image(str(cover), "secret", str(out))
    assert extract_message_from_image(str(out)) == "secret"


def test_jpeg_cover_works(tmp_path):
    cover = tmp_path / "cover.jpg"
    Image.new("RGB", (20, 20), (10, 20, 30)).save(cover)
    out = tmp_path / "out.png"
    hide_message_in_image(str(cover), "from a jpeg", str(out))
    assert extract_message_from_image(str(out)) == "from a jpeg"


def test_transparency_is_kept(tmp_path):
    cover = tmp_path / "cover.png"
    img = Image.new("RGBA", (20, 20), (255, 0, 0, 255))
    img.putpixel((0, 0), (9, 9, 9, 0))
    img.save(cover)
    out = tmp_path / "out.png"
    hide_message_in_image(str(cover), "alpha", str(out))
    with Image.open(out) as result:
        assert result.mode == "RGBA"
        assert result.getpixel((0, 0))[3] == 0
        assert result.getpixel((19, 19))[3] == 255
    assert extract_message_from_image(str(out)) == "alpha"


def test_image_without_message_returns_empty(tmp_path):
    plain = tmp_path / "plain.png"
    # All LSBs are 1, so the length header reads as 2**32 - 1 bytes.
    Image.new("RGB", (50, 50), (255, 255, 255)).save(plain)
    assert extract_message_from_image(str(plain)) == ""


def test_tiny_image(tmp_path):
    tiny = tmp_path / "tiny.png"
    Image.new("RGB", (2, 2)).save(tiny)
    assert extract_message_from_image(str(tiny)) == ""


def test_phone_photo_is_saved_upright(tmp_path):
    # Phones store portrait photos sideways and add an EXIF note on how to turn them.
    photo = Image.new("RGB", (40, 20), "blue")
    photo.paste("red", (0, 0, 20, 20))
    exif = Image.Exif()
    exif[0x0112] = 6  # orientation: turn 90 degrees clockwise to view
    path = tmp_path / "photo.jpg"
    photo.save(path, exif=exif, quality=95)

    out = tmp_path / "out.png"
    hide_message_in_image(str(path), "hello", str(out))

    assert extract_message_from_image(str(out)) == "hello"
    with Image.open(out) as saved:
        assert saved.size == (20, 40)
        red, _, blue = saved.getpixel((10, 5))
        assert red > 200 and blue < 50  # the red half is at the top
        red, _, blue = saved.getpixel((10, 35))
        assert red < 50 and blue > 200
        assert saved.getexif().get(0x0112, 1) == 1  # viewers must not turn it again


def test_image_with_damaged_exif_data_still_works(tmp_path):
    path = tmp_path / "damaged.png"
    Image.new("RGB", (40, 20), "blue").save(path, exif=b"Exif\x00\x00garbage!")
    out = tmp_path / "out.png"
    hide_message_in_image(str(path), "hello", str(out))
    assert extract_message_from_image(str(out)) == "hello"


def test_partly_damaged_picture_is_refused(tmp_path):
    path = tmp_path / "damaged.png"
    Image.effect_noise((200, 200), 100).save(path)
    data = bytearray(path.read_bytes())
    data[len(data) // 2] ^= 255  # one wrong byte in the middle of the picture
    path.write_bytes(data)
    with pytest.raises(OSError):
        hide_message_in_image(str(path), "hello", str(tmp_path / "out.png"))

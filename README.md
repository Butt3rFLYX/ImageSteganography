# Image Steganography GUI  

[![tests](https://github.com/Butt3rFLYX/ImageSteganography/actions/workflows/tests.yml/badge.svg)](https://github.com/Butt3rFLYX/ImageSteganography/actions/workflows/tests.yml)

This repository contains a Python program with a graphical user interface built with tkinter. The application allows you to hide a secret message inside an image using the least significant bit (LSB) steganography method and to extract a hidden message from an image.  

## Features  

* **Hide message**: Load an image, enter a secret message and save a new image where the message is encoded in the pixel data.  
* **Extract message**: Load an image that contains a hidden message and decode the secret text.  
* Uses the Pillow library for image processing and tkinter for the GUI.  
* Implements the LSB method to embed bits of the message into the least significant bits of the image's pixels.  
* Automatically handles message length and detects if the message is too long for the chosen image.  
* Any text can be hidden, including umlauts, other non-English letters and emoji (stored as UTF-8).  
* Transparent images keep their transparency.  

## Prerequisites  

* Python 3.x  
* Pillow: `pip install -r requirements.txt`  

## Usage  

Run the script:  

```
python steganography_gui.py
```  

The application opens with two tabs:  

1. **Hide**: Click **Load Image** to choose a cover image (its file name is shown below the button), enter your secret message in the text field and click **Save** to generate a new image file with the hidden message.  

2. **Extract**: Click **Load Image** to select an image containing a hidden message and click **Extract** to display the hidden text. You can scroll through it, select it and copy it.  

The output image is saved to a file you choose during the saving process. It is always saved as PNG: lossy formats such as JPEG would destroy the hidden message. The cover image you load can be PNG, JPEG or BMP.

## Security note

This program **hides** a message, it does **not encrypt** it. Anyone who runs this program (or any other LSB tool) on the image can read the message in plain text. Changes in the least significant bits can also be detected with statistical tools, so it is not invisible to someone who is looking for it.

Messengers and social networks usually compress uploaded images. That destroys the hidden message, so send the PNG file as a document or file instead.

If the message has to stay secret, use [CIPHERIS](https://github.com/Butt3rFLYX/CIPHERIS) instead: it encrypts the message with a randomly generated key (Argon2id + XChaCha20-Poly1305) before hiding it in the image.

## Running the tests

```
python -m pip install pytest -r requirements.txt
python -m pytest
```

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

1. **Hide**: Click **Load Image** to choose a cover image, enter your secret message in the text field and click **Save** to generate a new image file with the hidden message.  

2. **Extract**: Click **Load Image** to select an image containing a hidden message and click **Decrypt** to display the extracted text.  

The output image is saved to a file you choose during the saving process. It is always saved as PNG: lossy formats such as JPEG would destroy the hidden message. The cover image you load can be PNG, JPEG or BMP.

## Running the tests

```
python -m pip install pytest -r requirements.txt
python -m pytest
```

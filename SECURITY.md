# Security policy

## Reporting a vulnerability

Please do not report vulnerabilities in a public issue. Use one of these ways instead:

* *Report a vulnerability* in the **Security** tab of this repository
* email to **contact@mak8tech.com**

Please do not attach private pictures or real messages; an example image is enough. You will get an answer within 14 days.

Fixes are made on the `main` branch.

## What is in scope

* hiding and extracting messages, and opening image files (`steganography_gui.py`)
* for example: an image file that crashes the program, or a message that is written or read incorrectly

## Limits you should know

* This program **hides** a message, it does **not encrypt** it. Anyone who suspects a message can read it with this or
  a similar program.
* The changes in the image can be detected with statistical tools.
* There is no check that a message is genuine or unchanged. Somebody could replace it.

These points are known properties of the method, not vulnerabilities. For messages that must stay secret, use
[CIPHERIS](https://github.com/Butt3rFLYX/CIPHERIS).

# Google Drive Image Uploader

A Python script that uploads local images to a Google Drive folder and skips duplicate files.

## Features

- OAuth authentication
- Automatic token refresh
- Upload images to Google Drive
- Skip already uploaded images
- Supports:
  - jpg
  - jpeg
  - png
  - gif
  - bmp
  - webp
  - tiff

## Installation

pip install -r requirements.txt

## Setup

1. Create a Google Cloud project
2. Enable Google Drive API
3. Download client_secret.json
4. Place it in the project root

## Run

python uploader.py

#!/usr/bin/env python3
"""
Rail Gallery Uploader
---------------------
Run this script to add photos to your GitHub Pages gallery.
It resizes images, updates the gallery data, commits and pushes automatically.

Requirements:
    pip install pillow gitpython
"""

import os
import sys
import json
import shutil
import subprocess
from pathlib import Path
from datetime import datetime

try:
    from PIL import Image
except ImportError:
    print("Installing required packages...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pillow", "gitpython"])
    from PIL import Image

try:
    import git
except ImportError:
    import git

# ─────────────────────────────────────────────
# CONFIGURATION — edit these to match your setup
# ─────────────────────────────────────────────
REPO_PATH = "C:\Random\Train Gallery"          # Path to your local repo (. = current folder)
GITHUB_USERNAME = "NotIsch"     # Your GitHub username  e.g. "johndoe"
REPO_NAME = "TrainGallery"           # Your repo name        e.g. "rail-gallery"
# ─────────────────────────────────────────────

PHOTOS_DIR = "photos"
DATA_FILE = "gallery-data.json"
THUMB_SIZE = (600, 400)

TRAIN_CLASSES = [
    "Steam",
    "Diesel — Class 20-37",
    "Diesel — Class 40-69",
    "Diesel — Class 66",
    "Diesel — Class 67-70",
    "Electric",
    "DMU",
    "EMU",
    "HST",
    "Heritage / Preserved",
    "Freight",
    "Tram / Light Rail",
    "Other",
]


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def print_header():
    print("=" * 50)
    print("  🚂  RAIL GALLERY UPLOADER")
    print("=" * 50)
    print()


def load_data(repo_path):
    data_path = Path(repo_path) / DATA_FILE
    if data_path.exists():
        with open(data_path) as f:
            return json.load(f)
    return {"photos": []}


def save_data(repo_path, data):
    data_path = Path(repo_path) / DATA_FILE
    with open(data_path, "w") as f:
        json.dump(data, f, indent=2)


def pick_image():
    print("Enter the full path to your photo:")
    print("(You can drag and drop the file into this window on most systems)")
    print()
    path = input("  Path: ").strip().strip('"').strip("'")
    p = Path(path)
    if not p.exists():
        print(f"\n  ✗ File not found: {path}")
        return None
    if p.suffix.lower() not in [".jpg", ".jpeg", ".png", ".webp", ".tiff", ".bmp"]:
        print(f"\n  ✗ Unsupported file type: {p.suffix}")
        return None
    return p


def pick_class():
    print("\nTrain class / type:")
    for i, cls in enumerate(TRAIN_CLASSES, 1):
        print(f"  {i:>2}. {cls}")
    print()
    while True:
        choice = input("  Enter number: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(TRAIN_CLASSES):
            return TRAIN_CLASSES[int(choice) - 1]
        print("  Please enter a number from the list.")


def get_details():
    print()
    title = input("  Photo title (e.g. '47 at Westbury'): ").strip()
    if not title:
        title = "Untitled"

    location = input("  Location (e.g. 'Westbury, Wiltshire'): ").strip()

    loco = input("  Loco number / name (optional): ").strip()

    print("\n  Date photo was taken (leave blank for today):")
    date_str = input("  Date (DD/MM/YYYY): ").strip()
    if date_str:
        try:
            date_obj = datetime.strptime(date_str, "%d/%m/%Y")
            date_iso = date_obj.strftime("%Y-%m-%d")
            date_display = date_obj.strftime("%d %B %Y")
        except ValueError:
            print("  Could not parse date, using today.")
            date_iso = datetime.today().strftime("%Y-%m-%d")
            date_display = datetime.today().strftime("%d %B %Y")
    else:
        date_iso = datetime.today().strftime("%Y-%m-%d")
        date_display = datetime.today().strftime("%d %B %Y")

    notes = input("  Notes / description (optional): ").strip()

    return {
        "title": title,
        "location": location,
        "loco": loco,
        "date_iso": date_iso,
        "date_display": date_display,
        "notes": notes,
    }


def process_image(src_path, repo_path, photo_id):
    photos_dir = Path(repo_path) / PHOTOS_DIR
    photos_dir.mkdir(exist_ok=True)

    suffix = src_path.suffix.lower()
    if suffix in [".jpg", ".jpeg"]:
        ext = ".jpg"
    else:
        ext = ".jpg"  # convert everything to jpg for web

    dest_filename = f"{photo_id}{ext}"
    dest_path = photos_dir / dest_filename

    print(f"\n  Processing image...")
    img = Image.open(src_path)

    # Convert to RGB (handles PNGs with transparency, etc.)
    if img.mode != "RGB":
        img = img.convert("RGB")

    # Resize keeping aspect ratio, max 1600px wide
    max_w = 1600
    if img.width > max_w:
        ratio = max_w / img.width
        new_h = int(img.height * ratio)
        img = img.resize((max_w, new_h), Image.LANCZOS)

    img.save(dest_path, "JPEG", quality=85, optimize=True)

    # Make thumbnail
    thumb_filename = f"{photo_id}_thumb{ext}"
    thumb_path = photos_dir / thumb_filename
    thumb = img.copy()
    thumb.thumbnail(THUMB_SIZE, Image.LANCZOS)
    thumb.save(thumb_path, "JPEG", quality=75, optimize=True)

    size_kb = dest_path.stat().st_size // 1024
    print(f"  ✓ Saved as {dest_filename} ({size_kb} KB)")

    return dest_filename, thumb_filename


def git_commit_and_push(repo_path, title):
    print("\n  Pushing to GitHub...")
    try:
        repo = git.Repo(repo_path)
        repo.git.add(A=True)
        repo.index.commit(f"Add photo: {title}")
        origin = repo.remote(name="origin")
        origin.push()
        print("  ✓ Pushed successfully!")
        return True
    except Exception as e:
        print(f"  ✗ Git error: {e}")
        print("  You may need to commit and push manually.")
        return False


def list_photos(data):
    photos = data.get("photos", [])
    if not photos:
        print("  No photos yet.")
        return
    print(f"  {len(photos)} photo(s) in gallery:\n")
    for i, p in enumerate(photos[-10:], 1):
        print(f"  {i:>3}. [{p.get('train_class','?')}] {p['title']} — {p.get('date_display','')}")
    if len(photos) > 10:
        print(f"       ... and {len(photos)-10} more")


def delete_photo(data, repo_path):
    photos = data.get("photos", [])
    if not photos:
        print("  No photos to delete.")
        return data

    list_photos(data)
    print()
    choice = input("  Enter photo number to delete (or blank to cancel): ").strip()
    if not choice or not choice.isdigit():
        return data

    idx = int(choice) - 1
    recent = photos[-10:]
    if idx < 0 or idx >= len(recent):
        print("  Invalid number.")
        return data

    photo = recent[idx]
    confirm = input(f"  Delete '{photo['title']}'? (y/n): ").strip().lower()
    if confirm != "y":
        print("  Cancelled.")
        return data

    # Remove files
    for key in ["filename", "thumb"]:
        f = Path(repo_path) / PHOTOS_DIR / photo.get(key, "")
        if f.exists():
            f.unlink()

    data["photos"] = [p for p in photos if p["id"] != photo["id"]]
    save_data(repo_path, data)
    git_commit_and_push(repo_path, f"Delete: {photo['title']}")
    print("  ✓ Photo deleted.")
    return data


def setup_check():
    """Warn if config hasn't been filled in."""
    if not GITHUB_USERNAME or not REPO_NAME:
        print("  ⚠  Please open upload.py and fill in GITHUB_USERNAME and REPO_NAME")
        print("     at the top of the file before using.\n")


def main():
    clear()
    print_header()
    setup_check()

    repo_path = Path(REPO_PATH).resolve()
    data = load_data(repo_path)

    while True:
        print("What would you like to do?\n")
        print("  1. Add a new photo")
        print("  2. List photos in gallery")
        print("  3. Delete a photo")
        print("  4. Quit")
        print()
        choice = input("  Choice: ").strip()

        if choice == "1":
            print()
            src = pick_image()
            if not src:
                continue

            train_class = pick_class()
            details = get_details()

            photo_id = f"photo_{int(datetime.now().timestamp())}"
            filename, thumb = process_image(src, repo_path, photo_id)

            entry = {
                "id": photo_id,
                "filename": filename,
                "thumb": thumb,
                "train_class": train_class,
                **details,
            }

            data["photos"].append(entry)
            save_data(repo_path, data)

            print(f"\n  ✓ Added to gallery data.")
            git_commit_and_push(repo_path, details["title"])

            if GITHUB_USERNAME and REPO_NAME:
                print(f"\n  🌐 View at: https://{GITHUB_USERNAME}.github.io/{REPO_NAME}/")

            print()
            input("  Press Enter to continue...")
            clear()
            print_header()

        elif choice == "2":
            print()
            list_photos(data)
            print()
            input("  Press Enter to continue...")
            clear()
            print_header()

        elif choice == "3":
            print()
            data = delete_photo(data, repo_path)
            print()
            input("  Press Enter to continue...")
            clear()
            print_header()

        elif choice == "4":
            print("\n  Goodbye! 🚂\n")
            break

        else:
            print("  Please enter 1, 2, 3 or 4.\n")


if __name__ == "__main__":
    main()

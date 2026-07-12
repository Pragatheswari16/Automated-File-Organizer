import os
import shutil
from pathlib import Path

# Define the target directory you want to clean up
# Use Path.home() / "Downloads" for your downloads folder, or specify a custom path
TARGET_DIR = Path.home() / "Downloads"

# Define the file categories and their corresponding extensions
TRACKED_EXTENSIONS = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls", ".pptx", ".csv", ".md"],
    "Audio": [".mp3", ".wav", ".aac", ".flac", ".ogg"],
    "Video": [".mp4", ".mov", ".avi", ".mkv", ".wmv"],
    "Archives": [".zip", ".tar", ".gz", ".rar", ".7z"],
    "Executables": [".exe", ".dmg", ".pkg", ".msi", ".sh"],
}

def organize_folder(target_path):
    target_path = Path(target_path)
    
    if not target_path.exists():
        print(f"Error: The directory '{target_path}' does not exist.")
        return

    print(f"Scanning and organizing: {target_path}...\n")
    moved_count = 0

    # Iterate through all items in the target directory
    for item in target_path.iterdir():
        # Skip directories and hidden system files
        if item.is_dir() or item.name.startswith('.'):
            continue

        # Get the file extension (lowercase to handle .PNG vs .png)
        file_ext = item.suffix.lower()
        
        # Find the correct destination folder based on extension
        moved = False
        for category, extensions in TRACKED_EXTENSIONS.items():
            if file_ext in extensions:
                dest_folder = target_path / category
                
                # Create the category folder if it doesn't exist yet
                dest_folder.mkdir(exist_ok=True)
                
                # Handle potential filename collisions
                dest_path = dest_folder / item.name
                if dest_path.exists():
                    # If file exists, append a number to the filename
                    base, ext = os.path.splitext(item.name)
                    counter = 1
                    while dest_path.exists():
                        dest_path = dest_folder / f"{base}_{counter}{ext}"
                        counter += 1

                # Move the file
                try:
                    shutil.move(str(item), str(dest_path))
                    print(f"Moved: {item.name} -> {category}/")
                    moved_count += 1
                except Exception as e:
                    print(f"Failed to move {item.name}: {e}")
                
                moved = True
                break
        
        # Optional: Move unknown files to an 'Others' folder
        if not moved:
            others_folder = target_path / "Others"
            others_folder.mkdir(exist_ok=True)
            try:
                shutil.move(str(item), str(others_folder / item.name))
                print(f"Moved: {item.name} -> Others/")
                moved_count += 1
            except Exception as e:
                print(f"Failed to move {item.name}: {e}")

    print(f"\n✨ Cleanup complete! Total files moved: {moved_count}")

if __name__ == "__main__":
    organize_folder(TARGET_DIR)

import os
import shutil
from pathlib import Path
from flask import Flask, render_template_string, request

app = Flask(__name__)

TRACKED_EXTENSIONS = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp"],
    "Documents": [".pdf", ".docx", ".doc", ".txt", ".xlsx", ".xls", ".pptx", ".csv", ".md"],
    "Audio": [".mp3", ".wav", ".aac", ".flac", ".ogg"],
    "Video": [".mp4", ".mov", ".avi", ".mkv", ".wmv"],
    "Archives": [".zip", ".tar", ".gz", ".rar", ".7z"],
    "Executables": [".exe", ".dmg", ".pkg", ".msi", ".sh"],
}

# Single-file HTML/CSS Web UI
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Automated File Organizer</title>
    <style>
        * { box-sizing: border-box; font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; }
        body { background: #f4f7f6; margin: 0; padding: 20px; display: flex; justify-content: center; }
        .container { max-width: 700px; width: 100%; background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.1); }
        h1 { color: #2c3e50; text-align: center; margin-bottom: 10px; }
        p.subtitle { text-align: center; color: #7f8c8d; margin-bottom: 25px; }
        form { display: flex; flex-direction: column; gap: 15px; margin-bottom: 25px; }
        input[type="text"] { padding: 12px; border: 1px solid #ccc; border-radius: 6px; font-size: 15px; width: 100%; }
        input[type="text"]:focus { border-color: #27ae60; outline: none; }
        button { background: #27ae60; color: white; border: none; padding: 12px; border-radius: 6px; font-size: 16px; font-weight: bold; cursor: pointer; }
        button:hover { background: #219150; }
        .alert { padding: 15px; border-radius: 6px; margin-bottom: 20px; font-weight: 500; }
        .alert-error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        .alert-success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .log-box { background: #2d3748; color: #a0aec0; padding: 15px; border-radius: 6px; font-family: monospace; font-size: 13px; max-height: 250px; overflow-y: auto; }
        .log-item { margin-bottom: 5px; }
        .log-item span { color: #48bb78; }
    </style>
</head>
<body>
    <div class="container">
        <h1>📁 Automated File Organizer</h1>
        <p class="subtitle">Organize your messy folders automatically into categories</p>
        
        <form action="/organize" method="POST">
            <label for="folder_path"><strong>Enter Folder Path to Clean:</strong></label>
            <input type="text" id="folder_path" name="folder_path" value="{{ default_path }}" required placeholder="e.g. C:\\Users\\Name\\Downloads">
            <button type="submit">Organize Folder Now</button>
        </form>

        {% if message %}
            <div class="alert {{ 'alert-success' if success else 'alert-error' }}">
                {{ message }}
            </div>
        {% endif %}

        {% if logs %}
            <h3>Organization Activity Log:</h3>
            <div class="log-box">
                {% for log in logs %}
                    <div class="log-item">✔ Moved <span>{{ log.file }}</span> ➔ <strong>{{ log.category }}</strong></div>
                {% endfor %}
            </div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route("/")
def index():
    default_path = str(Path.home() / "Downloads")
    return render_template_string(HTML_TEMPLATE, default_path=default_path)

@app.route("/organize", methods=["POST"])
def organize():
    folder_path_str = request.form.get("folder_path", "").strip()
    target_path = Path(folder_path_str)
    default_path = str(Path.home() / "Downloads")

    if not target_path.exists() or not target_path.is_dir():
        return render_template_string(
            HTML_TEMPLATE, 
            default_path=folder_path_str, 
            message="Error: The specified folder path does not exist!", 
            success=False
        )

    moved_logs = []
    
    for item in target_path.iterdir():
        if item.is_dir() or item.name.startswith('.'):
            continue

        file_ext = item.suffix.lower()
        moved = False

        for category, extensions in TRACKED_EXTENSIONS.items():
            if file_ext in extensions:
                dest_folder = target_path / category
                dest_folder.mkdir(exist_ok=True)
                
                dest_path = dest_folder / item.name
                if dest_path.exists():
                    base, ext = os.path.splitext(item.name)
                    counter = 1
                    while dest_path.exists():
                        dest_path = dest_folder / f"{base}_{counter}{ext}"
                        counter += 1

                try:
                    shutil.move(str(item), str(dest_path))
                    moved_logs.append({"file": item.name, "category": category})
                    moved = True
                except Exception:
                    pass
                break
        
        if not moved:
            others_folder = target_path / "Others"
            others_folder.mkdir(exist_ok=True)
            try:
                shutil.move(str(item), str(others_folder / item.name))
                moved_logs.append({"file": item.name, "category": "Others"})
            except Exception:
                pass

    success_msg = f"✨ Cleanup complete! Total files organized: {len(moved_logs)}"
    return render_template_string(
        HTML_TEMPLATE, 
        default_path=folder_path_str, 
        message=success_msg, 
        success=True, 
        logs=moved_logs
    )

if __name__ == "__main__":
    print("Starting File Organizer Web Server...")
    app.run(debug=True, port=5000)

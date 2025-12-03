#!/usr/bin/env python3
"""
File server to serve project files for download.
Runs on port 5005.
"""

import os
from flask import Flask, send_file, send_from_directory, jsonify
from pathlib import Path

app = Flask(__name__)

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.absolute()

# Files to exclude from serving
EXCLUDED_FILES = {
    '__pycache__',
    '.git',
    '.env',
    'file_server.py',
    '.spec-kit'
}

# Directories to exclude
EXCLUDED_DIRS = {
    '__pycache__',
    '.git',
    '.spec-kit'
}


@app.route('/')
def index():
    """List all available files for download."""
    files = []
    for item in PROJECT_ROOT.iterdir():
        if item.name in EXCLUDED_FILES:
            continue
        if item.is_dir() and item.name in EXCLUDED_DIRS:
            continue
        
        file_info = {
            'name': item.name,
            'type': 'directory' if item.is_dir() else 'file',
            'size': get_size(item) if item.is_file() else None,
            'url': f'/download/{item.name}'
        }
        files.append(file_info)
    
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Project Files Download Server</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 50px auto;
                padding: 20px;
                background-color: #f5f5f5;
            }
            h1 {
                color: #333;
            }
            .file-list {
                background: white;
                border-radius: 8px;
                padding: 20px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            .file-item {
                padding: 10px;
                border-bottom: 1px solid #eee;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            .file-item:last-child {
                border-bottom: none;
            }
            .file-name {
                font-weight: bold;
                color: #0066cc;
            }
            .file-size {
                color: #666;
                font-size: 0.9em;
            }
            a {
                text-decoration: none;
                color: #0066cc;
            }
            a:hover {
                text-decoration: underline;
            }
            .type-badge {
                display: inline-block;
                padding: 2px 8px;
                border-radius: 4px;
                font-size: 0.8em;
                margin-left: 10px;
            }
            .type-file {
                background-color: #e3f2fd;
                color: #1976d2;
            }
            .type-directory {
                background-color: #f3e5f5;
                color: #7b1fa2;
            }
        </style>
    </head>
    <body>
        <h1>Project Files Download Server</h1>
        <div class="file-list">
    """
    
    for file_info in sorted(files, key=lambda x: (x['type'] == 'directory', x['name'])):
        file_type_class = 'type-directory' if file_info['type'] == 'directory' else 'type-file'
        size_text = f" ({format_size(file_info['size'])})" if file_info['size'] else ""
        html += f"""
            <div class="file-item">
                <div>
                    <a href="{file_info['url']}" class="file-name">{file_info['name']}</a>
                    <span class="type-badge {file_type_class}">{file_info['type']}</span>
                </div>
                <div class="file-size">{size_text}</div>
            </div>
        """
    
    html += """
        </div>
    </body>
    </html>
    """
    
    return html


@app.route('/download/<path:filename>')
def download_file(filename):
    """Download a file or directory."""
    file_path = PROJECT_ROOT / filename
    
    # Security check: ensure file is within project root
    try:
        file_path.resolve().relative_to(PROJECT_ROOT.resolve())
    except ValueError:
        return jsonify({'error': 'Access denied'}), 403
    
    if not file_path.exists():
        return jsonify({'error': 'File not found'}), 404
    
    if file_path.is_dir():
        # For directories, create a zip file on the fly
        import zipfile
        import tempfile
        import shutil
        
        temp_zip = tempfile.NamedTemporaryFile(delete=False, suffix='.zip')
        try:
            with zipfile.ZipFile(temp_zip.name, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(file_path):
                    # Skip excluded directories
                    dirs[:] = [d for d in dirs if d not in EXCLUDED_DIRS]
                    
                    for file in files:
                        file_full_path = Path(root) / file
                        arcname = file_full_path.relative_to(PROJECT_ROOT)
                        zipf.write(file_full_path, arcname)
            
            return send_file(
                temp_zip.name,
                as_attachment=True,
                download_name=f'{filename}.zip',
                mimetype='application/zip'
            )
        finally:
            # Clean up temp file after sending
            os.unlink(temp_zip.name)
    else:
        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename
        )


@app.route('/api/files')
def api_files():
    """API endpoint to list files as JSON."""
    files = []
    for item in PROJECT_ROOT.iterdir():
        if item.name in EXCLUDED_FILES:
            continue
        if item.is_dir() and item.name in EXCLUDED_DIRS:
            continue
        
        file_info = {
            'name': item.name,
            'type': 'directory' if item.is_dir() else 'file',
            'size': get_size(item) if item.is_file() else None,
            'url': f'/download/{item.name}'
        }
        files.append(file_info)
    
    return jsonify({'files': files})


def get_size(path):
    """Get file size in bytes."""
    try:
        return path.stat().st_size
    except OSError:
        return None


def format_size(size_bytes):
    """Format file size in human-readable format."""
    if size_bytes is None:
        return "Unknown"
    
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


if __name__ == '__main__':
    print(f"Starting file server on port 5005...")
    print(f"Serving files from: {PROJECT_ROOT}")
    print(f"Access the server at: http://localhost:5005")
    app.run(host='0.0.0.0', port=5005, debug=False)


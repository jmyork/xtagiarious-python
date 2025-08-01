import os
import uuid
import ffmpeg
from pathlib import Path
from flask import Flask, request, jsonify
from PIL import Image

app = Flask(__name__)

ALLOWED_EXTENSIONS = {
    '.jpg', '.jpeg', '.png', '.webp', '.gif',
    '.mp4', '.mov', '.avi', '.mp3', '.wav', '.aac'
}

def is_allowed_file(filename):
    return os.path.splitext(filename)[1].lower() in ALLOWED_EXTENSIONS

def compress_image(file, destination, ext):
    image = Image.open(file)
    image.save(destination, lossless=True if ext == '.webp' else None, optimize=True)

def compress_media(input_path, output_path, ext):
    if ext in ['.mp4', '.mov', '.avi']:
        (
            ffmpeg
            .input(input_path)
            .output(output_path, vcodec='libx264', crf=28, preset='fast', acodec='aac', strict='experimental')
            .run(overwrite_output=True)
        )
    elif ext in ['.mp3', '.wav', '.aac']:
        (
            ffmpeg
            .input(input_path)
            .output(output_path, audio_bitrate='128k')
            .run(overwrite_output=True)
        )

def save_uploaded_file(file, folder: str) -> str:
    ext = os.path.splitext(file.filename)[1].lower()
    if not is_allowed_file(file.filename):
        raise ValueError("Tipo de ficheiro não suportado.")

    Path(folder).mkdir(parents=True, exist_ok=True)

    temp_path = os.path.join(folder, f"temp_{uuid.uuid4().hex}{ext}")
    final_name = f"{uuid.uuid4().hex}{ext}"
    final_path = os.path.join(folder, final_name)

    file.save(temp_path)

    try:
        if ext in ['.jpg', '.jpeg', '.png', '.webp']:
            compress_image(temp_path, final_path, ext)
        elif ext in ['.mp4', '.mov', '.avi', '.mp3', '.wav', '.aac']:
            compress_media(temp_path, final_path, ext)
        else:
            os.rename(temp_path, final_path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    return final_name

@app.route('/upload', methods=['POST'])
def upload():
    file = request.files.get('file')
    folder = request.form.get('folder', 'uploads')

    if not file:
        return jsonify({"error": "Nenhum ficheiro enviado."}), 400

    try:
        filename = save_uploaded_file(file, folder)
        return jsonify({"filename": filename})
    except Exception as e:
        return jsonify({"error": e}), 400

if __name__ == '__main__':
    app.run(debug=True)

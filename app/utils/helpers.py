import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app

def allowed_file(filename: str) -> bool:
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif', 'webp'})

def save_uploaded_file(file_storage) -> str:
    """
    Saves an uploaded file with a randomized safe filename inside uploads folder.
    Returns the relative path stored in database (e.g. 'uploads/uuid.jpg').
    """
    if not file_storage or file_storage.filename == '':
        return None

    if not allowed_file(file_storage.filename):
        raise ValueError("Invalid file format. Allowed formats: PNG, JPG, JPEG, GIF, WEBP.")

    original_ext = file_storage.filename.rsplit('.', 1)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}.{original_ext}"
    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    destination = os.path.join(upload_folder, unique_filename)
    file_storage.save(destination)
    return unique_filename

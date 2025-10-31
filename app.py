from flask import Flask, request, jsonify, render_template
from azure.storage.blob import BlobServiceClient, ContentSettings
from datetime import datetime
import os

# === configuration ===
STORAGE_CONN_STR = os.environ.get("AZURE_STORAGE_CONNECTION_STRING")
STORAGE_ACCOUNT_URL = os.environ.get("STORAGE_ACCOUNT_URL")
IMAGES_CONTAINER = os.environ.get("IMAGES_CONTAINER", "lanternfly-images")

bsc = BlobServiceClient.from_connection_string(STORAGE_CONN_STR)
cc = bsc.get_container_client(IMAGES_CONTAINER)

app = Flask(__name__)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB limit

def sanitize_filename(name: str) -> str:
    return os.path.basename(name).replace(" ", "_")

def is_image_file(filename: str) -> bool:
    allowed = (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff")
    return filename.lower().endswith(allowed)

# === upload endpoint ===
@app.post("/api/v1/upload")
def upload():
    if "file" not in request.files:
        return jsonify(ok=False, error="No file uploaded"), 400

    f = request.files["file"]
    data = f.read()

    if len(data) > MAX_FILE_SIZE:
        return jsonify(ok=False, error="File too large (10MB max)"), 400
    if not is_image_file(f.filename):
        return jsonify(ok=False, error="Not a valid image"), 400

    clean_name = sanitize_filename(f.filename)
    timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%S")
    blob_name = f"{timestamp}-{clean_name}"

    try:
        blob_client = cc.get_blob_client(blob_name)
        blob_client.upload_blob(
            data,
            overwrite=True,
            content_settings=ContentSettings(content_type=f.mimetype)
        )
    except Exception as e:
        print("Upload error:", e)
        return jsonify(ok=False, error="Upload failed"), 500

    public_url = f"{cc.url}/{blob_name}"
    return jsonify(ok=True, url=public_url)

# === gallery page ===
@app.get("/api/v1/gallery")
def gallery_page():
    images = [{"name": b.name, "url": f"{cc.url}/{b.name}"} for b in cc.list_blobs()]
    return render_template("gallery.html", gallery=images)

# === optional health check ===
@app.get("/api/v1/health")
def health():
    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
from flask import Flask, request, jsonify, render_template
from azure.storage.blob import BlobServiceClient, ContentSettings
from datetime import datetime
import os

# === configuration ===
STORAGE_CONN_STR = os.environ.get("AZURE_STORAGE_CONNECTION_STRING")
STORAGE_ACCOUNT_URL = os.environ.get("STORAGE_ACCOUNT_URL")
IMAGES_CONTAINER = os.environ.get("IMAGES_CONTAINER", "lanternfly-images")

bsc = BlobServiceClient.from_connection_string(STORAGE_CONN_STR)
cc = bsc.get_container_client(IMAGES_CONTAINER)

app = Flask(__name__)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB limit

def sanitize_filename(name: str) -> str:
    return os.path.basename(name).replace(" ", "_")

def is_image_file(filename: str) -> bool:
    allowed = (".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff")
    return filename.lower().endswith(allowed)

# === upload endpoint ===
@app.post("/api/v1/upload")
def upload():
    if "file" not in request.files:
        return jsonify(ok=False, error="No file uploaded"), 400

    f = request.files["file"]
    data = f.read()

    if len(data) > MAX_FILE_SIZE:
        return jsonify(ok=False, error="File too large (10MB max)"), 400
    if not is_image_file(f.filename):
        return jsonify(ok=False, error="Not a valid image"), 400

    clean_name = sanitize_filename(f.filename)
    timestamp = datetime.utcnow().strftime("%Y%m%dT%H%M%S")
    blob_name = f"{timestamp}-{clean_name}"

    try:
        blob_client = cc.get_blob_client(blob_name)
        blob_client.upload_blob(
            data,
            overwrite=True,
            content_settings=ContentSettings(content_type=f.mimetype)
        )
    except Exception as e:
        print("Upload error:", e)
        return jsonify(ok=False, error="Upload failed"), 500

    public_url = f"{cc.url}/{blob_name}"
    return jsonify(ok=True, url=public_url)

# === gallery page ===
@app.get("/api/v1/gallery")
def gallery_page():
    images = [{"name": b.name, "url": f"{cc.url}/{b.name}"} for b in cc.list_blobs()]
    return render_template("gallery.html", gallery=images)

# === optional health check ===
@app.get("/api/v1/health")
def health():
    return "OK", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)







from flask import Flask, request, jsonify, send_from_directory
import os
import datetime
import shutil
import psutil
import socket
import changeImage
import reports
import emails
from dotenv import load_dotenv
load_dotenv()


app = Flask(__name__, static_folder='static')

BASE_DIR = os.path.dirname(__file__)
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
IMAGE_DIR = os.path.join(BASE_DIR, 'supplier-data', 'images')
DESC_DIR = os.path.join(BASE_DIR, 'supplier-data', 'descriptions')

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(IMAGE_DIR, exist_ok=True)
os.makedirs(DESC_DIR, exist_ok=True)

fruits_db = []


@app.route('/')
def index():
    return send_from_directory('dashboard', 'index.html')

@app.route('/dashboard/<path:path>')
def serve_dashboard(path):
    return send_from_directory('dashboard', path)


@app.route('/supplier-data/images/<path:filename>')
def serve_images(filename):
    return send_from_directory(IMAGE_DIR, filename)


@app.route('/processed.pdf')
def serve_pdf():
    return send_from_directory(BASE_DIR, 'processed.pdf')

@app.route('/api/upload', methods=['POST'])
def upload_files():
    if 'files' not in request.files:
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files')
    saved_files = []

    for file in files:
        if file.filename.lower().endswith(('.tif', '.tiff', '.jpg', '.jpeg', '.png')):
            target_path = os.path.join(IMAGE_DIR, file.filename)
            file.save(target_path)
            saved_files.append(file.filename)
        elif file.filename.lower().endswith('.txt'):
            target_path = os.path.join(DESC_DIR, file.filename)
            file.save(target_path)
            saved_files.append(file.filename)

    return jsonify({'message': f'Uploaded {len(saved_files)} files successfully', 'files': saved_files}), 200


@app.route('/api/run-pipeline', methods=['POST'])
def run_pipeline():
    try:
        
        changeImage.process_image(IMAGE_DIR)

        
        added_count = 0
        summary_lines = []

        for file in sorted(os.listdir(DESC_DIR)):
            if file.endswith('.txt'):
                file_path = os.path.join(DESC_DIR, file)
                base_name = os.path.splitext(file)[0]

                with open(file_path, 'r', encoding='utf-8') as f:
                    lines = [line.strip() for line in f.readlines() if line.strip()]

                if len(lines) >= 3:
                    name = lines[0]
                    weight_str = lines[1].split()[0]
                    weight = int(weight_str)
                    description = " ".join(lines[2:])
                    image_name = f"{base_name}.jpeg"

                    item = {
                        "name": name,
                        "weight": weight,
                        "description": description,
                        "image_name": image_name
                    }

                    
                    if not any(f['name'] == name for f in fruits_db):
                        fruits_db.append(item)
                        added_count += 1

                    summary_lines.append(f"name: {name}<br/>weight: {lines[1]} <br/><br/>")


        if summary_lines:
            today = datetime.date.today().strftime("%B %d, %Y")
            title = f"Processed Update on {today}"
            summary_text = " ".join(summary_lines)
            attachment_path = os.path.join(BASE_DIR, "processed.pdf")

            reports.generate_report(attachment_path, title, summary_text)

            sender = os.getenv("SENDER_EMAIL")
            receiver = os.getenv("RECEIVER_EMAIL")
            app_password = os.getenv("APP_PASSWORD")
            subject = "Upload complete - Online Fruit Store"
            body = "All fruits are uploaded to our website successfully. A detailed list is attached."

            message = emails.generate_email(sender, receiver, subject, body, attachment_path)
            emails.send_email(message, sender, app_password)

        return jsonify({
            'status': 'success',
            'added_count': added_count,
            'total_fruits': len(fruits_db)
        }), 200

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/fruits/', methods=['GET', 'POST'])
def handle_fruits():
    if request.method == 'POST':
        data = request.get_json()
        fruits_db.append(data)
        return jsonify({'message': 'Fruit added successfully'}), 201
    return jsonify(fruits_db), 200


@app.route('/api/health', methods=['GET'])
def health_metrics():
    du = shutil.disk_usage("C:\\" if os.name == 'nt' else '/')
    disk_free_pct = round((du.free / du.total) * 100, 1)
    cpu_pct = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    mem_avail_mb = round(mem.available / (1024 * 1024), 1)

    localhost_ok = False
    try:
        hostname = socket.gethostbyname("localhost")
        localhost_ok = (hostname == "127.0.0.1")
    except Exception:
        pass

    health_status = {
        'disk_free_pct': disk_free_pct,
        'disk_ok': disk_free_pct >= 20,
        'cpu_pct': cpu_pct,
        'cpu_ok': cpu_pct <= 80,
        'mem_avail_mb': mem_avail_mb,
        'mem_ok': mem_avail_mb >= 100,
        'localhost_ok': localhost_ok
    }
    return jsonify(health_status), 200

if __name__ == '__main__':
    print("Starting Fruit Store Dashboard Backend on http://localhost:8000")
    app.run(port=8000, debug=True)
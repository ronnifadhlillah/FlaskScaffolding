import os
import uuid
from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Konfigurasi Database (contoh menggunakan SQLite)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///uploads.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Konfigurasi Folder Upload
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Batas total ukuran request (misal: 5 file x 2MB + buffer = 11MB)
app.config['MAX_CONTENT_LENGTH'] = 11 * 1024 * 1024

db = SQLAlchemy(app)

# --- MODEL DATABASE ---
class Dokumen(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    judul = db.Column(db.String(200), nullable=False)
    # Menyimpan daftar nama file dipisahkan koma (atau bisa buat tabel relasi One-to-Many)
    file_paths = db.Column(db.Text, nullable=False)

with app.app_context():
    db.create_all()

# --- KONSTANTA VALIDASI ---
MAX_FILES = 5
MAX_FILE_SIZE = 2 * 1024 * 1024  # 2 MB dalam bytes

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    judul = request.form.get('judul', '').strip()
    files = request.files.getlist('files')

    # 1. Validasi Judul
    if not judul:
        return jsonify({'error': 'Judul wajib diisi.'}), 400

    # 2. Validasi Keberadaan & Jumlah File
    if not files or len(files) == 0 or files[0].filename == '':
        return jsonify({'error': 'Minimal unggah 1 file.'}), 400

    if len(files) > MAX_FILES:
        return jsonify({'error': f'Maksimal hanya boleh mengunggah {MAX_FILES} file.'}), 400

    # 3. Validasi Ukuran Masing-Masing File (Sebelum menyimpan satu pun file)
    for file in files:
        # Pindahkan pointer ke akhir file untuk mengecek ukuran aslinya
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)  # Kembalikan pointer ke awal agar file bisa disimpan utuh

        if file_size > MAX_FILE_SIZE:
            return jsonify({
                'error': f'File "{file.filename}" melebihi ukuran maksimal 2 MB.'
            }), 400

    # 4. Jika semua validasi lolos, simpan file ke folder & catat ke database
    saved_filenames = []
    for file in files:
        original_name = secure_filename(file.filename)
        # Tambahkan UUID agar nama file unik dan tidak saling menimpa jika dari folder berbeda punya nama sama
        unique_name = f"{uuid.uuid4().hex}_{original_name}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
        
        file.save(file_path)
        saved_filenames.append(unique_name)

    # Simpan ke Database
    new_doc = Dokumen(
        judul=judul,
        file_paths=",".join(saved_filenames)
    )
    db.session.add(new_doc)
    db.session.commit()

    return jsonify({'message': 'Data dan file berhasil disimpan!'}), 200

# Menangani error jika total ukuran request melebihi MAX_CONTENT_LENGTH
@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({'error': 'Total ukuran file yang diunggah terlalu besar.'}), 413

if __name__ == '__main__':
    app.run(debug=True)
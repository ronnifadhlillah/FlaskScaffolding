from flask import Flask,g,Blueprint,render_template,session,request,jsonify,url_for
from engine.model import copyPat
from engine.session import loginRequired,roles
from engine.database import sessionLocal
from werkzeug.exceptions import abort
from werkzeug.utils import secure_filename
from sqlalchemy import desc,asc,text
from datetime import datetime,timezone
import os
import uuid
import html
import datetime
from werkzeug.exceptions import RequestEntityTooLarge
from werkzeug.utils import secure_filename


# If you're not use build in authentication, you can comment "@login_required".
# There's maybe have an error if you're not commented.
# Login & logout page maybe un-available. You can built in manually with different name.

app = Flask(__name__)
bp=Blueprint('route',__name__)

app.config["UPLOAD_FOLDER"] = os.path.join(app.root_path, "uploads")
app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "pdf", "txt", "csv", "zip"}
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.errorhandler(RequestEntityTooLarge)
def handle_large_file(error):
    return jsonify({"error": "Ukuran total file melebihi batas maksimal server."}), 413

@bp.route('/')
@loginRequired
def index():
    # print(copyPat())
    # Write down query and route to page
    currentDate=datetime.now(timezone.utc).timestamp()
    return render_template('index.jinja',currentDate=currentDate)

@bp.route('/home')
@loginRequired
def home():
    # print(copyPat())
    return render_template('home.jinja')

@bp.route('/p1')
@loginRequired
@roles(['1'])
def p1():
    return "Page 1"

@bp.route('/p2')
@loginRequired
@roles(["1","2"])
def p2():
    return "Page 2"

@bp.route('/insertSample',methods=("GET","POST"))
@loginRequired
@roles(['1'])
def insertSample():
    if request.method=="POST":
        return render_template("sample.jinja")

@bp.route('/upload',methods=['GET','POST'])
def upload():
    if request.method=='POST':
      files = request.files.getlist("files")
      if not files:
        return jsonify({"error": "Tidak ada file yang diterima"}), 400

      saved = []
      skipped = []

      for file in files:
        if not file or not file.filename:
            continue

        clean_name = secure_filename(file.filename)
        if not clean_name or not allowed_file(clean_name):
            skipped.append(file.filename)
            continue

        unique_name = f"{uuid.uuid4().hex[:8]}_{clean_name}"
        target_path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
        file.save(target_path)
        saved.append({"original": file.filename, "saved_as": unique_name})

      return jsonify({
        "saved_count": len(saved),
        "saved": saved,
        "skipped": skipped,
      }), 200

    return render_template('upload.jinja')

publicFolder=os.path.join(os.getcwd(),html.escape("public\\assets\\"))

def createFolderConf(folderName):
    if not os.path.exists(publicFolder+str(folderName)):
        os.mkdir(publicFolder+str(folderName))
        return folderName
    return str(folderName)


@bp.route("/save-content", methods=["POST"])
def save_content():
  content = request.form.get("content", "")
  jobAttachment=request.files.getlist("files")
  if jobAttachment==None or jobAttachment=="":
    sfn=""
  else:
    saved_file=[]
    for j in jobAttachment:

      fn=j.filename
      sfn=secure_filename(fn)
      folderConf=createFolderConf("sidfsdjfsdklfksdk")
      split=os.path.splitext(j.filename)
      j.save(os.path.join(publicFolder+folderConf,sfn))
  return jsonify({
    "status": "ok",
    "message": "Job berhasil dibuat",
    "redirect_url": url_for('route.insertSample')  # atau "/production/maintenance/job"
  }), 200   
  # Proses atau simpan HTML `content` ke database di sini
  # return f"Konten tersimpan:<br>{content}"

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
@bp.route("/upload_image", methods=["POST"])
def upload_image():
    if "file" not in request.files:
        return jsonify({"error": "Tidak ada field 'file' dalam request."}), 400
    file = request.files["file"]
    if not file or not file.filename:
        return jsonify({"error": "Nama file kosong atau tidak ada file."}), 400
    safe_name = secure_filename(file.filename)
    ext = safe_name.rsplit(".", 1)[1].lower() if "." in safe_name else ""
    if ext not in ALLOWED_EXTENSIONS and file.mimetype:
        mime_map = {
            "image/png": "png",
            "image/jpeg": "jpg",
            "image/gif": "gif",
            "image/webp": "webp",
        }
        ext = mime_map.get(file.mimetype.lower(), "")
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"error": "Format gambar tidak didukung (gunakan PNG, JPG, GIF, atau WebP)."}), 415
    upload_folder = os.path.join(os.getcwd(), "public", "uploads")
    os.makedirs(upload_folder, exist_ok=True)
    unique_filename = f"{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.{ext}"
    save_path = os.path.join(upload_folder, unique_filename)
    file.save(save_path)
    file_url = url_for("static", filename=f"uploads/{unique_filename}")
    return jsonify({"location": file_url}), 200
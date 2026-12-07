from flask import Flask,g,Blueprint,render_template,session,request,jsonify
from engine.model import copyPat
from engine.session import loginRequired,roles
from engine.database import sessionLocal
from werkzeug.exceptions import abort
from werkzeug.utils import secure_filename
from sqlalchemy import desc,asc,text
from datetime import datetime,timezone
import os
import uuid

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

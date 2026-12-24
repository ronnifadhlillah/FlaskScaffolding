from sqlalchemy.engine import Row
from flask import request,Flask,current_app
from datetime import datetime,date,timedelta
from werkzeug.utils import secure_filename
from urllib.parse import urlparse
import json
import bcrypt
import time
import random
import string
import decimal
import locale
import numpy as np
import uuid
import configparser
import os

cfg=configparser.ConfigParser()
cfg.read("config/app.py")
a=Flask(__name__)


# Like mixer this file is contain everything that you want to write.
# This code below is a stimulous of JSON encoder if you see an error JSON seriazible.
class JSONEncoder(json.JSONEncoder):
  def default(self, obj):
    if isinstance(obj, datetime):
      return obj.isoformat()  
    elif isinstance(obj, decimal.Decimal):
      return float(obj)  
    elif isinstance(obj, date):
      return obj.isoformat()  
    elif isinstance(obj, Row):
      return dict(obj)
    elif isinstance(obj, timedelta):
      return str(obj)
    elif isinstance(obj, np.integer):
      return int(obj)
    elif isinstance(obj, np.floating):
      return float(obj)
    elif isinstance(obj, np.ndarray):
      return obj.tolist()
    elif isinstance(obj,bytes):
      return str(obj)
    return super(JSONEncoder, self).default(obj)

def generateHash(key):
    salting=bcrypt.gensalt()
    hash=bcrypt.hashpw(key.encode(),salting)
    return hash

def checkHash(key1,key2):
    # compare the string just you've been input
    return bcrypt.checkpw(key1.encode(),key2.encode())

def randStr(prefix):
    key = string.ascii_lowercase
    return prefix+random.choice(key)

def randNumb(prefix):
    num=random.randint(1000000,9999999)
    return prefix+str(num)

def pageLoadTime():
    # initialize the variable start
    # to store the starting time of
    # execution of program
    start = time.time()

    # take any program but for
    # example we have taken the below
    # program
    a = 0
    for i in range(1000):
        a += (i**100)

    # now initialized the variable
    # end to store the ending time after
    # execution of program
    end = time.time()
    pl=end-start
    return pl

def copyPat():
  with a.app_context():
      return request.url

def nowInTimestamp():
  cur=datetime.now()
  strftime=cur.strftime('%Y-%m-%d %H:%M:%S')
  epochCon=datetime.timestamp(strftime)
  return epochCon

def epochConvertAll(ts,format='%d/%m/%Y %H:%M:%S'):
  epoch=datetime.fromtimestamp(int(ts))
  if ts is None:
    return ""
  return epoch.strftime(format)

def epochConvert(ts,format='%d/%m/%Y'):
  epoch=datetime.fromtimestamp(int(ts))
  if ts is None:
    return ""
  return epoch.strftime(format)

#Only date
def dateInTimestamp(dateString):
    date=datetime.datetime.strptime(dateString,'%d/%m/%Y')
    wib = datetime.timezone(datetime.timedelta(hours=7))
    date = date.replace(tzinfo=wib)
    utc_time = date.astimezone(datetime.timezone.utc)
    epochCon = int(utc_time.timestamp())
    return epochCon

# If datestring using full format
def dateInTimestampAll(dateString):
    date=datetime.datetime.strptime(dateString,'%d/%m/%Y %H:%M:%S')
    wib = datetime.timezone(datetime.timedelta(hours=7))
    date = date.replace(tzinfo=wib)
    utc_time = date.astimezone(datetime.timezone.utc)
    epochCon = int(utc_time.timestamp())
    return epochCon

# Currency using en-US format (e.g 2,000,000.98)
def localeCurrency(number):
  # Old script below
  # locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')
  # formatted_price = locale.format_string("%d", number, grouping=True)
  # formatPrice="{:.0f}".format(number)
  # return formatted_price
  if number==None:
    return ""
  try:
    locale.setlocale(locale.LC_ALL,"en_US.UTF-8")
  except locale.error:
    locale.setlocale(locale.LC_ALL,"C")
  val=float(number)
  if val.is_integer():
    return locale.format_string("d",int(val),grouping=True)
  else:
    formatted=locale.format_string("%.2f",val,grouping=True)
    return formatted.rstrip("0").rstrip(".")

def makeUKeys(prefix=None):
  uid=uuid.uuid4().hex
  if prefix:
    return prefix+uid
  else:
    return uid


def createFolderConf(folderName):
  if not os.path.exists(cfg["Bootstrap"]["Static"]+"/"+str(folderName)):
    os.mkdir(cfg["Bootstrap"]["Static"]+"/"+str(folderName))
    return str(folderName)
  return str(folderName)

def uploadFiles(files):
  fn=files.filename
  sfn=secure_filename(fn)
  getFolder=createFolderConf(randNumb+randStr+fn)
  return files.save(os.path.join(getFolder,sfn))

# File type validation
def allowed_file(filename: str,) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


# IF YOU USE A XHTML2PDF AND TINYMCE PACKAGE ON YOUR FORM CODE, CALL THIS FUNCTION
# THIS FUNCTION WORKING IF ON YOUR TINYMCE TEXTAREA CONTAIN IMAGE, TABLE, LI, ETC.
def fetch_pdf_resources(uri, rel):
  parsed_path = urlparse(uri).path or uri
  clean_path = parsed_path.lstrip("/")

  if clean_path.startswith("public/"):
    public_root = os.path.abspath(os.path.join(current_app.root_path, "..", "public"))
    rel_file = clean_path[len("public/"):]
    full_path = os.path.join(public_root, rel_file)
    if os.path.isfile(full_path):
      return full_path

  static_url = current_app.static_url_path.lstrip("/") + "/"
  if clean_path.startswith(static_url) and current_app.static_folder:
    rel_file = clean_path[len(static_url):]
    full_path = os.path.join(current_app.static_folder, rel_file)
    if os.path.isfile(full_path):
      return full_path

  return uri


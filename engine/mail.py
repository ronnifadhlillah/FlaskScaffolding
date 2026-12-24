from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email.utils import formataddr
from email import encoders
import smtplib
import configparser
import os

cfg=configparser.ConfigParser()
cfg.read("config/app.py")

def attachment(fp):
  if fp and os.path.exists(fp):
    fn=os.path.basename(fp)

  with open(fp,"rb") as attachment:
    part=MIMEBase("Application","octet-stream")
    part.st_payload(attachment.read())

  encoders.encode_base64(part)

  part.add_header("content-disposition",f"attachment;filename={fn}")
  return part

def mailConfig(subject,body,recipient,bcc=None,cc=None,attach=None):
  sendMail=cfg["Mail"]["Username"]
  smtpServer=cfg["Mail"]["Smtp"]
  smtpPort=int(cfg["Mail"]["Port"])
  smtpUsername=cfg["Mail"]["Username"]
  smtpPassword=cfg["Mail"]["Password"]
  
  msg=MIMEMultipart()
  msg["from"]=formataddr((cfg["Mail"]["masking"],sendMail))

  toList=[] if not recipient else ([recipient] if isinstance(recipient, str) else list(recipient))
  bccList=[] if not bcc else ([bcc] if isinstance(bcc, str) else list(bcc))
  ccList=[] if not cc else ([cc] if isinstance(cc, str) else list(cc))
  attachList=[] if not bcc else ([attach] if isinstance(attach, str) else list(attach))

  msg["To"]=", ".join(toList)
  if ccList:
    msg["Cc"]=", ".join(ccList)
    
  msg["subject"]=subject
  msg.attach(MIMEText(body,"html"))

  for fp in attachList:
    part = attachment(fp)
    if part is not None:
      msg.attach(part)

  if "Bcc" in msg:
    del msg["Bcc"]

  with smtplib.SMTP_SSL(smtpServer,int(smtpPort)) as srv:
    srv.login(smtpUsername,smtpPassword)
    srv.sendmail(sendMail,toList+ccList+bccList,msg.as_string())

# SAMPLECALL
mailConfig(
    subject="Monthly recap",
    body="<p>Dear team, This is the report</p>",
    recipient=["sans@example.com", "joe@example.com", "gendhis@example.com"],
    attach=["files/record.xlsx", "files/graph.png"],
)
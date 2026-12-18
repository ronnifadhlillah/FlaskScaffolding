from flask import session,g,redirect,url_for,request
from engine.model import generateHash,randStr
from engine.database import sessionLocal
from datetime import timedelta
from sqlalchemy import text
import functools

def token():
  return generateHash(randStr("webToken"))

def loadCurrentUser():
  token=session.get("token")
  if token is None:
    g.token=None
  else:
    g.token=token

def sessionLifetime(a):
  session.lifetime=True
  a.permanent_session_lifetime=timedelta(minutes=60)

# SESSION MIDDLEWARE
# Login commited
def loginRequired(view):
  @functools.wraps(view)
  def wrapped_view(**kwargs):
    if g.id is None or bool(session.items())==False:
        session.clear()
        return redirect(url_for("auth.login"))
    return view(**kwargs) 
  return wrapped_view

# CHECKING ROLES
# If roles feature is enabled. Check on global configuration
def roles(perm=None):
  def decorator(view):
    @functools.wraps(view)
    def rolesFunction(**kwargs):
      sql=sessionLocal.execute(text(f"""
            SELECT * FROM roles_assign WHERE loginId={g.id}
      """)).fetchall()
      roles=[]
      for r in sql:
        roles.append(r.rolesId)

      if all(i not in roles for i in perm):
        return 'Error 404',404
      return view(**kwargs)
    return rolesFunction
  return decorator

# CHECKING CACHE
# If cache switcher is enabled this middleware auto active.
# def cacheMid(app,cache):
#   @app.before_request
#   def check_cache():
#     if request.method == "GET":
#       cache_key = request.path
#       cached_response = cache.get(cache_key)
        
#       if cached_response is not None:
#         return cached_response
        
#   @app.after_request
#   def store_cache(response):
#     if request.method == "GET" and response.status_code == 200:
#       cache_key = request.path
#       cache.set(cache_key, response, timeout=60)
#     return response

def asDict(row):
  dict = {column: str(getattr(row, column)) for column in row.__table__.c.keys()}
  return dict

def getCookie():
  head=request.cookies.get('name')
  return head

def getUserAgent():
  ua=request.user_agent
  return ua

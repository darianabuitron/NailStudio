import json
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
class ApiClient:
 def __init__(self,base='http://127.0.0.1:5000/api/'):self.base=base
 def call(self,method,table,id=None,data=None):
  url=self.base+table+('/'+str(id) if id is not None else '')
  req=Request(url,data=json.dumps(data).encode() if data is not None else None,headers={'Content-Type':'application/json'},method=method)
  try:
   with urlopen(req,timeout=5) as r:return json.load(r)
  except HTTPError as e:raise ValueError(json.load(e).get('error','Error HTTP')) from e
  except (URLError,TimeoutError) as e:raise ValueError('Inicia el servidor NailStudio primero') from e

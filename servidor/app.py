from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sqlite3,json,os,math
from datetime import datetime,timedelta
P=Path(__file__).resolve().parent
DB=Path(os.environ.get('NAIL_DB',str(P/'nailstudio.db')))
FIELDS={'clientas':'nombre telefono correo','servicios':'nombre precio duracion_min','tecnicas':'nombre especialidad telefono','citas':'id_clienta id_servicio id_tecnica fecha_hora estado','pagos':'id_cita monto metodo_pago','inventario':'nombre existencias unidad'}
FIELDS={k:v.split() for k,v in FIELDS.items()}
SEED=[('Manicure clásico',180,30),('Gelish',250,45),('Uñas acrílicas',450,90),('Uñas polygel',500,90),('Diseño francés',80,15),('Pedicure spa',350,60),('Retiro de acrílico',150,30),('Retoque de uñas',280,60)]
def connect():
 d=sqlite3.connect(DB); d.execute('PRAGMA foreign_keys=ON'); return d
def init():
 fresh=not DB.exists()
 with connect() as d:
  d.executescript((P/'schema.sql').read_text(encoding='utf-8'))
  if fresh:d.executemany('INSERT INTO servicios(nombre,precio,duracion_min) VALUES (?,?,?)',SEED)
def validate(d,t,v,i):
 for k,x in v.items():
  if k.startswith('id_') or k in ('duracion_min','existencias'):
   if type(x)!=int or x<(0 if k=='existencias' else 1):raise ValueError('Entero inválido: '+k)
  elif k in ('precio','monto'):
   if type(x) not in (int,float) or not math.isfinite(x) or x<0:raise ValueError('Importe inválido')
  elif not isinstance(x,str) or not x.strip():raise ValueError('Campo obligatorio: '+k)
 if t=='pagos' and v['metodo_pago'] not in ('Efectivo','Tarjeta','Transferencia'):raise ValueError('Método inválido')
 if t=='citas':
  start=datetime.strptime(v['fecha_hora'],'%Y-%m-%d %H:%M')
  duration=d.execute('SELECT duracion_min FROM servicios WHERE id=?',(v['id_servicio'],)).fetchone()
  if not duration:raise ValueError('Servicio inexistente')
  end=start+timedelta(minutes=duration[0])
  if v['estado'] in ('Pendiente','Confirmada'):
   for date,mins in d.execute("SELECT c.fecha_hora,s.duracion_min FROM citas c JOIN servicios s ON s.id=c.id_servicio WHERE c.id_tecnica=? AND c.id<>? AND c.estado IN ('Pendiente','Confirmada')",(v['id_tecnica'],i or -1)):
    other=datetime.strptime(date,'%Y-%m-%d %H:%M')
    if start<other+timedelta(minutes=mins) and end>other:raise ValueError('Horario ocupado')
 if t=='servicios' and i:
  old=d.execute('SELECT duracion_min FROM servicios WHERE id=?',(i,)).fetchone()
  if old and old[0]!=v['duracion_min'] and d.execute('SELECT 1 FROM citas WHERE id_servicio=? LIMIT 1',(i,)).fetchone():raise ValueError('No cambies la duración de un servicio con citas; crea otro servicio')
class Repository:
 def execute(self,method,t,i,v):
  cols=FIELDS[t]
  with connect() as d:
   if method=='GET':
    return 200,d.execute(f'SELECT id,{",".join(cols)} FROM {t}'+(' WHERE id=?' if i else ' ORDER BY id'),(i,) if i else ()).fetchall()
   d.execute('BEGIN IMMEDIATE')
   if method in ('PUT','DELETE') and not d.execute(f'SELECT 1 FROM {t} WHERE id=?',(i,)).fetchone():return 404,{'error':'Registro inexistente'}
   if method=='DELETE':d.execute(f'DELETE FROM {t} WHERE id=?',(i,));return 200,{'id':i}
   if not isinstance(v,dict) or set(v)!=set(cols):raise ValueError('Campos incorrectos')
   validate(d,t,v,i); vals=[v[c] for c in cols]
   if method=='POST':
    cur=d.execute(f'INSERT INTO {t} ({",".join(cols)}) VALUES ({",".join("?" for c in cols)})',vals);return 201,{'id':cur.lastrowid}
   d.execute(f'UPDATE {t} SET '+','.join(c+'=?' for c in cols)+' WHERE id=?',vals+[i]);return 200,{'id':i}
class Handler(BaseHTTPRequestHandler):
 def dispatch(self):
  try:
   parts=self.path.strip('/').split('/'); method=self.command
   if len(parts) not in (2,3) or parts[0]!='api' or parts[1] not in FIELDS:return self.reply(404,{'error':'Ruta inexistente'})
   i=int(parts[2]) if len(parts)==3 else None
   if (i is not None and i<=0) or (method in ('PUT','DELETE') and i is None) or (method=='POST' and i is not None):raise ValueError('Ruta inválida')
   v=json.loads(self.rfile.read(int(self.headers.get('Content-Length','0')))) if method in ('POST','PUT') else None
   status,data=Repository().execute(method,parts[1],i,v);self.reply(status,data)
  except (ValueError,TypeError,OverflowError,sqlite3.IntegrityError) as e:self.reply(400,{'error':str(e)})
  except sqlite3.Error:self.reply(500,{'error':'Error de base de datos'})
 def reply(self,status,data):
  b=json.dumps(data,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 do_GET=do_POST=do_PUT=do_DELETE=dispatch
if __name__=='__main__':
 init();print('NailStudio API: http://127.0.0.1:5000',flush=True);ThreadingHTTPServer(('127.0.0.1',5000),Handler).serve_forever()

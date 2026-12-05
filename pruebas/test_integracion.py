import unittest,tempfile,sys,threading
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'servidor'),str(ROOT/'cliente')]
import app
from api_client import ApiClient
class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();app.DB=Path(self.tmp.name)/'test.db';app.init();self.server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler);self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.api=ApiClient(f'http://127.0.0.1:{self.server.server_port}/api/')
 def tearDown(self):self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()
 def test_catalogo(self):self.assertEqual(len(self.api.call('GET','servicios')),8)
 def test_crud(self):
  v=dict(nombre='Prueba',telefono='000',correo='test@example.invalid');i=self.api.call('POST','clientas',data=v)['id'];v['nombre']='Cambio';self.api.call('PUT','clientas',i,v);self.assertEqual(self.api.call('GET','clientas',i)[0][1],'Cambio');self.api.call('DELETE','clientas',i);self.assertEqual(self.api.call('GET','clientas'),[])
 def test_traslape(self):
  c=self.api.call('POST','clientas',data=dict(nombre='Prueba',telefono='000',correo='test@example.invalid'))['id'];t=self.api.call('POST','tecnicas',data=dict(nombre='Prueba',especialidad='Gel',telefono='000'))['id'];v=dict(id_clienta=c,id_servicio=1,id_tecnica=t,fecha_hora='2026-12-07 10:00',estado='Confirmada');self.api.call('POST','citas',data=v);v['fecha_hora']='2026-12-07 10:15';self.assertRaisesRegex(ValueError,'Horario ocupado',self.api.call,'POST','citas',data=v)
 def test_fk(self):self.assertRaises(ValueError,self.api.call,'POST','pagos',data=dict(id_cita=999,monto=100,metodo_pago='Efectivo'))
 def test_importe(self):self.assertRaises(ValueError,self.api.call,'POST','servicios',data=dict(nombre='X',precio=-1,duracion_min=30))
 def test_ruta(self):self.assertRaises(ValueError,self.api.call,'GET','inexistente')
if __name__=='__main__':unittest.main(verbosity=2)

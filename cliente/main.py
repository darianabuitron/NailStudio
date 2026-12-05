import sys
from api_client import ApiClient
from pathlib import Path
from PyQt5 import QtWidgets, QtCore, uic
P=Path(__file__).resolve().parent
app=QtWidgets.QApplication(sys.argv)
w=uic.loadUi(str(P/'nailstudio.ui'))
api=ApiClient()
config={
'Servicios':('servicios',['nombre','precio','duracion_min'],['Servicio','Precio (MXN)','Duración']),
'Clientas':('clientas',['nombre','telefono','correo'],['Nombre','Teléfono','Correo']),
'Técnicas':('tecnicas',['nombre','especialidad','telefono'],['Nombre','Especialidad','Teléfono']),
'Citas':('citas',['id_clienta','id_servicio','id_tecnica','fecha_hora','estado'],['Clienta','Servicio','Técnica','Fecha y hora','Estado']),
'Pagos':('pagos',['id_cita','monto','metodo_pago'],['Cita','Monto (MXN)','Método de pago']),
'Inventario':('inventario',['nombre','existencias','unidad'],['Material','Existencias','Unidad'])}
current='Servicios'; raw=[]
refs={'id_clienta':'clientas','id_servicio':'servicios','id_tecnica':'tecnicas','id_cita':'citas'}
def choices(c):
 t=refs[c]
 return [(r[0],r[4] if t=='citas' else r[1]) for r in api.call('GET',t)]
def refresh():
 global raw
 t,cols,labels=config[current]; raw=api.call('GET',t)
 w.section.setText('Catálogo de servicios' if current=='Servicios' else current)
 w.stats.setText(f'{len(raw)} registros'+(' · Precios en MXN' if current=='Servicios' else (' · Total: $'+format(sum(r[2] for r in raw),',.2f') if current=='Pagos' else '')))
 w.tabla.clear(); w.tabla.setColumnCount(len(cols)+1); w.tabla.setHorizontalHeaderLabels(['ID']+labels); w.tabla.setRowCount(len(raw))
 lookups={c:dict(choices(c)) for c in cols if c in refs}
 for i,row in enumerate(raw):
  for j,v in enumerate(row):
   c=cols[j-1] if j else ''
   if c in refs: v=lookups[c].get(v,v)
   elif c in ('precio','monto'): v=f'${v:,.2f}'
   elif c=='duracion_min': v=f'{v} min'
   w.tabla.setItem(i,j,QtWidgets.QTableWidgetItem(str(v)))
 w.tabla.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch); w.tabla.horizontalHeader().setSectionResizeMode(0,QtWidgets.QHeaderView.ResizeToContents); filter_rows()
def filter_rows():
 q=w.buscar.text().casefold()
 for i in range(w.tabla.rowCount()): w.tabla.setRowHidden(i,not any(q in w.tabla.item(i,j).text().casefold() for j in range(w.tabla.columnCount())))
def switch(m):
 global current
 current=m; w.buscar.clear(); refresh()
def edit(update=False):
 t,cols,labels=config[current]; r=w.tabla.currentRow()
 if update and r<0: return
 old=raw[r] if update else None
 d=QtWidgets.QDialog(w); d.setWindowTitle('Editar registro' if update else 'Nuevo registro'); d.setMinimumWidth(360); form=QtWidgets.QFormLayout(d); fields=[]
 for j,c in enumerate(cols):
  v=old[j+1] if old else None
  if c in refs:
   e=QtWidgets.QComboBox()
   for k,n in choices(c): e.addItem(f'{k} · {n}',k)
   if not e.count(): QtWidgets.QMessageBox.information(w,'Faltan datos','Primero registra los datos relacionados.'); return
   if old: e.setCurrentIndex(e.findData(v))
   getter=e.currentData
  elif c in ('estado','metodo_pago'):
   e=QtWidgets.QComboBox(); e.addItems(['Pendiente','Confirmada','Cancelada','Finalizada'] if c=='estado' else ['Efectivo','Tarjeta','Transferencia'])
   if old: e.setCurrentText(str(v))
   getter=e.currentText
  elif c in ('precio','monto','duracion_min','existencias'):
   e=QtWidgets.QDoubleSpinBox() if c in ('precio','monto') else QtWidgets.QSpinBox(); e.setRange(1 if c=='duracion_min' else 0,1000000); e.setValue(v if old else (30 if c=='duracion_min' else 0)); getter=e.value
  elif c=='fecha_hora':
   e=QtWidgets.QDateTimeEdit(QtCore.QDateTime.currentDateTime()); e.setCalendarPopup(True); e.setDisplayFormat('yyyy-MM-dd HH:mm');
   if old: e.setDateTime(QtCore.QDateTime.fromString(v,'yyyy-MM-dd HH:mm'))
   getter=lambda e=e:e.dateTime().toString('yyyy-MM-dd HH:mm')
  else:
   e=QtWidgets.QLineEdit(str(v) if old else ''); getter=lambda e=e:e.text().strip()
  form.addRow(labels[j],e); fields.append(getter)
 b=QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok|QtWidgets.QDialogButtonBox.Cancel); b.button(QtWidgets.QDialogButtonBox.Ok).setText('Guardar'); b.button(QtWidgets.QDialogButtonBox.Cancel).setText('Cancelar'); form.addRow(b); b.accepted.connect(d.accept); b.rejected.connect(d.reject)
 if d.exec_():
  vals=[f() for f in fields]
  try:
   if any(v=='' or v is None for v in vals): raise ValueError('Completa todos los campos')
   api.call('PUT' if update else 'POST',t,old[0] if update else None,dict(zip(cols,vals)))
   refresh()
  except ValueError as e: QtWidgets.QMessageBox.warning(w,'Revisa los datos',str(e))
def remove():
 r=w.tabla.currentRow()
 if r<0:return
 if QtWidgets.QMessageBox.question(w,'Confirmar','¿Eliminar este registro?')!=QtWidgets.QMessageBox.Yes:return
 try: api.call('DELETE',config[current][0],raw[r][0]); refresh()
 except ValueError as e: QtWidgets.QMessageBox.warning(w,'No se puede eliminar',str(e))
for i,m in enumerate(config): getattr(w,'nav'+str(i)).clicked.connect(lambda checked,m=m:switch(m))
w.buscar.textChanged.connect(filter_rows); w.agregar.clicked.connect(lambda:edit()); w.editar.clicked.connect(lambda:edit(True)); w.eliminar.clicked.connect(remove); 
try: refresh()
except ValueError as e: QtWidgets.QMessageBox.critical(w,"Conexión",str(e)); sys.exit(1)
w.show(); sys.exit(app.exec_())

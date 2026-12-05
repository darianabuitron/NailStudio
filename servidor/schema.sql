CREATE TABLE IF NOT EXISTS clientas(id INTEGER PRIMARY KEY,nombre TEXT NOT NULL,telefono TEXT NOT NULL,correo TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS servicios(id INTEGER PRIMARY KEY,nombre TEXT NOT NULL,precio REAL NOT NULL CHECK(typeof(precio) IN ('real','integer') AND precio>=0),duracion_min INTEGER NOT NULL CHECK(typeof(duracion_min)='integer' AND duracion_min>0));
CREATE TABLE IF NOT EXISTS tecnicas(id INTEGER PRIMARY KEY,nombre TEXT NOT NULL,especialidad TEXT NOT NULL,telefono TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS citas(id INTEGER PRIMARY KEY,id_clienta INTEGER NOT NULL REFERENCES clientas(id),id_servicio INTEGER NOT NULL REFERENCES servicios(id),id_tecnica INTEGER NOT NULL REFERENCES tecnicas(id),fecha_hora TEXT NOT NULL,estado TEXT NOT NULL CHECK(estado IN ('Pendiente','Confirmada','Cancelada','Finalizada')));
CREATE TABLE IF NOT EXISTS pagos(id INTEGER PRIMARY KEY,id_cita INTEGER NOT NULL REFERENCES citas(id),monto REAL NOT NULL CHECK(typeof(monto) IN ('real','integer') AND monto>=0),metodo_pago TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS inventario(id INTEGER PRIMARY KEY,nombre TEXT NOT NULL,existencias INTEGER NOT NULL CHECK(existencias>=0),unidad TEXT NOT NULL);

# NailStudio Rosa V3
Aplicación de escritorio PyQt5 con servidor HTTP JSON independiente y SQLite. Uso académico local; no publicar el servidor en Internet. No incluye autenticación ni roles.

## Windows
1. Abrir terminal en esta carpeta: `python -m pip install -r requirements.txt`.
2. Ejecutar `iniciar_servidor.bat` y dejar la ventana abierta.
3. Ejecutar `iniciar_cliente.bat`.
4. Para pruebas automáticas: `python pruebas/test_integracion.py`.

La base se crea en servidor/nailstudio.db con ocho servicios iniciales. Para conservar datos V2, respaldar el archivo anterior y copiarlo a servidor/nailstudio.db antes de iniciar. No subir bases con datos personales a GitHub.

## API
Para cada recurso clientas, servicios, tecnicas, citas, pagos, inventario: GET /api/recurso, POST /api/recurso, PUT /api/recurso/id, DELETE /api/recurso/id. POST y PUT reciben JSON con todos los campos no ID del esquema. GET devuelve filas en el orden del esquema. Respuestas 200/201, 400 para datos inválidos, 404 para rutas o registros inexistentes en edición/borrado. GET por ID inexistente devuelve lista vacía.

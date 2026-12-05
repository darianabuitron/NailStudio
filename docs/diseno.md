# Diseño y normalización
El cliente PyQt5 conserva la interfaz original. ApiClient encapsula HTTP; Handler despacha solicitudes; Repository encapsula persistencia y validate aplica reglas. Se aplica separación de responsabilidades, no MVC completo.

```mermaid
classDiagram
class ApiClient { 
+call(method, table, id, data)
}
class Handler {
+dispatch()
+reply(status, data)
}
class Repository {
+execute(method, table, id, data)
}
ApiClient ..> Handler : HTTP JSON
Handler --> Repository
```

```mermaid
erDiagram
CLIENTAS ||--o{ CITAS : reserva
SERVICIOS ||--o{ CITAS : incluye
TECNICAS ||--o{ CITAS : atiende
CITAS ||--o{ PAGOS : recibe
```
Inventario es independiente. Cada tabla tiene id como clave primaria; atributos atómicos bajo el supuesto de una especialidad por técnica; no se identifican dependencias parciales ni transitivas bajo esas reglas. Si especialidad admite varios valores, separar catálogo y relación N:M. Si se requiere precio histórico, modelar el precio pactado por cita. Las restricciones de integridad no son por sí mismas normalización. El servidor valida importes, referencias, métodos de pago y traslapes de citas activas mediante transacción. No se ha validado la totalidad de reglas con un cliente real.

## Paquetes
cliente: main.py (vista y eventos), api_client.py (transporte), nailstudio.ui. servidor: app.py (control HTTP, repositorio, validación), schema.sql. pruebas: integración HTTP.

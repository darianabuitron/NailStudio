# Modelo relacional de NailStudio

Fuente: página 10 del reporte. Diseño propuesto; contrastar nombres y campos con schema.sql antes de modificar la aplicación.

| Tabla | Campos principales |
|---|---|
| usuarios | id_usuario PK, nombre, correo UNIQUE, password_hash, rol |
| clientas | id_clienta PK, nombre, telefono, correo |
| tecnicas | id_tecnica PK, nombre, activo |
| servicios | id_servicio PK, nombre, duracion_min, precio, activo |
| citas | id_cita PK, id_clienta FK, id_tecnica FK, id_servicio FK, inicio, fin, estado |
| pagos | id_pago PK, id_cita FK, monto, metodo, fecha_pago |

```mermaid
erDiagram
 CLIENTAS ||--o{ CITAS : reserva
 TECNICAS ||--o{ CITAS : atiende
 SERVICIOS ||--o{ CITAS : incluye
 CITAS ||--o{ PAGOS : recibe
```

Una cita activa entra en conflicto si corresponde a la misma técnica y su inicio es anterior al fin existente y su fin posterior al inicio existente. Revisar integridad referencial y validación de horarios en SQLite. El reporte original propone MySQL; no sustituir el esquema existente sin comprobar compatibilidad.

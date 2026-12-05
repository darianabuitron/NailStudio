# Requisitos de NailStudio

Borrador basado en la página 6 del reporte. Validar contra la aplicación de escritorio Python/Qt/SQLite.

| ID | Requisito funcional |
|---|---|
| RF01 | Iniciar sesión y restringir funciones por rol. |
| RF02 | Registrar, consultar y editar clientas. |
| RF03 | Administrar servicios, precio y duración. |
| RF04 | Registrar técnicas y horarios. |
| RF05 | Crear citas con fecha, hora, servicio, clienta y técnica. |
| RF06 | Detectar traslapes de citas activas. |
| RF07 | Reprogramar, cancelar y finalizar citas. |
| RF08 | Registrar pagos asociados a citas finalizadas. |
| RF09 | Consultar agenda por día y técnica. |
| RF10 | Consultar ingresos por rango de fechas. |

## Requisitos no funcionales

- RNF01: interfaz legible; el alcance móvil del reporte requiere revisión.
- RNF02: almacenar contraseñas mediante hash seguro, si se implementa autenticación.
- RNF03: validar datos en la lógica de aplicación (adaptación del requisito de servidor).
- RNF04: impedir horarios inválidos o traslapados.
- RNF05: documentar instalación y respaldo de SQLite (el reporte original indica MySQL).
- RNF06: consultas habituales en menos de tres segundos en pruebas locales.

Estado de implementación: por verificar; esta lista no certifica funciones terminadas.

# Inventario P01 y mapa de extracción

## Alcance inspeccionado

Se inspeccionó el repositorio donante `Prisma365 - Integración GLPI` sin
modificarlo. El donante contiene 182 módulos Python y 61 pruebas relacionadas
con integraciones, servicios, workers y UI.

| Área | Componentes representativos | Decisión | Motivo |
|---|---|---|---|
| Configuración | `config/app_settings.py`, `config/secure_config.py` | ADAPTAR | Sustituir configuración global por configuración por tenant y secretos gestionados. |
| Identidad y Graph | `auth/*`, `graph/*` | EXTRAER | Conservar contratos de identidad, rehacer validación de issuer, audience, tenant y autorización backend. |
| GLPI | `glpi/client.py`, `glpi/asset_service.py` | ADAPTAR | Aislar credenciales, límites de tasa, auditoría y errores por tenant. |
| Alexia | `alexia/client.py`, `alexia/integration_service.py` | ADAPTAR | Requiere contrato de integración, timeouts, reintentos y secretos por tenant. |
| Repositorios | `database/repositories/*` | EXTRAER | Reutilizar comportamiento de dominio tras introducir `TenantContext` y filtros obligatorios. |
| Workers | `ui/workers/*`, `services/task_runner.py` | ADAPTAR | No reutilizar estado global ni `sleep` bloqueante; usar cola y cancelación explícitas. |
| Notificaciones | `notifications/smtp_service.py`, `teams_webhook_service.py` | ADAPTAR | Separar proveedor, credenciales y auditoría; no registrar contenido sensible. |
| Exchange | `exchange/exchange_client.py` | ADAPTAR | Requiere credenciales por tenant, scopes mínimos y límites de concurrencia. |
| Firma Wacom | `drivers/firma/wacom_adapter.py`, `services/wacom_signature_service.py` | SUSTITUIR | El dispositivo local no es una dependencia válida del backend SaaS; definir proveedor/agente seguro. |
| NFC | `visits/nfc.py`, `visits/card_service.py` | SUSTITUIR | La lectura local debe aislarse en un agente o integración con autorización verificable. |
| PDF | `utils/pdf_return_generator.py`, `services/report_export_service.py` | EXTRAER | Reutilizar reglas de presentación sin confiar en rutas locales ni datos no autorizados. |
| UI PySide6 | `ui/*` | SUSTITUIR | El SaaS necesita una interfaz web; solo se conservarán contratos de dominio y validaciones. |
| Licencias | `license_manager/*`, `Generador de licencias/*` | EXCLUIR | No portar lógica de licencia durante el alcance actual; su desactivación local no define autorización SaaS. |
| Gates | `tools/gates/*` de ProyectoSaaS | REUTILIZAR | Es infraestructura nueva del SaaS y debe seguir siendo la única fuente de validación de fases. |

## Hallazgos técnicos

- Hay clientes de integración y repositorios que deben revisarse antes de
  reutilizarse; no se ha supuesto que sus validaciones de UI sean controles de
  backend.
- Los workers y servicios deben auditarse para eliminar esperas bloqueantes,
  estado global y concurrencia no delimitada.
- Las credenciales y dominios configurables deben salir de módulos globales y
  pasar a un proveedor seguro por tenant.
- No se ha encontrado código equivalente implementado en ProyectoSaaS; por
  tanto, no existe duplicación funcional pendiente en el destino.

## Contrato mínimo propuesto

Toda operación de dominio deberá recibir un `TenantContext` construido a
partir de identidad validada en backend, con `tenant_id`, `actor_id`, scopes y
correlation id. Los repositorios no aceptarán un tenant libremente enviado por
la interfaz y las integraciones registrarán auditoría sin secretos.

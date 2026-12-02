# Mapa de reutilización: Prisma365 → ProyectoSaaS

## Alcance de P00

No se ha copiado código de Prisma365. `ProyectoSaaS` comienza como un directorio vacío separado; el repositorio donante se mantiene sin modificaciones. Por tanto, en esta fase no hay duplicados de servicios, workers, repositorios o validadores.

| Capacidad donante | Referencia en Prisma365 | Decisión P00 | Condición antes de reutilizar |
|---|---|---|---|
| Configuración de aplicación | `config/app_settings.py`, `config/` | No portar aún | Reemplazar secretos/configuración local por configuración segura y por tenant |
| Clientes y repositorios de datos | `database/`, `service_factory.py` | No portar aún | Definir proveedor SaaS, límites de tenant y pruebas de autorización backend |
| Tareas en segundo plano | `services/task_runner.py`, workers en `main.py` | Candidato, no reutilizado | El contexto de tenant/actor debe ser explícito y seguro para concurrencia |
| Autenticación Microsoft 365 | `auth/`, `graph/` | Candidato, no reutilizado | Validar issuer, audience, membresía, rotación y modelo de identidad multi-tenant |
| Integración GLPI/Alexia | `glpi/`, `alexia/` | Candidato, no reutilizado | Aislar credenciales por tenant, autorización, auditoría y límites de tasa |
| Gates | No se encontró `tools/gates/verify_gate.py` en el donante | Implementación nueva en ProyectoSaaS | Probar hashes, commit/rama, evidencias y atestación firmada |
| UI PySide6 | `ui/` | Fuera de alcance de P00 | Decidir arquitectura frontend SaaS antes de portar pantallas |

## Regla de actualización

Cada reutilización futura debe indicar símbolo/archivo origen, destino, cambios de aislamiento y evidencia de pruebas. Si se implementa una capacidad equivalente, se debe extender el componente elegido o documentar una excepción ADR antes de crear otro.

## Auditoría P01

El inventario detallado y la clasificación REUTILIZAR/EXTRAER/ADAPTAR/SUSTITUIR
están en `docs/gates/P01/inventory.md`. La decisión arquitectónica y sus
consecuencias están en `docs/adr/0002-extraction-boundaries.md`. La excepción
de P00 permite documentar candidatos, pero no autoriza copiar código ni cerrar
ningún riesgo de tenant, autorización o integración.

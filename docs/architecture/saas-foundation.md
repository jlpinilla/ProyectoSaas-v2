# Fundamentos de arquitectura SaaS

## Estado

Documento inicial P00. Las decisiones operativas son hipótesis reversibles hasta que P01 valide proveedor de identidad, almacenamiento, despliegue y requisitos regulatorios. No hay integración externa validada ni datos de clientes.

## Límites de confianza obligatorios

1. El backend valida identidad, issuer, audience, expiración y membresía vigente del tenant.
2. El `tenant_id` efectivo proviene del contexto autenticado del servidor. Un identificador enviado por el navegador es una selección que debe autorizarse, nunca una autoridad.
3. Cada lectura, escritura, tarea en background, exportación y descarga aplica autorización y filtro de tenant en el servidor.
4. Las relaciones entre entidades también quedan limitadas al mismo tenant. Las claves y restricciones deben impedir asociaciones cruzadas.
5. Las tareas asíncronas capturan tenant, actor y permisos mínimos explícitamente; no heredan estado global mutable.
6. Las pruebas incluyen dos tenants aislados y verifican rechazo de acceso cruzado, incluyendo búsquedas, errores y exportaciones.

## Hipótesis iniciales

- Empezar como monolito modular con límites de dominio, despliegue reproducible y separación de adaptadores externos. No introducir microservicios sin evidencia de escala o autonomía de equipos.
- Diseñar acceso a datos con `tenant_id` explícito y políticas de aislamiento verificables. La selección de proveedor y el uso de Row-Level Security requieren ADR antes de implementar persistencia.
- Mantener secretos fuera de configuración versionada y usar un gestor de secretos del entorno de despliegue.
- Registrar actor, tenant, acción, recurso y resultado para operaciones sensibles; minimizar payloads y excluir tokens/secrets.
- Definir ciclo de vida de datos por tenant: retención, exportación, borrado verificable, backups y proceso de recuperación antes de producción.

## Criterios para portar código desde Prisma365

- Revisar dependencias y estado de mantenimiento.
- Identificar efectos globales, credenciales, permisos y supuestos de un único tenant.
- Aislar el acceso a datos detrás de puertos/repositorios y probar aislamiento negativo.
- No portar una implementación solo porque ya existe en el proyecto donante.
- Registrar fuente, destino, decisión y pruebas en `docs/reuse-map.md`.

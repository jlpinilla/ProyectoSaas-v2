# ADR 0002: límites de extracción del donante

- **Estado:** propuesta para P01
- **Fecha:** 2026-12-02
- **Decisores:** equipo de ProyectoSaaS

## Contexto

Prisma365 es una aplicación de escritorio con integraciones Graph, GLPI,
Alexia, Exchange, SMTP, firma local, NFC, PDF y repositorios. ProyectoSaaS
debe evolucionar a un servicio multi-tenant sin copiar automáticamente
clientes globales, UI local ni secretos.

## Decisión

Extraer primero contratos de dominio e interfaces de integración. Cada
implementación deberá depender de un `TenantContext` validado en backend,
políticas de autorización, auditoría y límites de tiempo/concurrencia. Los
adaptadores de hardware local y la UI PySide6 no se portarán directamente.
La lógica de licencia del donante queda fuera del alcance de extracción.

## Consecuencias

- Se conserva la lógica de negocio solo cuando pueda probarse con aislamiento
  de tenant y sin dependencias globales.
- Se necesitarán adaptadores nuevos para hardware y una interfaz web.
- La migración será incremental y cada módulo tendrá pruebas de
  caracterización antes de cambiar su implementación.
- P00 sigue siendo un prerrequisito operativo para declarar una fase cerrada,
  aunque la excepción permita iniciar el análisis.

# ADR 0001: Monolito modular y frontera de tenant

- Estado: Aceptado como hipótesis inicial para P00
- Fecha: 2026-12-02
- Decisores: equipo del proyecto

## Contexto

ProyectoSaaS parte sin aplicación ni integración de despliegue. Necesita una base que permita definir y probar aislamiento SaaS antes de portar funcionalidades de Prisma365.

## Decisión

Comenzar con un monolito modular, interfaces explícitas de dominio e infraestructura, y contexto de tenant validado por backend en cada operación. Ninguna petición será autorizada basándose únicamente en un `tenant_id` recibido del cliente. El proveedor de persistencia, identidad y política RLS queda pendiente de un ADR basado en requisitos y proveedor elegido.

## Consecuencias

- Menos complejidad operativa inicial que microservicios.
- Las pruebas de autorización y aislamiento entre tenants son requisitos de cada módulo.
- Los adaptadores externos no contienen reglas de negocio ni secretos hardcodeados.
- Antes de producción deben decidirse proveedor, RLS o estrategia equivalente, observabilidad, retención y recuperación.

## Alternativas consideradas

- Microservicios desde el primer despliegue: rechazados por complejidad sin evidencia que los justifique.
- Un único tenant implícito por proceso: rechazado porque facilita filtraciones al añadir cuentas compartidas.
- Confiar en un identificador de tenant del cliente: rechazado por no ser una fuente de autorización confiable.

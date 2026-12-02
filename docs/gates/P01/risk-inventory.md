# Inventario de riesgos P01

| ID | Riesgo | Severidad | Tratamiento requerido | Estado |
|---|---|---:|---|---|
| P01-R01 | Aislamiento insuficiente entre tenants al portar repositorios | CRÍTICA | `TenantContext` obligatorio, filtros backend y pruebas positivas/negativas | Abierto |
| P01-R02 | Secretos o dominios fijos en clientes Graph, GLPI, SMTP y Alexia | ALTA | Secret manager por tenant, configuración validada y redacción de logs | Abierto |
| P01-R03 | Autorización solo en UI | ALTA | Políticas backend y scopes mínimos antes de exponer endpoints | Abierto |
| P01-R04 | Workers con `sleep` o estado global | MEDIA | Cola cancelable, timeouts, backoff y límites de concurrencia | Abierto |
| P01-R05 | Dependencia de Wacom/NFC local en el backend | ALTA | Agente aislado o proveedor de integración con autenticación mutua | Abierto |
| P01-R06 | Exportaciones PDF con datos no autorizados | ALTA | Revalidar tenant, actor y permisos en cada exportación; auditoría | Abierto |
| P01-R07 | Protección de rama y atestación CI de P00 ausentes | ALTA | Resolver P00; la excepción no lo marca como satisfecho | Bloqueante heredado |

No se han inventado resultados de escaneos ni credenciales. Estos riesgos
requieren caracterización y validación automatizada al implementar cada
contrato.

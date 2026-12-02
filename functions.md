# Catálogo de funciones y capacidades

## P00 — Infraestructura de calidad

| Capacidad | Implementación | Entradas y salidas | Seguridad / límites |
|---|---|---|---|
| Verificar fase | `tools/gates/verify_gate.py` | Fase → PASS o lista de bloqueos | Comprueba rama/commit actuales, hashes, deuda y atestación GitHub |
| Crear manifiesto CI | `tools/gates/create_manifest.py` | Fase, estado y rutas de evidencia → JSON con hashes | No genera PASS por sí mismo ni crea evidencia ausente |
| Validar docstrings | `tools/gates/check_docstrings.py` | Paquetes `app`, `tools` y `tests` → informe JSON | Heurística lingüística; requiere revisión humana para falsos positivos |
| Detectar duplicados | `tools/gates/check_reuse.py` | Paquetes `app` y `tools` → informe JSON | Revisa implementaciones exactas repetidas y nombres de workers |
| Revisar protección | `tools/gates/check_branch_protection.py` | Exportación JSON de GitHub → controles cumplidos o bloqueos | Requiere respuesta real del repositorio y rama protegidos |
| Revisar seguridad automatizada | Workflow `phase-gates / security-review` | Código y dependencias → informes Bandit, Gitleaks y pip-audit | Check requerido para fusionar; además exige aprobación PR |

No hay endpoints, UI, persistencia de clientes ni integraciones externas implementadas en P00.

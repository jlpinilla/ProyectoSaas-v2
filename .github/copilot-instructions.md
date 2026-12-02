# Instrucciones permanentes de Copilot para ProyectoSaaS

Aplica en todas las sesiones las reglas completas de [instructions.md](../instructions.md). Para cualquier cambio, abre con PRECHECK y respeta R0, R1 y R2.

## Seguridad, privacidad y aislamiento

- Trata cada tenant como una frontera de seguridad. Deriva el tenant desde identidad y membresía validadas en servidor; rechaza identificadores de tenant enviados por el cliente salvo que se autoricen contra esa membresía.
- Aplica autorización backend en cada lectura, escritura, tarea asíncrona, exportación y endpoint. Ocultar controles en frontend no es autorización.
- Usa mínimo privilegio, validación de entradas, consultas parametrizadas, auditoría y manejo explícito de errores.
- Protege secretos con mecanismos de entorno/secret manager; nunca los muestres, copies a fixtures ni registres tokens o datos personales innecesarios.
- Añade pruebas que demuestren que un tenant no puede leer, modificar, exportar ni inferir recursos de otro tenant.
- Documenta retención, borrado, exportación, soporte y cualquier integración no validada. Sin aprobación o credenciales reales, limita las pruebas a mocks y deja el gate bloqueado.

## Reutilización y arquitectura

- Inspecciona primero `docs/reuse-map.md` y el código existente. Reutiliza workers, validadores, repositorios, servicios y patrones compatibles; no crees equivalentes paralelos.
- Antes de portar lógica desde Prisma365, contrasta sus dependencias, límites de confianza, aislamiento multi-tenant y deuda conocida. El código donante es referencia, no prueba de aptitud SaaS.
- Mantén límites explícitos entre interfaz, aplicación, dominio e infraestructura. No acoples reglas de negocio al framework web.
- Registra decisiones arquitectónicas con ADR y actualiza `functions.md` al cambiar capacidades.

## Idioma y calidad

- Escribe en español los docstrings/TSDoc de cada función nueva o modificada.
- Añade comentarios en español solo para lógica no evidente, especialmente seguridad, aislamiento, concurrencia, errores y efectos secundarios.
- Añade pruebas para el comportamiento y los límites de seguridad modificados. No inventes resultados ni declares integración real validada a partir de mocks.
- Actualiza OpenAPI para cambios de API y documenta contratos, permisos, errores y datos sensibles.

## Gates y cierre

- Para fases posteriores, ejecuta `python tools/gates/verify_gate.py --phase <FASE_PREVIA> --strict --require-ci-attestation` antes de editar.
- Si el gate no confirma commit y rama actuales con atestación CI verificable, detente en BLOCKED.
- Para cerrar, actualiza manifiesto, deuda y evidencias; ejecuta controles; exige PASS de CI firmado. No inicies la fase siguiente si falta un criterio.

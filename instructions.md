# Instrucciones de trabajo de ProyectoSaaS

Estas reglas se aplican a todas las sesiones, prompts y fases de este proyecto.

## R0. PRECHECK COMÚN

Antes de modificar cualquier archivo de una fase posterior, ejecutar:

```powershell
python tools/gates/verify_gate.py --phase <FASE_PREVIA> --strict --require-ci-attestation
```

- Verificar que el PASS, la atestación y la evidencia corresponden al commit y rama actuales.
- Si falla o falta evidencia CI válida, marcar la fase como **BLOCKED**, no modificar archivos ni adelantar trabajo e informar los bloqueos.
- En P00 no hay fase previa: inspeccionar el repositorio y no presuponer que CI está operativo.

## R1. REGLAS INNEGOCIABLES

1. No hacer preguntas; decidir autónomamente cuestiones operativas reversibles y documentar las hipótesis.
2. No avanzar al prompt o fase siguiente. Resolver la deuda técnica de la fase actual antes de cerrarla.
3. Inspeccionar y reutilizar workers, funciones, servicios, repositorios y validadores existentes. No duplicar; mantener `docs/reuse-map.md`.
4. Todo código nuevo o modificado debe incluir docstrings/TSDoc en español por función y comentarios en español para bloques no evidentes, incluidos errores, seguridad y concurrencia cuando aplique.
5. No cambiar estilos globales ni código ajeno al alcance. No inventar permisos, credenciales, pruebas, resultados ni aprobaciones.
6. Seguridad por defecto: tenant validado desde contexto confiable, autorización backend, mínimo privilegio, secretos protegidos, auditoría y protección de datos.
7. Actualizar `functions.md`, OpenAPI si cambia la API, `docs/reuse-map.md`, pruebas y evidencias de la fase.
8. Sin credenciales o aprobaciones externas, usar mocks solo para pruebas locales, declarar la integración no validada y dejar BLOCKED el gate correspondiente.
9. Un PASS escrito por Copilot no basta: exigir validación automática de CI y commit exacto.

### Seguridad y privacidad SaaS

- Toda consulta y mutación de datos debe estar limitada al tenant autenticado en backend. Nunca confiar en un `tenant_id` proporcionado libremente por el cliente.
- Probar aislamiento positivo y negativo entre tenants; no registrar secretos, tokens ni datos personales innecesarios.
- Aplicar autorización en el servidor, mínimo privilegio y auditoría de operaciones sensibles.
- No guardar secretos en el repositorio, archivos de ejemplo reales, fixtures ni logs.
- Revisar retención, exportación, eliminación y acceso de soporte antes de habilitar datos reales.

## R2. CIERRE COMÚN

Como última acción de cada fase:

- Ejecutar linters, tipos, pruebas, escaneos y verificaciones aplicables.
- Generar `docs/gates/PXX/manifest.json`, `technical-debt.json` y evidencias sin falsear hashes, resultados ni atestaciones.
- Solicitar validación de CI para PXX. Si falta cualquier criterio, dejar BLOCKED y no iniciar la fase siguiente.

## Formato de cada prompt

PRECHECK (una línea) · OBJETIVO · ALCANCE DE IMPLEMENTACIÓN · VALIDACIÓN Y DEFINITION OF DONE · ENTREGABLES · REGLAS (remisión a R1) · CIERRE (remisión a R2).

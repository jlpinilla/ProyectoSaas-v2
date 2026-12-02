## Fase y precheck

- Fase:
- Commit/branch de la fase previa verificados con `verify_gate.py`:
- Evidencia CI asociada:

## Alcance

- Resumen del cambio:
- Funciones documentadas en español y `functions.md` actualizado:
- Mapa de reutilización actualizado:

## Revisión de seguridad y privacidad

- [ ] Tenant derivado de identidad/membresía validada en backend; no se confía en un tenant enviado por cliente.
- [ ] Autorización backend, mínimo privilegio y pruebas negativas entre tenants revisadas.
- [ ] No se han añadido secretos ni datos personales innecesarios a código, pruebas o logs.
- [ ] Auditoría, errores, tareas asíncronas y exportaciones revisados según aplique.
- [ ] Integraciones externas y aprobaciones declaradas como no validadas cuando corresponda.
- [ ] El check `phase-gates / security-review` pasó y un revisor aprobó el cambio.

## Validación

- [ ] Pytest, Ruff y mypy pasaron.
- [ ] Escaneo de secretos y dependencias pasó.
- [ ] Evidencia y deuda técnica de la fase están actualizadas.
- [ ] OpenAPI actualizado si cambió una API.

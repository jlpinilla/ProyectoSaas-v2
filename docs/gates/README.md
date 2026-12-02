# Motor de gates por fase

## Verificación previa

En un checkout nuevo, prepara primero el entorno de herramientas con `python -m pip install -e ".[dev]"`.

Tras finalizar una fase y antes de editar la siguiente, descargar el artefacto de gate de la ejecución CI de la misma rama y commit. Colocar `manifest.json`, `technical-debt.json` y `ci-attestation.json` de ese artefacto en `docs/gates/PXX/` y ejecutar:

```powershell
python tools/gates/verify_gate.py --phase PXX --strict --require-ci-attestation
```

La verificación comprueba hashes de evidencias, estado PASS, rama y commit del checkout, ausencia de deuda bloqueante, vínculo entre manifiesto y atestación, y firma de procedencia mediante GitHub CLI. Un JSON copiado o editado no sustituye la atestación criptográfica.

Los manifiestos PASS se generan dentro del workflow y se publican como artefacto CI, no se versionan como PASS en el commit que están certificando: incluir el hash del propio commit en un archivo del mismo commit causaría una referencia circular.

## Protección de rama requerida

En GitHub, para la rama protegida:

1. Exigir pull request; bloquear pushes directos y borrado.
2. Exigir al menos una aprobación independiente y resolver conversaciones.
3. Exigir checks de `phase-gates / security-review`, `phase-gates / validate` y `phase-gates / attested-gate`.
4. Exigir rama actualizada antes de fusionar.
5. Deshabilitar force-push y bypass de administradores.
6. Activar secret scanning, push protection y Dependabot alerts/security updates.
7. Dar al `GITHUB_TOKEN` solo `contents: read`, `id-token: write` y `attestations: write` en el job que firma.

Exportar la configuración real con `gh api repos/OWNER/REPO/branches/BRANCH/protection` y añadir los campos de identificación (`status: VERIFIED`, `repository`, `branch`, `exported_at_utc`) junto con la respuesta original bajo `protection` en `docs/gates/P00/evidence/branch-protection.json`. El comprobador no considera documentación de ajustes como prueba de que GitHub los aplica.

## Bootstrap del repositorio

`ProyectoSaaS` utiliza el remoto privado `jlpinilla/ProyectoSaaS`; el repositorio Prisma365 de referencia no se reutiliza como destino. Tras publicar esta infraestructura, aplicar protección y obtener una ejecución satisfactoria, descargar el artefacto CI y repetir el precheck. No aceptar un PASS local como sustituto de CI.

# Diseño de evidencia de gates

- El manifiesto declara fase, resultado, commit, rama y hashes SHA-256 de evidencias.
- El manifiesto de PASS se genera dentro de CI; no se guarda en Git para evitar auto-referenciar el hash del commit que lo contiene.
- `ci-attestation.json` incorpora el hash del manifiesto, el commit, la rama y el identificador de ejecución.
- GitHub Artifact Attestations firma el archivo de evidencia CI. El precheck exige `gh attestation verify` con el workflow emisor esperado.
- El validador rechaza rutas fuera del repositorio, evidencia ausente o alterada, PASS de otro commit/rama y deuda bloqueante abierta.
- Los informes locales solo prueban el código de validación; nunca equivalen a evidencia de CI.
- Bandit bloquea hallazgos de severidad y confianza media o alta. En P00, los avisos bajos sobre llamadas `subprocess` con argumentos fijos y sin shell se conservan como hallazgos informativos revisables, no se silencian como falsos positivos.

## Limitación conocida

La prueba real de protección de rama necesita una respuesta autenticada de GitHub. El remoto privado ya existe, pero aún no se ha aplicado ni exportado la configuración de protección; por ello ese control sigue bloqueante y no se simula.

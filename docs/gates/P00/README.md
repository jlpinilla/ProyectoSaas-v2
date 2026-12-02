# Evidencia y estado de P00

## Estado actual: BLOCKED

El repositorio privado `jlpinilla/ProyectoSaaS` ya existe con rama predeterminada `main`. El contenido inicial aún debe publicarse; tampoco existe evidencia de CI firmada ni protección de rama aplicada. No se inventan ni simulan estas condiciones.

El manifiesto versionado `manifest.json` es un marcador BLOCKED. El PASS real se genera exclusivamente dentro de CI, se firma con GitHub Artifact Attestations y se publica como artefacto `P00-gate-pass`.

## Evidencia necesaria para cerrar P00

1. Publicar la infraestructura inicial en el repositorio privado y habilitar el workflow `phase-gates`.
2. Configurar la protección de `main` tal como indica `docs/gates/README.md`, incluyendo los checks de security-review, validate y attested-gate.
3. Exportar la respuesta real de branch protection a `evidence/branch-protection.json` con `status: VERIFIED`, datos de repositorio/rama y respuesta original de GitHub. Validarla con `python tools/gates/check_branch_protection.py --input docs/gates/P00/evidence/branch-protection.json --repository jlpinilla/ProyectoSaaS --branch main`.
4. Resolver los bloqueos declarados en `technical-debt.json`, completar la ejecución CI y descargar `P00-gate-pass`.
5. Verificar el artefacto contra el mismo commit y rama con `python tools/gates/verify_gate.py --phase P00 --strict --require-ci-attestation`.

El estado seguirá BLOCKED mientras falte cualquier elemento.

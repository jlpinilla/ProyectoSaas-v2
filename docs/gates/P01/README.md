# Gate P01: auditoría y plan de extracción

## Estado

**INICIADA CON EXCEPCIÓN EXPLÍCITA; NO PASS.**

P00 continúa `BLOCKED` por la ausencia de protección efectiva de `main` y de
atestación CI. La autorización se conserva en
`docs/gates/P00/evidence/phase-exception.json` y solo permite el trabajo
documental y de caracterización de P01.

## Entregables

- `inventory.md`: inventario del donante, decisiones de reutilización y riesgos.
- `risk-inventory.md`: riesgos de seguridad, rendimiento y operación.
- `adr/0002-extraction-boundaries.md`: límites de extracción SaaS.
- `manifest.json` y `technical-debt.json`: estado verificable de P01.

No se ha copiado código del donante. Las pruebas de caracterización de lógica
heredada quedan pendientes hasta seleccionar el primer módulo candidato y
definir su contrato de tenant.

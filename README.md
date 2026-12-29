# Agentes Pedagógicos con el Marco CRETA+R

[![Esquema JSON](https://img.shields.io/badge/Esquema_JSON-7_Agentes_OK-059669.svg)](schema/agente.schema.json)
[![Licencia: MIT](https://img.shields.io/badge/Licencia-MIT-059669.svg)](LICENSE)

Colección validada de **7 plantillas listas para usar**, constructor web offline ([`builder.html`](builder.html)), esquema JSON formal y compilador CLI para asistentes de IA bajo el principio **humano en el bucle (UNESCO)** — basada en [*Didáctica con Viveza Criolla*](https://andialuis.com/libro).

**Probar constructor en vivo (sin instalar nada):** https://andialuis.github.io/cretar-agentes-docentes/

![Vista del constructor offline de agentes CRETA+R](docs/preview.png)

## ¿Qué incluye esta versión (v1.1)?

- **`plantillas/` (`.md` + `.json`):**
  1. `01-tutor-socratico-sin-respuestas` — Pistas graduales con prohibición de dar respuestas finales (Bastani et al., 2025).
  2. `02-copiloto-dua-plan-b-sin-enchufe` — Tres puertas DUA con respaldo offline sin electricidad ni wifi.
  3. `03-revisor-consignas-y-ambiguedades` — Auditoría de consignas antes de imprimir con ejemplos ancla.
  4. `04-rubrica-punto-unico` — Evaluación formativa separada de conducta con retroalimentación «Esto ya está / casi está / aún no está».
  5. `05-auditor-autopsia-ia-y-acullico` — Preguntas de defensa oral y trazabilidad de fuentes (sin detectores punitivos).
  6. `06-planificador-clase-en-cancha-inclinada` — Secuencia de clase en 5 momentos con Peaje de entrada.
  7. `07-adaptador-casos-cuatro-filtros` — Casos escolares anonimizados bajo Protocolo de Cuatro Filtros.
- **`builder.html`:** Interfaz 100 % offline en 1 archivo para personalizar grado, país, tema y conectividad y copiar o descargar el prompt listo.
- **`schema/agente.schema.json` + `scripts/validar_y_compilar.py`:** Valida estructura, paridad Markdown/JSON, sincronización de `builder.html` y compila `dist/CRETA_R_Pack_Completo.txt`.

## Cómo agregar tu propia plantilla CRETA+R

1. Duplica un par `plantillas/0X-<slug>.json` y `plantillas/0X-<slug>.md` y ajusta `slug`, `titulo` y los 6 bloques (`C`, `R`, `E`, `T`, `A`, `R_plus`).
2. Sincroniza el constructor web y recompila el paquete completo:
   ```bash
   python scripts/validar_y_compilar.py --sync-builder --build-pack
   ```
3. Verifica integridad con las pruebas unitarias:
   ```bash
   python -m unittest discover -s tests -v
   ```

## Verificación y uso CLI en local

```bash
python -m unittest discover -s tests -v
python scripts/validar_y_compilar.py --check --build-pack
python scripts/validar_y_compilar.py --export 01-tutor-socratico-sin-respuestas
```

## Recursos relacionados
- Ensayo: [*Agentes de IA en educación*](https://andialuis.com/agentes-ia-en-educacion)
- Laboratorio interactivo: [andialuis.com/laboratorio](https://andialuis.com/laboratorio)

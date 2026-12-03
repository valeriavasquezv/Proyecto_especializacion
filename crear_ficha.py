import os

RUTA = "docs/ficha_diseno_funcional.md"

ESQUELETO = """# Ficha de Diseño Funcional

## 1. Problema de negocio
[COMPLETAR]

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
[COMPLETAR]

### Requerimientos no funcionales
[COMPLETAR]

### Alcance
Imprescindible: [COMPLETAR]
Deseable: [COMPLETAR]
Fuera de alcance: [COMPLETAR]

## 3. Arquitectura de la solución
[COMPLETAR]

## 4. Criterios de aceptación
[PENDIENTE: se completa en el Bloque 34]

## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]
"""

if os.path.exists(RUTA):
    raise SystemExit(
        f"{RUTA} ya existe: no se sobrescribe para no perder tu trabajo."
    )

os.makedirs("docs", exist_ok=True)

with open(RUTA, "w", encoding="utf-8") as archivo:
    archivo.write(ESQUELETO)

print("Ficha creada en", RUTA)
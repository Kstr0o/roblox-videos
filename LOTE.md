# Lote semanal de 4NQ1n Games (lo hace la sesión de guiones del martes)

El miércoles a las 06:00 de Madrid, `.github/workflows/lote.yml` renderiza y programa en YouTube todo lo que esté en
`cola.json` con `"estado": "listo"`. El martes, en la misma sesión que escribe los guiones de shorts-auto, se prepara
lo de este canal:

1. **Cuántos:** 7 historias por semana (1 al día). A partir del 22/12, si la nota de calidad se mantiene, 14 (2 al día:
   `"por_dia": 2` en `cola.json`).
2. **Cómo:** seguir `skill/SKILL.md` de la fase 1 a la 5 sin pararse en las aprobaciones (el dueño da un solo OK
   semanal al lote). Antes de nada leer `lab/lessons.md`. Reglas fijas del dueño:
   - Historias en inglés, para mayores de 13 (misterio, poderes, giro final), nada infantil: el canal no es "hecho para niños".
   - La voz NO se graba ni se usa la de la skill: la pone el lote con `scripts/voz_propia.py` (Qwen3-TTS, tono en `meta.json`, por defecto `energia`).
   - Nunca nombrar ni promocionar juegos de Roblox salvo que el dueño lo pida (más adelante: juegos de Kstro1456).
   - No usar la palabra "Roblox" en títulos ni descripciones (marca ajena): son "blocky stories".
3. **Por cada historia**, en `projects/<nombre>/`: `script.txt` (pasa `scripts/script_check.py` sin ningún CHECK),
   `cast.json`, `story.json` (escrito con un generador como `skill/references/long-story-example.py`) y `meta.json`:
   ```json
   {"titulo": "Rain Follows Your Mood ☔", "descripcion": "...", "tags": ["story", "animation"], "idioma": "en",
    "categoria": 24, "tono": "energia"}
   ```
4. **Revisar antes de darlo por listo:** lanzar `prueba.yml` con `proyecto=<nombre>` y `fotos=` unos 8 fotogramas
   (uno por decorado y los primeros planos) y mirarlos: caras arriba y libres del subtítulo, tejados y decorados bien,
   nadie tapado. Corregir `story.json` hasta que estén bien.
5. **Apuntar** en `cola.json` → `videos`: `{"proyecto": "<nombre>", "estado": "listo"}`. El lote pone la hora de
   publicación y, al subir, cambia el estado a `subido` con el id del vídeo.

El render es lento (sin tarjeta gráfica): `config.trozos` reparte cada vídeo entre varias máquinas. Las máquinas
gratis son 20 a la vez para toda la cuenta, compartidas con shorts-auto.

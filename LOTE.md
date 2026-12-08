# Lote semanal de 4NQ1n Games (lo hace la sesión de guiones del martes)

El miércoles a las 06:00 de Madrid, `.github/workflows/lote.yml` renderiza y programa en YouTube todo lo que esté en
`cola.json` con `"estado": "listo"`. El martes, en la misma sesión que escribe los guiones de shorts-auto, se prepara
lo de este canal:

1. **Cuántos:** 7 por semana (1 al día), en una prueba de dos formatos que decidió el dueño el 8/12 y dura 2 semanas
   (hasta el 22/12): **4 historias de 2 min** (`"formato": "largo"`, la skill tal cual) y **3 de la plantilla corta**
   (`"formato": "corto"`). El 22/12 se comparan retención media y vistas de los dos y se sigue con el que gane. Si la nota de
   calidad se mantiene, luego pasa a 14 (2 al día: `"por_dia": 2` en `cola.json`).
   - **Plantilla corta** (45-60 s, unas 180 palabras): "My [sister/brother/friend] can [power] for [N] seconds." como
     gancho en los 2 primeros segundos. Luego 6 o 7 personas conocidas (padre, profe, abusón, desconocido, abuela...) y
     cada una en 4 tiempos: planteamiento, poder, resultado, reacción. Uno de los casos sale mal (el poder falla o se
     vuelve en contra). Cierra con una pregunta para comentar ("What would you do with 10 seconds?"). Planos de 1-2 s,
     cada corte sobre una palabra. La voz va acelerada x1,35 sola (`meta.json` → `"formato": "corto"`). `script_check.py`
     no se aplica en longitud ni estructura (son de las historias largas), pero sí la comprobación de frases copiadas.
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
    "categoria": 24, "tono": "energia", "formato": "largo"}
   ```
   En `story.json` usar lo que añadimos al motor: `"keywords"` (índices de palabras que salen en amarillo: el poder, el
   número, el giro), `"ring": true` en el personaje del que se habla, `"punch"` (palabras de acción con zoom rápido) en
   el plano. Todos respiran y se mueven un poco solos (`"idle": false` lo quita).
4. **Revisar antes de darlo por listo:** lanzar `prueba.yml` con `proyecto=<nombre>`, `escala=1` y `hoja=1` (un fotograma
   por plano con sus palabras) y, si hace falta, `fotos=` con fotogramas sueltos. Por cada plano: ¿sale la persona de la
   que se habla?, ¿alguien atraviesa una mesa u otro objeto?, ¿hay luz suficiente en las caras? Además: caras arriba y libres del subtítulo, tejados y decorados bien,
   nadie tapado. Corregir `story.json` hasta que estén bien.
5. **Apuntar** en `cola.json` → `videos`: `{"proyecto": "<nombre>", "estado": "listo"}`. El lote pone la hora de
   publicación y, al subir, cambia el estado a `subido` con el id del vídeo.

El render es lento (sin tarjeta gráfica): `config.trozos` reparte cada vídeo entre varias máquinas. Las máquinas
gratis son 20 a la vez para toda la cuenta, compartidas con shorts-auto.

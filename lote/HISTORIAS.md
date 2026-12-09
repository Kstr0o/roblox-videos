# Sesión semanal de historias (martes por la noche)

Esta sesión deja listas las historias de la semana para que `lote.yml` (miércoles 05:00 UTC) las renderice y las suba solas,
a la vez que los lotes de los demás canales. El canal es **Stud Town Stories**.

## Qué hacer
1. `git pull`. Lee `cola.json`: cuenta los vídeos en estado `"listo"`. Escribe historias nuevas hasta tener **7 listas**
   (si ya hay 7, no escribas nada y termina).
2. Por cada historia, una carpeta `projects/<slug-en-ingles>/` copiando la estructura de `projects/volcano-sneeze/`
   (la plantilla que el dueño puntuó 10/10):
   - `script.txt`: el guion (reglas abajo). Pasa `python scripts/script_check.py projects/<slug>/script.txt` sin ningún CHECK.
   - `cast.json`: personajes con las opciones de `skill/references/catalogue.md`. El protagonista lleva un color que nadie más lleva.
   - `make_story.py`: copia el de volcano-sneeze (los ayudantes de arriba se quedan igual) y reescribe solo la parte
     "this story": escenas, `MANUAL_SFX` y una línea `S(...)` por plano. 70-80 planos, uno por frase como mínimo, cortes en
     las palabras clave. Los índices de palabra se cuentan como en `scripts/align.py` (palabras separadas por espacios que
     tengan alguna letra o número). Usa los decorados, caras, gestos y efectos del catálogo; varía los sitios (al menos 6).
   - `meta.json`: `titulo`, `descripcion`, `tags`, `formato: "cuento-largo"`, `tono: "energia"`, `velocidad: 1.07`,
     `idioma: "en"`, `sintetico: true`.
   - Comprueba el generador con palabras falsas: crea un `words.json` de prueba (0.32 s por palabra), ejecuta
     `python projects/<slug>/make_story.py`, y borra después `words.json` y `story.json` (los hace Actions con la voz real).
3. Commit y push a main.
4. Hoja de revisión de cada historia: lanza `prueba.yml` con `proyecto=<slug>`, `hoja=1`, `escala=1` (todas a la vez).
   Cuando acaben (unos 45 min), baja el artefacto `hoja`, mira `out/<slug>_hoja.jpg` y corrige lo que se vea mal:
   caras cortadas por arriba, personajes fuera del plano, planos vacíos o quemados en blanco, efectos invisibles.
   Si cambias mucho, lanza otra hoja. No hace falta el vídeo entero.
5. Añade cada historia a `cola.json` → `videos` como `{"proyecto": "<slug>", "estado": "listo"}` en el orden de publicación.
   Commit y push. No lances `lote.yml`, no toques secretos ni workflows, no subas nada a YouTube.
6. Resumen final de 5 líneas: títulos, géneros y lo que corregiste en las hojas.

## Reglas de los guiones (pedidas por el dueño)
- Inglés. Empieza SIEMPRE con **"In this town, <regla rara del pueblo>"**. Nunca "In Stud Town" al principio.
- Unas 420-440 palabras (unos 2:20 de vídeo). Estructura de `skill/references/title-script-style.md`: "You see," al
  principio, un narrador con apodo, una frase de un mayor que vuelve al final, el giro hacia el 34-43 %, todos fallan, el
  rasgo raro del protagonista es la solución, final "Now, ..." con una última línea corta.
- Géneros que funcionan (ir rotando): un monstruo del pueblo, algo prohibido en el pueblo, un número que aparece en la
  frente cuando pasa algo, superpoderes raros. **Historias 100 % inventadas**: nunca copiar ni rehacer vídeos que ya
  existan (YouTube penaliza el contenido reutilizado). Antes de escribir, busca en la web la premisa: si ya hay vídeos
  con esa misma historia, cambia de idea.
- Apto para 13+: nada de dobles sentidos, sangre ni miedo fuerte. Ni "Roblox" ni marcas en títulos y descripciones.
- Personajes, nombres y diseños propios. Nada de personajes de otros.
- Títulos: Title Case, 3-6 palabras, un emoji al final, la regla del pueblo dicha como un hecho
  (p. ej. "The Volcano Sneezes Once a Year 🌋"). Descripción corta con la premisa, "A new story every day on Stud Town
  Stories." y `#shorts #story #animation`.

## Historias ya hechas (no repetir la idea)
- volcano-sneeze: el volcán estornuda una vez al año; un niño alérgico (Achoo) lo desatasca con espejos.

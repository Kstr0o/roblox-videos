# Sesión semanal de historias (martes por la noche)

Esta sesión deja listas las historias de la semana para que `lote.yml` (miércoles 05:00 UTC) las renderice y las suba solas,
a la vez que los lotes de los demás canales. El canal es **Stud Town Stories**.

## Qué hacer
1. `git pull`. Lee `cola.json`: cuenta los vídeos en estado `"listo"`. Escribe historias nuevas hasta tener **7 listas**
   (si ya hay 7, no escribas nada y termina).
2. Por cada historia, una carpeta `projects/<slug-en-ingles>/` copiando la estructura de `projects/volcano-sneeze/`
   (la plantilla; el dueño le dio un 7/10 a la primera versión y la segunda lleva lo que pedían sus vídeos de 10/10):
   - `script.txt`: el guion (reglas abajo). Pasa `python scripts/script_check.py projects/<slug>/script.txt` sin ningún CHECK.
   - `cast.json`: personajes con las opciones de `skill/references/catalogue.md`. El protagonista lleva un color que nadie más lleva.
   - `make_story.py`: copia el de volcano-sneeze (los ayudantes de arriba se quedan igual) y reescribe solo la parte
     "this story": escenas, carteles y una línea `S(...)` por plano. 75-90 planos (1,4-2,2 s), uno por frase como mínimo,
     cortes en las palabras clave. Cada plano empieza con `C("frase del guion")` (busca la frase después del plano anterior,
     así no hay que contar palabras) y los gestos/caras usan `c + n`. Sonidos con `M(c, {...})`. Usa los decorados, caras,
     gestos y efectos del catálogo; varía los sitios (al menos 6).
   - `meta.json`: `titulo`, `descripcion`, `tags`, `formato: "cuento-largo"`, `tono: "energia"`, `velocidad: 1.22` (humor, crush, poderes; 1.07 si es de misterio),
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
- **Se suben siempre como Shorts** (vertical 720x1280 y como mucho 2:55). `lote.yml` no sube un vídeo de más de 179 s.
- Inglés. Empieza SIEMPRE con **"In this town, <regla rara del pueblo>"**. Nunca "In Stud Town" al principio.
- Unas 480-500 palabras (unos 2:20 de vídeo con la voz a 1.22; misterio 420-440 a 1.07). `script_check.py` avisará de que pasa de 435: es normal. Estructura de `skill/references/title-script-style.md`: "You see," al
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

## Lo que tienen los vídeos de 10/10 (aplicarlo siempre)
- **Plano 0 = la regla con el héroe grande y claro antes de 1,5 s** (nada de un paisaje vacío al empezar).
- **2-4 ejemplos graciosos de la vida con la regla, con números redondos** (500 años, 300 niños...) y un gag que vuelva al final
  (en el volcán: el sombrero del alcalde).
- **"And me?"**: el narrador es la excepción.
- **Una pista plantada en el primer tercio que explique el giro** (en el volcán: la abuela abre las cortinas cuando el
  estornudo se atasca). El público tiene que poder adivinarlo al volver a verlo.
- **Escalera**: cada intento más grande que el anterior, con números.
- **Carteles con texto dentro del mundo** en los momentos clave: props con `text` (ver `SIGN` en volcano-sneeze).
- Nunca silencio (la mezcla ya pone fondo) y final que no se desinfla: última frase corta que cierra el gag.

## Historias ya hechas (no repetir la idea)
- volcano-sneeze: el volcán estornuda una vez al año; un niño alérgico (Achoo) lo desatasca con espejos.

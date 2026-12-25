# Sesión semanal de historias (martes por la noche)

Esta sesión deja listas las historias de la semana para que `lote.yml` (miércoles 05:00 UTC) las renderice y las suba solas,
a la vez que los lotes de los demás canales. El canal es **Stud Town Stories**.

> **Desde el 24/12 manda este estilo (pedido del dueño: "hagamos muchísimos así para los siguientes").** Todas las historias:
> **45 a 55 segundos, 200 a 240 palabras, unos 40-44 planos**, héroe con **poder propio**, giro que sale de un detalle a la vista
> y **final en bucle**. Los modelos son `projects/moon-catch` (primero) y `projects/sun-under-bed`. Antes de escribir, lee
> `LOTE.md` (puntos 1 y 2) y `skill/references/script-rules.md` (House length y Hero with powers). Si algo de más abajo choca
> con esto, vale esto.
>
> **Cambio del 25/12 (OK del dueño), desde el lote del 29/12:** las historias nuevas llevan todas la misma idea (algo que todos ven enseña tu
> secreto). Prueba de duración: ese martes se escriben **3 de unos 100 s** aunque ya haya 7 listas, y van alternadas con las cortas.
> Está en `LOTE.md`, punto 1, "Una sola idea y prueba de duración".

## Qué hacer
1. `git pull`. Lee `cola.json`: cuenta los vídeos en estado `"listo"`. Escribe historias nuevas hasta tener **7 listas**
   (si ya hay 7, no escribas nada y termina).
2. Por cada historia, una carpeta `projects/<slug-en-ingles>/` copiando la estructura de `projects/moon-catch/`
   (la plantilla desde el 24/12; la idea, el decorado, el reparto y los efectos son nuevos en cada historia):
   - `plan.md`: las cinco preguntas del filtro de `LOTE.md`, contestadas antes de escribir el guion.
   - `script.txt`: el guion (reglas abajo). Pasa `python scripts/script_check.py projects/<slug>/script.txt` sin ningún CHECK.
   - `cast.json`: personajes con las opciones de `skill/references/catalogue.md`. El protagonista lleva un color que nadie más lleva.
   - `make_story.py`: parte del de moon-catch (importa los ayudantes de `scripts/historia_kit.py`) y escribe escenas,
     carteles y una línea `S(...)` por plano. Unos 40-44 planos (1,2 s de media), uno por frase como mínimo,
     cortes en las palabras clave. Efectos por capas, luz y encuadres: catálogo, secciones 10, 11 y 12.
     Cada plano empieza con la frase del guion (`S("id", "frase", ...)` o `c = W("frase")`: la busca sola, no hay que contar
     palabras). Un número suelto en `clips` es una palabra; para un fotograma del plano, `at_frame(n)`. Varía los sitios (al menos 4).
   - `meta.json`: `titulo`, `descripcion`, `tags`, `formato: "largo"`, `tono: "energia"`, sin `velocidad` (la voz del 23/12 va a su ritmo),
     `idioma: "en"`, `sintetico: true`.
   - Comprueba el generador con palabras falsas: crea un `words.json` de prueba (0.23 s por palabra), ejecuta
     `python projects/<slug>/make_story.py`, y borra después `words.json` y `story.json` (los hace Actions con la voz real).
3. Commit y push a main.
4. Hoja de revisión de cada historia: lanza `prueba.yml` con `proyecto=<slug>`, `hoja=1`, `escala=1` (todas a la vez).
   Cuando acaben (unos 45 min), baja el artefacto `hoja`, mira `out/<slug>_hoja.jpg` y corrige lo que se vea mal:
   caras cortadas por arriba, personajes fuera del plano, planos vacíos o quemados en blanco, efectos invisibles.
   **Prueba sin sonido (21/12):** mira la hoja sin leer el guion. Cada frase con un verbo tiene que verse pasar en su
   plano (alguien sube, algo se rompe, aparece la señal) y cada número que dice la voz sale escrito en un cartel.
   Pasa también `python3 scripts/camara_check.py projects/<slug>`: el lote no pinta el vídeo si falla.
   Si cambias mucho, lanza otra hoja. No hace falta el vídeo entero.
5. Añade cada historia a `cola.json` → `videos` como `{"proyecto": "<slug>", "estado": "listo"}` en el orden de publicación.
   Commit y push. No lances `lote.yml`, no toques secretos ni workflows, no subas nada a YouTube.
6. Resumen final de 5 líneas: títulos, géneros y lo que corregiste en las hojas.

## Reglas de los guiones (pedidas por el dueño)
- **Se suben siempre como Shorts** (vertical 720x1280 y como mucho 2:55). `lote.yml` no sube un vídeo de más de 179 s.
- Inglés. **Como mucho 1 de cada 3 historias empieza con "In this town, <regla rara>"** (21/12: abrir siempre igual
  hace que el canal parezca una copia). Las demás abren con un mundo o un narrador nuevo: un objeto que habla, un sitio
  raro o un aviso ("Never move to a town where..."). Nunca "In Stud Town" al principio. Mira `LOTE.md`, apartado del 21/12.
- **200 a 240 palabras (45 a 55 s con la voz del 23/12).** `script_check.py --family short` tiene que salir sin nada que mirar en
  palabras. Pasos y tiempos en `skill/references/script-rules.md` (Hero with powers), con estos puntos del 21/12:
  - La **segunda frase enseña la regla funcionando** (algo que se ve), no "You see," ni "nobody knows why".
  - Antes de 0:15 el protagonista puede perder algo con nombre.
  - Un **detalle raro dicho de pasada en el primer 25 %**, y **un solo intento fallido con su cifra** (los fuertes fallan delante de todos).
  - La **explicación del detalle llega entre el 70 y el 85 %**, y el rasgo raro del protagonista es la solución.
  - **Final en bucle**: la última línea, corta, lleva de vuelta a la primera frase, y el último plano acaba en el encuadre del primero.
  - Nada de pedir comentarios, suscripción ni parte 2.
  - **Antes de grabar (24/12):** una pregunta se abre en las dos primeras frases y no se contesta hasta el 70 %; la respuesta estaba a la vista
    en un detalle o un chiste; nadie dice la solución antes de que se vea; y la respuesta va de lo que una persona hizo por otra
    (los cuatro puntos, en `skill/references/script-rules.md`, "Check before recording").
- Géneros que funcionan (ir rotando): un monstruo del pueblo, algo prohibido en el pueblo, un número que aparece en la
  frente cuando pasa algo, superpoderes raros. **Historias 100 % inventadas**: nunca copiar ni rehacer vídeos que ya
  existan (YouTube penaliza el contenido reutilizado). Antes de escribir, busca en la web la premisa: si ya hay vídeos
  con esa misma historia, cambia de idea.
- Apto para 13+: nada de dobles sentidos, sangre ni miedo fuerte. Ni "Roblox" ni marcas en títulos y descripciones.
- Personajes, nombres y diseños propios. Nada de personajes de otros.
- Títulos: Title Case, 3-6 palabras y un emoji al final. **Que no empiecen todos igual (21/12)**: alterna la regla
  dicha como un hecho ("The Volcano Sneezes Once a Year 🌋"), un aviso ("Never Sneeze Near the Volcano 🌋") y la
  voz del narrador ("I'm the Only Kid Without a Shadow 👤"). Descripción corta con la premisa, "A new story every day on Stud Town
  Stories." y `#shorts #story #animation`.

## Lo que tienen los vídeos de 10/10 (aplicarlo siempre)
- **Plano 0 = la regla con el héroe grande y claro antes de 1,5 s** (nada de un paisaje vacío al empezar).
  Desde el 22/12, además, **ya saliendo mal** en el fotograma 0 (ver `LOTE.md`, "Los 4 cambios").
- **2-4 ejemplos graciosos de la vida con la regla, con números redondos** (500 años, 300 niños...) y un gag que vuelva al final
  (en el volcán: el sombrero del alcalde).
- **"And me?"**: el narrador es la excepción.
- **Una pista plantada en el primer tercio que explique el giro** (en el volcán: la abuela abre las cortinas cuando el
  estornudo se atasca). El público tiene que poder adivinarlo al volver a verlo.
- **Escalera**: cada intento más grande que el anterior, con números.
- **Carteles con texto dentro del mundo** en los momentos clave: props con `text` (ver `SIGN` en volcano-sneeze).
- Nunca silencio (la mezcla ya pone fondo) y final que no se desinfla: última frase corta que cierra el gag.

- **Pasar el filtro de `LOTE.md` (23/12)**: protagonista con problema antes de 0:05, algo con nombre que perder antes de 0:25,
  una pregunta que solo contesta el final, una escena que se cuente en una frase y una idea que no suene a otra ya vista.

## Historias ya hechas (no repetir la idea)
- volcano-sneeze: el volcán estornuda una vez al año; un niño alérgico (Achoo) lo desatasca con espejos.
- sun-under-bed: el sol se esconde debajo de la cama porque nadie está cuando llega.
- moon-catch: el chico que solo sabe atrapar para la luna que lanza un gigante.
- yawn-power: el bostezo que se pega duerme a la montaña que ruge.
- rain-on-me: la nube que solo llueve sobre un chico apaga al gigante de fuego.
- rocks-backpack: flotas cuando entra tu persona, y a Pip su amiga le lastraba la mochila.
- polite-gate: el chico que habla con las puertas deja entrar al gigante que llama.
- bad-luck-long (prueba larga de 2:03 con tres voces; excepción a la duración, OK del dueño 24/12): la mala suerte de Pip era la de los demás.
- Y todas las demás de `projects/`: lee el `script.txt` de cada una antes de elegir idea.

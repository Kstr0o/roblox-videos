# Lote semanal de 4NQ1n Games (lo hace la sesión de guiones del martes)

Al acabar la sesión del martes (paso 6), `.github/workflows/lote.yml` renderiza y programa en YouTube todo lo que esté en
`cola.json` con `"estado": "listo"`. El martes, en la misma sesión que escribe los guiones de shorts-auto, se prepara
lo de este canal:

1. **Cuántos:** 7 por semana (1 al día). Si la nota de calidad se mantiene, luego pasa a 14 (2 al día: `"por_dia": 2` en `cola.json`).
   - **Duración: 45 a 55 segundos (23/12, pedido del dueño), TODAS las historias** (menos las largas de la prueba del 25/12, justo debajo)**.** Guion de 200 a 240 palabras, unos 40 planos.
     YouTube empuja los Shorts con más % medio visto, y cuanto más largo es el vídeo más lejos queda ese %. En los otros canales
     del dueño (API, 23/12): 60 % visto de mediana con 35-45 s, 57 % con 45-60 s, 48 % o menos por encima de 80 s (solo 5 vídeos).
     Sustituye a la prueba de "4 de 2 min y 3 cortas". Cómo se acorta sin quedarse en un resumen (ejemplo: `sun-under-bed`, de
     444 a 234 palabras):
     - Una sola línea: problema, lo que se pierde, un intento fallido con su cifra, la razón de verdad, el golpe, el eco.
     - Fuera las frases que explican lo que el plano ya enseña, y el segundo ejemplo de lo mismo.
     - Lo que se puede perder, antes de 0:15 (no 0:25); el golpe grande, entre 0:33 y 0:42.
     - **Final en bucle:** la última frase enlaza con la primera ("somebody new is hiding under my bed" → "The sun is hiding under
       my bed") y el último plano acaba en el encuadre del primero, con `endHold=9` en `finish(...)`: quien se queda lo ve otra
       vez y eso suma % visto. La historia se cierra igual: es un eco, no un corte a medias.
   - **Una sola idea y prueba de duración (25/12, OK del dueño; desde el lote del 29/12, sin tocar lo programado).** Sale de comparar
     515 canales virales, cada vídeo con los de su propio canal: los que despegan repiten una idea con variaciones, y en este nicho
     los Shorts de 100 s o más rinden ×1,6 frente a los de menos de un minuto.
     - **La idea de todas:** algo que TODOS pueden ver enseña el secreto del protagonista (unos zapatos que recuerdan de quién huiste,
       una puerta que se te asigna a los 10 años, una farola que se enciende cuando mientes). Encaja con el héroe de abajo: la señal es su
       poder "malo" y el secreto, lo que vale de verdad. El filtro de la historia sigue mandando: nada de un número en la frente sin más.
     - **Mitad y mitad:** las 7 ya escritas y en `"listo"` (45-55 s) son la mitad corta y no se tocan. El 29/12 se escriben **3 largas**
       de unos 100 s (440-450 palabras, unos 80 planos, `script_check.py --family world`) aunque ya haya 7 listas, y se ponen en
       `cola.json` alternadas con las cortas; en el lote siguiente, 4 largas más. En `meta.json` de las largas, `"prueba": "larga"`.
       Lo demás, igual en las dos. Con las 14 publicadas se comparan las vistas y se queda la duración que gane.
     - En las largas, lo que se añade son intentos que fallan y empeoran la situación, nunca explicación.
     - Nada de temporada (Navidad, nieve, Halloween): el muñeco de nieve se quedó en 14 vistas.
   - **Si hay héroe, el poder es SUYO (23/12, pedido del dueño):** nada de que otro le salve o le preste el poder. Mundo con
     poderes, el del héroe parece el peor, rival con nombre y cifra, detalle raro a la vista, prueba en público en la que
     fallan los fuertes, y el poder "malo" resulta ser otra cosa. Los 7 pasos, en `skill/references/script-rules.md`
     (Hero with powers); ejemplo: `moon-catch`.
   - **Plantilla corta** (45-60 s, unas 180 palabras): "My [sister/brother/friend] can [power] for [N] seconds." como
     gancho en los 2 primeros segundos. Luego 6 o 7 personas conocidas (padre, profe, abusón, desconocido, abuela...) y
     cada una en 4 tiempos: planteamiento, poder, resultado, reacción. Uno de los casos sale mal (el poder falla o se
     vuelve en contra). Acaba en el último caso, sin pregunta final (cambiado el 22/12). Planos de 1-2 s,
     cada corte sobre una palabra. La voz va a su ritmo natural (`meta.json` → `"formato": "corto"`). `script_check.py`
     no se aplica en longitud ni estructura (son de las historias largas), pero sí la comprobación de frases copiadas.
2. **Cómo:** seguir `skill/SKILL.md` de la fase 1 a la 5 sin pararse en las aprobaciones (el dueño da un solo OK
   semanal al lote). Antes de nada leer `lab/lessons.md`. Reglas fijas del dueño:
   - Historias en inglés, para mayores de 13 (misterio, poderes, giro final), nada infantil: el canal no es "hecho para niños".
   - La voz NO se graba ni se usa la de la skill: la pone el lote con `scripts/voz_propia.py` (Qwen3-TTS, tono en `meta.json`, por defecto `energia`).
   - Nunca nombrar ni promocionar juegos de Roblox salvo que el dueño lo pida (más adelante: juegos de Kstro1456).
   - No usar la palabra "Roblox" en títulos ni descripciones (marca ajena): son "blocky stories".
   - **Aprendido de historias virales (10/12, pedido del dueño)**, para todas las historias:
     - Temas: 1 de cada 4 es de **"tu crush"** (una regla de amor que se VE, por ejemplo una flor en la cabeza o una
       mano que brilla; el narrador nunca la ha tenido; 3 sospechosos con un rasgo cada uno, uno el amigo de siempre;
       la revelación explica 2 pistas del primer tercio). Inocente y para 13+: personajes de instituto, nada de besos ni
       de cuerpos (la señal en manos, brazos o cara, nunca en el torso), "your person" en vez de casarse. Otra puede ser
       emocional de familia; el resto, misterio o poderes.
     - Diseñar primero el giro y plantar 2 pistas "tontas" en el primer tercio que lo expliquen al final.
     - El primer plano ya enseña la regla con el protagonista grande y claro antes de 1,5 s (nunca un plano vacío).
     - Un cartel o pantalla con texto dentro del mundo en los momentos clave (la regla, una cuenta atrás, un aviso).
     - La historia se cierra; la última frase es corta. Sin línea para comentar al final (cambiado el 21/12, ver abajo).
     - Voz del narrador (elegida por el dueño el 23/12, para TODOS los vídeos): va a su ritmo natural (unas 4,3 palabras/s) y en
       su tono, sin acelerar. El lote la pone por defecto: `"velocidad"` en `meta.json` ya no le afecta. La referencia NO está
       en el repo (es público): son los secretos `VOZ_REF_1` y `VOZ_REF_2`; no subirla nunca aquí. La "voz 2" anterior sigue en
       `voz/narrador.wav`, pero ya no se usa. La voz se "escucha" sola (`scripts/narrador.py`: hasta 4 tomas por trozo,
       transcripción igual al guion, ritmo, sin huecos, entonación del final) y deja `audio/narration_escucha.json`.
       NORMA del dueño: toda narración se comprueba así antes de enseñarla o subirla; si un trozo sale dudoso, rehacerlo.
       En el guion, las frases muy cortas de remate ("The janitor's.") van justo después de la que las prepara.
     - Música: cada historia lleva `"musica"` (base) en `meta.json`, y si tiene giro de tensión un `"momento"` y un
       `"silencio"` antes del remate; lista y formato en `musica/LEEME.md`
       (28/12: también las canciones del dueño, `m01` a `m21`, una por historia). Nunca el pad sintético por defecto ni la
       misma base en dos historias seguidas si hay más de una aprobada.
     - Protagonista fijo del canal: el narrador lleva SIEMPRE el aspecto de `pip` de `projects/marca-perfil/cast.json`
       (la foto de perfil: chico, pelo corto de punta rojo con mechas naranjas "de fuego" -`blockSpiky` con `streaks`-,
       camiseta amarilla, puños y pantalón azul marino), copiado tal cual en el `cast.json` de cada historia, aunque
       cambie su nombre. Pip es un CHICO (18/12, pedido del dueño): en los guiones, si alguien habla de él, "he/him/boy".
       Ningún otro personaje lleva camiseta amarilla ni pelo rojo con mechas naranjas.
     - ~~Probar una "Part 1" cortada~~: descartado el 21/12 (las 4 historias de 8-18 M medidas cierran todas).
   - **Aprendido del método "arranque, secreto, final" y de 4 historias de 8-18 M (21/12, OK del dueño)**. Nota completa
     en el vault: `Juegos/Referencias Roblox/2026-12-21 - Argo viralizar Shorts y 4 historias de 10M.md`.
     - **Apertura variada.** Los canales que abren todos los vídeos con "In this town," parecen copias y se quedan cortos.
       Como mucho 1 de cada 3 historias abre así. El resto, con un mundo o un narrador nuevo: un objeto que habla
       ("I'm a lost sock, and I've lived behind the dryer for 40 years."), un sitio raro ("Our whole city is built on...")
       o un aviso ("Never move to a town where..."). Nunca "In Stud Town" al principio.
     - **La segunda frase se VE**: la regla funcionando en un plano o un dato que choca ("He runs up the stairs and
       reaches the top with a moustache"). Nunca "You see," ni "nobody knows why" ni "you won't believe" en la segunda
       frase. **Antes del 0:30 el protagonista puede perder algo con nombre** (su amiga se muda, su casa, su perro).
     - **El secreto se explica tarde.** Un detalle raro dicho de pasada en el primer 25 % ("the mayor never comes down"),
       un despiste hacia el 34-43 % (lo que haría cualquiera, y falla) y la explicación entre el 70 y el 85 %, nunca
       antes de la mitad.
     - **Final con eco**: la última frase responde a la pregunta de la primera y repite una palabra o una imagen suya
       (los gags del principio vuelven). Nada de pedir: ni comentar, ni suscribirse, ni parte 2.
     - Duración: ~~2:00-2:25~~, cambiado el 23/12 a 45-55 s para todas (punto 1). Sin pausas de más de 0,8 s. `scripts/script_check.py` comprueba la segunda frase, el eco del final y que no se pida nada.
     - **Cada ~15 s algo nuevo** (un número, una pregunta, una frase dicha o un giro: "se complica, empeora, cambia de
       golpe"). `script_check.py` lista los tramos de 15 s sin nada nuevo.
     - **Nada de frases de plantilla**: "And there's only one rule", "But here's the weird part", "always says one thing",
       "Now everyone calls me" y "Nobody called me ... again" son las de las muestras de la skill y las usan todos los
       canales del formato. Como mucho una por guion; `script_check.py` avisa si hay dos o más.
     - Títulos que no empiecen todos igual y prueba sin sonido en la hoja (ver `lote/HISTORIAS.md`).
     - **Títulos con plantilla (25/12, pedido del dueño; desde el lote del 29/12, sin tocar lo programado):** "I Survived [time] In [place]",
       "I Got Hunted By [someone powerful]", "[Time] Stranded [in the middle of nowhere]", "The [thing] Only Some People Can [see]",
       "Something Weird Happens When You [do X]" o "This [thing] Shouldn't Exist (But It Does)". Como mucho 2 iguales por lote, y lo que
       promete el título pasa de verdad en la historia.
     - Si un Short no funciona, se mira en Studio en qué segundo se va la gente: al principio = cambiar la segunda frase;
       a mitad = se contó el secreto demasiado pronto; justo antes de acabar = el final no responde a la primera frase.
   - **Los 4 cambios de todos los canales (22/12, pedido del dueño)**. Mandan sobre lo anterior si chocan:
     - **El fotograma 0 es el problema ya pasando** (la regla haciéndole daño al protagonista o a alguien), no el momento de
       antes ni un paisaje. Si se usa el plano 0 aéreo, el problema se ve desde arriba en ese mismo plano.
     - **La primera o la segunda frase mete dentro al espectador**: "you" o "I" en plena situación. Nunca abre con el nombre de
       alguien que nadie conoce.
     - **Nada quieto**: cada frase tiene su plano con movimiento. La frase que solo explica o repite lo que ya se ve se borra. La
       explicación del secreto (70-85 %) es la única que queda, y se cuenta con algo que pasa.
     - **Acaba cuando acaba la historia**: la última frase es el eco y ahí se corta. Ni pregunta final (tampoco en la plantilla
       corta, que la pedía), ni moraleja.
   - **Filtro de la historia (23/12, pedido del dueño).** Sale de comparar las historias que despegan con las que no en canales
     con el mismo estilo, voz y montaje: lo único que cambia es la historia. Se contesta por escrito en `projects/<nombre>/plan.md`
     ANTES de escribir el guion; si falla una de las cinco, se cambia de idea:
     1. ¿Está el protagonista, con su problema, antes de 0:05?
     2. ¿Hay algo con nombre que se puede perder antes de 0:25 (un amigo, la casa, una mascota, un día concreto)?
     3. ¿Qué pregunta se queda abierta y solo contesta el final?
     4. ¿Cuál es la escena que alguien le contaría a un amigo en una frase?
     5. ¿Suena a una idea que ya se ha visto? Entonces no vale (regla rara suelta, número en la frente o multiplicador sin más).
   - **Cinco puntos para contarla (23/12, pedido del dueño):**
     - Abrir con la imagen más grande de la historia, siempre que sea el problema ya pasando.
     - Pip lleva un compañero que no es una persona (animal, objeto, criatura), con humor seco. Uno nuevo en cada historia.
     - Antes del giro se ve un intento fallido, y cuánto faltó, con número.
     - Ganar trae el problema siguiente: cada victoria empeora algo. El final sigue cerrado, sin parte 2.
     - Antes del golpe grande, casi 1 s de silencio: en `meta.json`, `"silencio"` (la frase del golpe) y
       `"pausa_golpe": 0.9` (calla también la voz). Es la única pausa de más de
       0,8 s que se permite, una por historia, con el personaje ya en la pose de antes del golpe.
   - **Efectos por capas y luz (23/12, pedido del dueño: "quiero que los nuestros salgan así").** Ayudas en `historia_kit.py`,
     detalle en el catálogo, sección 10. Diseños propios, no se calca ninguna escena de otro canal:
     - **Un momento de poder nunca es un solo efecto**: `poder()` ya junta llamas, chispas, piedras que flotan, anillo y luz en la
       cara. Sube por niveles (1, 2, 3) y cada subida cae en la palabra del número.
     - **Un color por bando** en toda la historia (el de Pip y el del rival), y ese color ilumina el suelo y el borde del cuerpo:
       `contraluz()`. Las escenas de poder, oscuras: `look_ = noche_de_poder(color)`. De día los efectos se ven la mitad.
     - **Personajes de cuerpo entero y gestos vivos (23/12):** las poses nuevas cogen impulso, golpean y asientan (catálogo,
       sección 11). En `clips`, un número suelto es una PALABRA del guion: para un fotograma del plano, `at_frame(n)`. Antes
       de pintar entero, mirar una tira de cada plano (uno de cada 7 a 9 fotogramas): la foto del medio no enseña si se congela.
     - **Gritos con los ojos (25/12, pedido del dueño):** `scream` es solo miedo o dolor (ojos blancos enormes); para atacar o
       hacer fuerza, `roar`; para celebrar, `whoop`.
     - **Más de un fondo (25/12, pedido del dueño):** en los 20 primeros segundos, 3 fondos distintos como mínimo. Si todo pasa en un sitio, la
       cámara gira hacia otro lado (`polite-gate`: puerta y casas de enfrente).
     - **Decorados con superficies de verdad** (`surface()`), no colores planos, y un personaje no humano propio cuando la
       historia lo pida (`littleSun`, `longNight`, `shades` son el ejemplo; diseños nuevos en cada historia).
     - **El aire nunca está vacío** en exteriores de noche, cuevas y clímax: `chispas()` (o `polvo()` en interiores con luz).
     - **El golpe grande va en cuatro tiempos**: pose de antes, silencio, `onda()` con sacudida corta, y un plano de lo que queda.
     - **Escala**: en el clímax, algo enorme en el mismo plano que Pip (`espiritu("golem", ...)`, gigantes, multitud) y algo
       cerca de la cámara. Nada de superficies grandes de un solo color ni decorados vacíos detrás.
     - Se reserva para 2 o 3 momentos; si todo brilla, nada brilla. No todas las historias llevan poderes.
   - **Estilo academia (15/12, pedido del dueño): variar, nunca calcar la referencia.** Las piezas visuales del
     catálogo (sección 9: caras anime, uniformes, pulsera con cifra, círculos, rayos, arena) son una caja de
     herramientas, no una plantilla. `projects/bell-zero` fue solo la prueba y se parece demasiado a la referencia
     (pulsera, arena e historia casi iguales): no repetirlo. Cada historia lleva su propio escenario, su propia forma
     de enseñar el poder (no siempre una pulsera con número) y una premisa propia; temas y géneros variados, no todo
     academia de rangos. Nunca la misma combinación de premisa + objeto que mide el poder + escenario que un vídeo de
     referencia.
     - **Escenario y reparto nuevos en cada historia (15/12, pedido del dueño).** Solo el protagonista (`pip`) se
       repite. Los demás personajes (pelo, ropa, colores, cara) y el escenario se diseñan nuevos para cada historia:
       nada de reutilizar el `cast.json` ni el decorado de otra historia del canal. Antes de escribir el `cast.json`,
       mirar los de las historias anteriores y cambiar lo que coincida.
     - **Nivel visual mínimo = `projects/bell-zero` (15/12, el dueño: "que lo haga de este nivel todo, está redondo").**
       Escenario hecho a medida de la historia, con detalle (decorado propio, público o extras si la escena los pide,
       carteles, luz de noche o de hora concreta, efectos en los momentos clave), personajes con el detalle del estilo
       anime (`style: "anime"`, pelo de bloques, ropa con estampado propio) y subtítulos `gold`. Si ningún set de la
       biblioteca llega a ese nivel para la historia, se programa uno nuevo como `src/engine/sets/arena.ts`. Solo el
       nivel es fijo: escenario, reparto y forma de mostrar el poder cambian en cada historia.
       Para que el render llegue a su hora: sacudidas de cámara largas solo con `motionBlur` en los 5 primeros
       fotogramas de cada golpe (ver catálogo, sección 9); sin eso un plano tarda 3 o 4 veces más.
   - **Calidad de imagen y planos (23/12, pedido del dueño: más calidad, detalle y mejores planos sin cambiar nada más).** El
     motor pone solo el detalle (telas, pelo, césped, tejados, cantos redondeados, fondo desenfocado) y se pinta a 1080x1920.
     - `close()` y `med()` van cambiando solos de ángulo; `plano="front"` solo cuando haga falta verlo de frente. Los planos
       escritos a mano con `cam()` también buscan tres cuartos, contrapicado o recorrido: no dos seguidos de frente y quietos.
     - Conversaciones: alternar `hombro(a, b)` con primeros planos. Sitios nuevos: `grua(x, z)` o `drone(x, z)`.
   - **Luz, plano 0 y tarjetas (21/12, OK del dueño; 9 historias de referencia medidas segundo a segundo).** Nota en el vault:
     `Juegos/Referencias Roblox/2026-12-21 - calidad visual historias (tanda 8 videos).md`.
     - **Día por defecto:** fuera, `DAY_BLUE` (cielo azul con nubes, sol duro, calima azul a lo lejos); dentro,
       `INTERIOR_BRIGHT`. La noche y los `look()` oscuros, solo donde la historia da miedo o es de noche de verdad.
     - **La luz cuenta la historia:** el giro cambia la luz (`SKY_RED` cuando el mundo entero se vuelve contra pip,
       `BLACKOUT_RED` si se apaga todo, `NIGHT_BLUE` si se queda fuera de noche, `PAST_GRAY` para un recuerdo o una leyenda).
     - **Plano 0 aéreo** en la mayoría: `drone(x, z)` de `historia_kit` enseña el sitio entero desde arriba y cae sobre pip
       antes de 1,5 s (la regla de pip grande y claro sigue valiendo). Mejor en sets grandes de exterior.
     - **Tarjetas de videojuego** para cifras, rangos, avisos y objetivos: `hud(frase, título, valor)` (dura 1,6 s, se
       pinta en el tercio de arriba). El color dice qué pasa: `HUD_INFO` (dorado), `HUD_OK` (verde, algo bueno),
       `HUD_DANGER` (rojo: castigo, límite, aviso), `HUD_MAGIC` (violeta); `value2` añade una segunda línea de otro color
       ("LEVEL 28,821" en verde y "LIMIT: 10,000" en rojo). Como mucho una cada ~10 s; no sustituye a los carteles del mundo.
     - `python3 scripts/luz_check.py projects/<nombre>` tiene que dar OK (30 % de planos de día como mínimo y una luz nueva
       en el último 40 %). Con el vídeo pintado, `--video` mide el brillo: media 100-150 y el 10 % más claro por encima de 130.
     - **Runas y portal (21/12, OK del dueño):** cuando hay magia antigua, maldición o un mundo que despierta:
       `runes(x, y, z, color)` (fila de runas en una pared que se encienden una a una; `tilt=0` las pone en el suelo),
       `obelisk(x, z, color)` (piedra con runas que suben hasta la punta) y `portal(x, y, z, color)` (anillo de piedras con
       runas, círculo y remolino que se abre). Se plantan apagadas (grabadas en oscuro) y se encienden en la frase del giro.
       Como el resto de la caja de herramientas: no en todas las historias, y el color dice qué es (como las tarjetas).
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
   **Pelo y voz (16/12, tras salir extra-boat con la cabeza asomando por el moño y la gorra y con fallos de entonación):**
   mirar también a cada personaje DE ESPALDAS y desde arriba (`CastSheet`, fotograma 15) y pasar `npx tsx scripts/pelo_check.ts
   projects/<nombre>`. El lote lo repite y además escucha la voz frase a frase (`scripts/escucha_final.py`: frases pegadas,
   cortes en mitad de frase, afirmaciones que suben, palabras tapadas por la música); si algo falla, ese vídeo NO se sube.
   **Voz y cámara (17/12):** el narrador monta cada trozo frase a frase (siempre una pausa entre frases, sin huecos a mitad de
   frase, y la afirmación que sube se dice sola otra vez). `python3 scripts/camara_check.py projects/<nombre>` tiene que dar OK:
   ni cámara dentro de nadie, ni cuerpo sin cabeza, ni la mano levantada (`handUpQuick`) entre la cámara y la cara (el de la
   izquierda usa `handUpQuickL`), ni el que habla de perfil o de espaldas. El lote no pinta el vídeo si falla.
   **Luz (21/12):** `python3 scripts/luz_check.py projects/<nombre>` sin ningún CHECK.
5. **Apuntar** en `cola.json` → `videos`: `{"proyecto": "<nombre>", "estado": "listo"}`. El lote pone la hora de
   publicación y, al subir, cambia el estado a `subido` con el id del vídeo.

6. **Arrancar el lote (decisión del dueño 16/12):** como último paso, con todo lo de arriba ya en main, escribir la fecha del martes
   (`AAAA-MM-DD`) en `disparo.txt`, commit y push a main. Ese push arranca `lote.yml` al momento (el cron del miércoles 06:00 llegó a
   retrasarse casi 11 h y queda solo de reserva: si el disparo es de los últimos 3 días, no hace nada). Una sola vez: cada cambio de
   ese archivo lanza el lote entero. Así el primer vídeo de la semana sale el miércoles a las 17:00.

El render es lento (sin tarjeta gráfica): `config.trozos` reparte cada vídeo entre varias máquinas. Las máquinas
gratis son 20 a la vez para toda la cuenta, compartidas con shorts-auto.

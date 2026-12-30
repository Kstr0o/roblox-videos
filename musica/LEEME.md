# Músicas de fondo de las historias

Todas son propias: hechas con ACE-Step 1.5 (licencia MIT, uso comercial, entrenado con material libre) y elegidas por
el dueño de oído. Nada con derechos de otros ("Numbers" de TEMPOREX, la típica de estos vídeos, NO se puede usar).

| archivo | para qué | nota del dueño |
|---|---|---|
| `fondo_tictac_oscuro.mp3` | base: misterio, academia, poderes, "regla rara" | aprobada 15/12 |
| `fondo_pad_oscuro.mp3` | base: misterio tranquilo, noche, terror suave | aprobada 15/12 |
| `fondo_campanas.mp3` | base: misterio cálido, magia, fantasía, mundos raros | aprobada 15/12 |
| `fondo_emocion_piano.mp3` | base: familia, "tu crush", emoción, finales tiernos | aprobada 15/12 |
| `misterio_pulso.mp3` | base o momento: suspense con pulso | "si acaso es la que más me puede llegar a convencer" |
| `tension_b03.mp3` | **momento**: giros de tensión, no de fondo todo el rato | le gustan los primeros 17 s; bucle de 3 min |

Elegir según la historia y el momento (pedido del dueño 15/12). Descartadas por el dueño: humor con pizzicato y
tensión con latido (c04, c06), y todas las que sonaban a base de canción. Para humor aún no hay base aprobada: usar
`fondo_campanas` o la que mejor encaje.

## Canciones del dueño (28/12, pedido: "usa todas las músicas de fondo"; manda sobre "solo músicas propias")

No están aquí porque este repo es público y son de otros autores: viven en un repo privado que el lote lee solo. En
`meta.json` se piden por su número igual que las demás (`"musica": "m13"`). Elegir por la historia, **una por vídeo** (más un
`momento` si hay giro) y sin repetir entre historias seguidas; las de arriba siguen valiendo si encajan mejor.

| ánimo | canciones |
|---|---|
| cálido, familia | m13 |
| calma | m03, m15 |
| épico, final grande | m19 |
| humor, curioso | m01, m04, m05 |
| animado | m02, m03, m06, m07 |
| siniestro (canción antigua CON VOZ: solo como `momento` sin apenas locución) | m21 |

Retiradas porque YouTube las reclama (30/12, NO usarlas): m08, m09, m10, m11, m12, m14, m16, m17, m18 y m20. Para misterio, tensión,
tristeza y asombro, usar las de arriba.

Si YouTube reclama un vídeo, su `meta.json` dice qué canción llevaba: dejar de usarla.

Cómo se usan (en `meta.json` de cada historia, lo lee `scripts/mix_audio.py`):

```json
"musica": "misterio_pulso",
"momento": {"musica": "tension_b03", "desde": "primera frase del giro", "hasta": "última frase del giro"},
"silencio": "frase del remate final"
```

- `musica`: la base de toda la historia. Sin ella el lote pone el pad sintético de siempre (evitarlo).
- `momento`: sustituye a la base desde el principio de una frase hasta el final de otra (fundidos de 1 s). Solo en un giro.
- `silencio`: la música se va justo antes de esa frase y no vuelve (una vez por vídeo, para el golpe final).
- `momentos`: lista de varios `momento` en orden, para historias largas con más de un giro (23/12).
- `vuelve`: `{"desde": "frase", "musica": "pista"}`, la música regresa tras el `silencio` (golpe en silencio y final grande).
- Variar la base entre historias seguidas. Añadir aquí solo músicas que el dueño haya aprobado de oído.
- La mezcla baja la música mientras se habla, sobre todo entre 300 Hz y 4 kHz, e imprime cuántos dB queda la voz por
  encima (mínimo 10). Reglas sacadas de la skill "video-sound" de vargHQ (MIT).

# Script, pacing and caption rules

Shot, caption and sound numbers were measured on the reference short (the first 61 s of sample 1: 188 words, 37 shots).
Story shape and sentence numbers come from the 10 sample scripts; the full account is in `references/title-script-style.md`.

## Voice and sentences
- First person, a kid narrator: matter-of-fact, dry, then suddenly high stakes.
- Short declarative sentences: median 5 to 7 words, a quarter of them 4 words or fewer, one or two long ones (up to 25).
- About 188 words per minute including pauses, so plan about **3 words per second** of finished video. Pauses between sentences are short (median 0.36 s).
- Build with parallel sets of two or three ("A does this. B does that."), sentences starting with And / But / Then, and one plain rule stated in a few words.
- Plant details early and pay every one of them off; the last line calls back to the first third.
- **World stories resolve.** They end with a short present-tense coda and a callback joke. Only the time-travel comedy family ends on an unfinished sentence.

## House length (23/12, owner's decision): 45 to 55 seconds
Write **200 to 240 words** and about 40 shots, whatever the samples measure: Shorts are pushed by the average % watched. Keep the
order of the table below but merge parts: premise, how he came, what can be lost (before 0:15), one failed try with its number,
the reason, the act (0:33 to 0:42), coda. The last line and the last frame lead back into the first ones, so it loops. LOTE.md, point 1.

## Hero with powers (23/12, asked by the owner): the hero owns the power
Measured on the hero and power stories that win on Shorts and TikTok. Nobody lends the hero the power, and nobody else saves the day.
1. **0 to 3 s, the world and the lack**: everyone has a power, and what the hero has sounds like the worst one ("I can only catch").
2. **3 to 12 s, a named rival with a number**: he gets the best power and enjoys it at the hero's expense. Numbers go on screen with `hud`.
3. **12 to 18 s, an odd detail nobody asks about** ("Nobody ever asked me where they go"): it is the twist, planted in the open.
4. **18 to 30 s, a public test**: the strong ones give their best, with a bigger number, and it does nothing. One gag shows how little it does.
5. **30 to 40 s, everyone runs, the hero stays**, for one person they love; the "bad" power works on something far too big.
6. **40 to 47 s, the taunt and the turn**: the villain names the lack ("Too bad you can't throw"), and the odd detail answers it.
7. **47 to 55 s, one act, the new normal, the rival in the hero's old place**, on the framing of the first shot.
Everything the power does is seen on the hero's body (`arms`), not only around it. Example: `projects/moon-catch`.

**Check before recording (24/12).** The owner loved `rocks-backpack` and found the script of `rain-on-me` weaker, with the same style, voice and length. Only two videos, so this is our reading, not a measurement. Before recording, answer yes to all four:
1. **A question opens in the first two lines and stays open until about 70 %.** "And I don't know who's doing it." The cloud story only stated its rule.
2. **The answer was in plain sight.** An everyday detail or a joke turns out to be the clue ("Maybe you're just heavy").
3. **Nobody says the solution before we see it.** In the cloud story "Right. On me." gives the ending away one line early.
4. **The answer is about two people**: what one did for the other, and why. A trick that only beats the monster is weaker.
A line that comes back with the roles swapped helps too ("Say hi to the doorknob" / "Say hi to the giant", `polite-gate`).

## Shape of a world story as measured in the samples (370 to 435 words, about 2 minutes)
| Part | Starts at | Job |
|---|---|---|
| Premise | 0 % | "In this world, ...": the law in one line |
| How it works | 2 to 6 % | "You see, ...": two or three quick examples |
| Rule or limit | 3 to 17 % | the one law, short enough to fit a sign |
| Odd detail | 16 to 21 % | the unexplained thing that seeds the twist |
| Narrator | 12 to 27 % | who is telling this, and their "worst" trait |
| Cost and keepsake | 27 to 40 % | how others treat them; a parent's saying or object |
| Turn | 34 to 43 % | "Then came ...": the event starts, past tense from here |
| Everyone fails | 45 to 62 % | the strong ones try and fail, one by one |
| Reframe | 58 to 73 % | what the law really meant; the trait is the tool |
| The act | 62 to 90 % | short physical beats, first try falls short, then success |
| Coda | last 4 to 8 % | present tense, the new normal, the callback joke |

## Shots
- About 35 cuts per minute. Shot length: mean 1.65 s, median 1.43 s, range 0.4 to 3.1 s. A 2-minute world story is therefore about 70 to 80 shots; plan the beat table in the 11 story parts and reuse sets across them.
- A new shot starts on the first word of nearly every sentence. Extra cuts land on a clause start or on a punchline word.
- Fast sections (the rule, reveals): 0.4 to 1 s per shot. The big event: 2 to 3 s per shot, with the energy coming from effects and camera shake inside the shot.
- Only two kinds of transition exist: a hard cut, and a whip pan (the camera is already swinging as the new shot starts). No fades or dissolves.

## Captions (applied automatically; write the script normally)
- One word on screen at a time, switching on the frame the word is spoken, held through pauses.
- Shown lowercase, even at sentence starts, with punctuation removed except apostrophes.
- Capitals only for "I" and for names. List names in `story.json` under `"names"`.
- Write numbers the way they should be read aloud; if you want digits on screen, write digits in the script and make sure the narrator reads them as one word.

## Sound
- Voice on top, a sustained drumless music bed about 7 dB under it, no beat for the cuts to follow.
- Voice and music stop dead at the last word, and the picture holds silently for about one second. The build does this for you. In a world story the last word ends a finished sentence; in a time-travel comedy it is mid-sentence.

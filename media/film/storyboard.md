# Storyboard

59 seconds, 1920x1080, 60 frames a second.

The idea: the circles that people draw in reviews pile up and become the mop, which draws them from then on. Everything
is a drawing, traced again 7.5 times a second, so the lines shiver. Text stays still, and so does the maze: a whole screen
that shivers makes people dizzy. Red is only ever code that's wrong.

The film is a song: 120 beats a minute in D and at the end in E, two seconds a bar, and everything that
happens lands on a beat. Two voices hum it. The author of the code is low, and always gets the last note of the tune wrong. The mop is high, and gets it right.

| Bars | Part | What it does |
|---|---|---|
| 1-7 | Verse | The author hums the tune, then gets its end wrong at each red line. Every circle is a step up. They become the mop, which comes in with the tune. |
| 8-15 | Answer | Nobody hums while the rule is written, only chords. The author gets it wrong again. The mop asks "hm?", explains it with another tune, and hums it right. Then the author can too, and the mop joins in. |
| 16-20 | Bridge | Compose and SwiftUI: other chords, quick question and answer. |
| 21-22 | Break | By hand it's another tune, low and on tiptoe, that doesn't get to its end. The mop sighs. |
| 23-29 | Finale | The run through the million lines, the whole tune together and a whole step higher, and the last note when the mop sits down. |

Under it: long soft chords, quiet snaps on two and four, wood for what matters. No strings, no bass. The mop bobs to every
note that it hums.

Soft keys clack in the background wherever something is typed, in time. Code has colours: words that connect things are green,
what stands in quotes is blue-green, names are dark. mop has no official colours for rules, so these are the film's.

Times are without the quarter second of air at the start (`LEAD`).

Words come first: they are as big as the picture allows, and key words (in **bold** here) get a marker behind them, or a
red squiggle for "same mistakes".

| Time | Words | Picture |
|---|---|---|
| 0.0 | **Coding agents** write a lot of code. | Bars of code, line by line |
| 2.4 | They keep making the **same mistakes**. | The same red squiggle, three times |
| 6.0 | Someone finds one in **review**. / And another. / And another. | Circles by hand, which stay |
| 10.2 | mop is a tool that **remembers**. | The circles fall, tangle, and become the lines of the mop |
| 14.0 | A mistake becomes **a rule**. | Three conditions are typed |
| 17.0 | An agent writes it, **you approve**. | A tick |
| 20.0 | mop **finds** code that breaks it. | A strand for each condition |
| 24.0 | It says **why**. | The reason, and red that drips |
| 27.0 | And **the agent fixes it**. | A cursor fixes it, the mop wipes the floor |
| 30.0 | **Compose**: a ripple that spills out. | `compose.clip-before-clickable` |
| 34.0 | **SwiftUI**: a field that loses focus. | `swiftui.no-new-id`: the cursor falls out at every letter |
| 40.0 | Searching **by hand** is slow. | One pencil line in a maze of code finds one cherry of seven. The mop gets bored. |
| 44.0 | A million lines in about **half a second**. | The maze is a small part of a big one, and the mop runs through it in real time. From "Speed" in mop's README: 1,112,000 lines in 0.44 s. |
| 48.0 | For **Kotlin and Swift** teams, / or just **one person**. | Five threads hold it, four let go |
| 52.0 | mop / Checks what coding agents write against **your rules**. | It writes its name and sits down after it |

The two examples were checked with mop 0.1.5, which reports both.

The big maze and the way through it come from `tools/field.py`; another number after it gives another maze.

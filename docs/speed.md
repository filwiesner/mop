# Speed

A full check with mop 0.1.4 and the general rules, on an Apple M5 Pro:

| Project | Language | Lines | Time | Memory |
|---|---|---|---|---|
| [Now in Android](https://github.com/android/nowinandroid) | Kotlin | 31,000 | 0.04 s | 19 MB |
| [Ice Cubes](https://github.com/Dimillian/IceCubesApp) | Swift | 45,000 | 0.09 s | 31 MB |
| [Wikipedia for iOS](https://github.com/wikimedia/wikipedia-ios) | Swift | 283,000 | 0.36 s | 74 MB |
| [DuckDuckGo for Android](https://github.com/duckduckgo/Android) | Kotlin | 1,112,000 | 0.44 s | 193 MB |

These are medians of 11 runs, without the time to fetch the rules, which happens at most once an hour. `mop` uses up to
six cores. On a small CI machine with two, the largest one takes 2.1 s.

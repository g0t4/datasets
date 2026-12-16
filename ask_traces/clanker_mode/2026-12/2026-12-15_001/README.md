qwen4 finding the unis for my cut tool in screenpal that I cannot recall what they meant! nailed it

## Review

Qwen recovered from two `@rg` failures and a literal `head;` in Xonsh.
It traced the button labels to zoom-2 pixels of padding **per edge**.
The interesting failure came after it had all the evidence.

Sequences 32 and 35 show that zoom 2 uses 3 pixels/frame at 25 frames/second,
or 75 pixels/second. The measurement comment swaps the units. In sequence 43
the zoom-2 1080p column gets the arithmetic right, then the summary contradicts it.

| Label | Frames per edge | Seconds per edge |
| --- | ---: | ---: |
| 10 | 3.33 | 0.133 |
| 15 | 5 | 0.200 |
| 20 | 6.67 | 0.267 |
| 25 (hypothetical) | 8.33 | 0.333 |
| 30 | 10 | 0.400 |

These are nominal values before frame rounding for an interior silence.
Zoom 3 doubles both padding and pixels/frame, preserving duration. The code
shown gives no basis for halving durations at 4K. The search found no
`CUT_25` constant, though the parser accepts numeric suffixes.

A useful check for future reviews is to follow one example through every
representation. At zoom 3, CUT_30 gives 60 pixels / 6 pixels per frame =
10 frames = 0.4 seconds per edge, just as at zoom 2.

## User feedback

The timing summary felt off, but Qwen answered the question Wes cared about.
The button labels specify pixels of padding per edge at zoom 2, and the
conversion he wanted to remember was 3 pixels per frame at that zoom.

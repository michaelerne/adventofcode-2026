# Advent of Code 2026

Python solutions for all 12 days. Solving all 23 parts took a median of **277.2 ms** per input set, with the middle 50% of runs between **262.3 and 289.4 ms**. [Day 9](day_09.py) accounted for **75.4%** of solver time in a typical run.

## Solutions and runtimes

Times are medians over 315 samples per part, 105 from each input set. Totals use the sum of part times within each round, so the displayed medians may not add up. Day 12 has only Part A.

| Day | Approach | Part A | Part B | Total |
| --- | --- | ---: | ---: | ---: |
| [01 · Dusty Shed](day_01.py) | Rank IDs by frequency with a `Counter` and multiply the top or bottom three. | 179 µs | 171 µs | 353 µs |
| [02 · Fulminating Farmland](day_02.py) | Count laps on a six-color cycle and derive the longest route from the earliest color present. | 36.1 µs | 314 ns | 36.5 µs |
| [03 · Foggy Forest](day_03.py) | Shift a bit grid to count axis-aligned and rotated squares of trees. | 348 µs | 15.7 ms | 16.0 ms |
| [04 · Perilous Pier](day_04.py) | Rule out barcode periods using divisor masks and shifts of color masks. | 1.26 ms | 1.67 ms | 2.92 ms |
| [05 · Rhythmic Factory](day_05.py) | Find reachable microwave settings by breadth-first search, capped at three presses or four digits. | 17.5 µs | 8.44 ms | 8.45 ms |
| [06 · Obscured Airfield](day_06.py) | Trace wires to the grid center and use two anchors to locate light 2026. | 1.06 ms | 988 µs | 2.07 ms |
| [07 · Lava Flows](day_07.py) | Follow clues recursively for `SHOVEL` and use sparse elimination for `X`. | 417 µs | 1.43 ms | 1.86 ms |
| [08 · Word Pass](day_08.py) | Use triangular numbers to trace password characters back to the seed. | 10.2 µs | 19.7 µs | 30.0 µs |
| [09 · Peaceful Parlor](day_09.py) | Deduce forced connections and backtrack to form a single loop. | 72.0 ms | 135.5 ms | 208.6 ms |
| [10 · Icy Expanse](day_10.py) | Match robots to shelters and prune the broadcast search with bounds for robot pairs. | 1.06 ms | 20.6 ms | 21.8 ms |
| [11 · Sprawling Warehouse](day_11.py) | Simulate item 2026 and work backward through intervals to count its possible locations. | 67.2 µs | 229 µs | 298 µs |
| [12 · Unfathomable Workshop](day_12.py) | Find door distances with BFS and combine them with Dijkstra’s algorithm at each depth. | 13.4 ms | — | 13.4 ms |
| **All 12 days** | | **90.1 ms** | **185.5 ms** | **277.2 ms** |

## Benchmarks by input

Median solve times were **259.1 ms** for input 1, **276.0 ms** for input 2 and **290.4 ms** for input 3. Day 10B showed the largest relative difference between inputs. Its median was **42% higher** on input 3 than on input 1 (23.6 ms versus 16.6 ms).

<details>
<summary>Show all part and day timings by input</summary>

Each cell gives the **median** followed by the **25th–75th percentiles** in parentheses, based on 105 samples per input. Bold rows show totals.

| Part | Unit | Input 1 | Input 2 | Input 3 |
| --- | :---: | ---: | ---: | ---: |
| 01A | µs | 178 (172–189) | 178 (170–184) | 183 (176–190) |
| 01B | µs | 173 (167–184) | 167 (160–176) | 174 (168–183) |
| **Day 01** | µs | **353 (341–371)** | **347 (335–363)** | **359 (347–375)** |
| 02A | µs | 35.8 (34.6–37.8) | 36.5 (35.6–39.3) | 35.6 (34.5–37.9) |
| 02B | ns | 317 (306–333) | 312 (303–328) | 313 (304–331) |
| **Day 02** | µs | **36.1 (34.9–38.2)** | **36.9 (35.9–39.6)** | **35.9 (34.8–38.2)** |
| 03A | µs | 343 (332–360) | 350 (336–366) | 348 (336–369) |
| 03B | ms | 15.7 (15.2–16.3) | 15.7 (15.3–16.2) | 15.8 (15.3–16.4) |
| **Day 03** | ms | **16.0 (15.6–16.6)** | **16.0 (15.6–16.6)** | **16.1 (15.6–16.7)** |
| 04A | ms | 1.23 (1.17–1.33) | 1.30 (1.21–1.37) | 1.23 (1.16–1.36) |
| 04B | ms | 1.70 (1.66–1.78) | 1.57 (1.52–1.72) | 1.69 (1.63–1.75) |
| **Day 04** | ms | **2.96 (2.86–3.10)** | **2.86 (2.78–3.07)** | **2.93 (2.84–3.08)** |
| 05A | µs | 16.7 (16.3–17.8) | 18.3 (17.5–19.3) | 17.2 (16.8–18.0) |
| 05B | ms | 8.35 (8.13–8.67) | 8.31 (8.07–8.59) | 8.57 (8.42–8.93) |
| **Day 05** | ms | **8.36 (8.15–8.68)** | **8.33 (8.09–8.60)** | **8.59 (8.44–8.94)** |
| 06A | ms | 1.06 (0.97–1.18) | 1.07 (0.97–1.13) | 1.06 (0.96–1.17) |
| 06B | µs | 979 (939–1041) | 976 (946–1035) | 997 (968–1087) |
| **Day 06** | ms | **2.08 (1.97–2.20)** | **2.06 (1.94–2.16)** | **2.07 (1.97–2.22)** |
| 07A | µs | 415 (400–439) | 418 (405–439) | 417 (396–445) |
| 07B | ms | 1.41 (1.37–1.50) | 1.46 (1.41–1.53) | 1.43 (1.38–1.53) |
| **Day 07** | ms | **1.83 (1.79–1.91)** | **1.90 (1.82–1.99)** | **1.85 (1.79–1.95)** |
| 08A | µs | 10.3 (10.0–11.2) | 10.3 (9.9–11.2) | 10.1 (9.7–11.2) |
| 08B | µs | 19.2 (18.7–21.7) | 20.2 (19.5–22.4) | 19.4 (18.3–21.7) |
| **Day 08** | µs | **29.7 (28.9–32.7)** | **30.8 (29.8–33.0)** | **29.5 (28.2–31.8)** |
| 09A | ms | 67.7 (64.2–71.8) | 76.3 (73.4–81.0) | 71.4 (68.0–75.0) |
| 09B | ms | 126.0 (122.4–130.6) | 132.1 (127.2–136.9) | 148.8 (143.9–155.3) |
| **Day 09** | ms | **195.4 (186.3–202.1)** | **207.8 (199.6–216.5)** | **219.6 (212.2–230.1)** |
| 10A | ms | 1.07 (0.99–1.16) | 1.08 (1.00–1.19) | 1.03 (0.97–1.14) |
| 10B | ms | 16.6 (16.0–17.3) | 20.6 (19.9–22.4) | 23.6 (22.7–25.5) |
| **Day 10** | ms | **17.6 (17.0–18.5)** | **21.7 (20.9–23.6)** | **24.6 (23.7–26.7)** |
| 11A | µs | 69.5 (66.3–73.3) | 62.5 (59.3–66.0) | 68.7 (65.7–73.3) |
| 11B | µs | 227 (220–236) | 212 (204–223) | 242 (235–253) |
| **Day 11** | µs | **298 (289–310)** | **277 (265–287)** | **311 (304–325)** |
| **Day 12 (A)** | ms | **13.4 (13.1–13.9)** | **13.3 (13.0–13.7)** | **13.5 (13.1–13.9)** |
| **All 23 parts** | ms | **259.1 (249.1–269.0)** | **276.0 (265.9–286.0)** | **290.4 (282.1–303.5)** |

</details>

### Method

- **Environment** · AMD Ryzen 9 7950X3D, Windows 11 Pro, CPython 3.14.7, December 18, 2026.
- **Sampling** · Five fresh Python processes ran one at a time with different hash seeds. Each ran 3 warm-up rounds and 21 measured rounds. Each round shuffled all 36 combinations of day and input.
- **Timing** · `perf_counter_ns()` measured each solver with its input already in memory. Times include parsing and exclude imports, downloads, file access and answer checks. Fast parts ran in batches of 5 to 5,000 calls, with elapsed time divided by the call count.

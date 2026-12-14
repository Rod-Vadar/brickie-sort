# Brickie Sort

**Modern cryptography. Ancient tools. Just bricks.**

An exploration of integer factorisation using consecutive odd numbers and the rearrangement of bricks.

The separate [Film Strip Explorer](research-v4/FILM-STRIP-EXPLORER.md) is an interactive way to visualise factorisation. It displays two strips whose block boundaries mark square numbers. Shift one strip by a number and look for an alignment: the difference and sum of the two square roots give a pair of factors. For example, shifting by 15 produces an alignment at 16: `4² − 1² = (4 − 1)(4 + 1) = 3 × 5`. The explorer is a visual research tool; it does not establish a faster general factorisation method.

**The mathematical problem behind RSA can be demonstrated using a pile of bricks and rules that a bricklayer could have followed centuries before computers existed.**

![An irregular pile becomes a rectangular wall](images/brickie_hero.svg)

## Engineering overview

This repository combines a mathematical visualisation with an experimental Python factorisation implementation. It includes a command-line interface, mathematical derivations, automated tests, research variants and performance experiments.

**Quick start** (Python 3.7 or later; core implementation has no external dependencies):

```console
python brickie_sort.py --demo
python -m unittest -v
```

Explore the [mathematical proof](MATHEMATICS.md) or the related [Film Strip Explorer desktop application](https://github.com/Rod-Vadar/film-strip-explorer). This is exploratory research, not a claim of a faster general factorisation algorithm.

## The Brickie and the Devil

![A thoughtful bricklayer and a mischievous Devil face a wonky pile of bricks](images/brickie_devil_story.svg)

Many hundreds of years ago, long before computers, calculators and modern encryption, there lived a humble bricklayer.

He was not a mathematician. He knew nothing of algebra, prime numbers or square roots. But he knew his bricks.

One evening, as the bricklayer was finishing his day's work, the Devil appeared before him.

“I have a challenge for you,” said the Devil, pointing towards a large, disorderly pile of bricks.

“You must build me a perfectly rectangular wall using every single brick. No bricks may be left over, and the wall must be more than one brick high and more than one brick wide.”

The Devil smiled.

“You may not count the total number of bricks beforehand.”

The bricklayer scratched his head, looked at the pile and quietly accepted the challenge.

He began by placing a single brick on the ground. Beside it, he built a stack of three bricks. Then five, then seven, then nine.

Each new stack was two bricks taller than the previous one.

Eventually, he found that he did not have enough loose bricks to build the next stack.

The Devil laughed.

“Giving up already?”

But the bricklayer simply dismantled his smallest stack and returned its bricks to the loose pile. If he still did not have enough, he dismantled the next smallest stack.

Whenever he had enough bricks, he built the next taller stack.

He repeated this simple process, always building taller odd-numbered stacks and recycling the smallest ones when necessary.

The Devil watched impatiently.

Then something remarkable happened.

The bricklayer placed his last loose brick onto a stack.

There were no bricks left over.

Standing before him were three stacks containing 27, 29 and 31 bricks.

The bricklayer took two bricks from the tallest stack and placed them on the shortest.

Before the astonished Devil stood a perfectly rectangular wall.

Three bricks wide. Twenty-nine bricks high.

Not a single brick wasted.

The Devil stared at the wall.

“What clever mathematics did you use to solve my challenge?”

The bricklayer smiled.

**“Mathematics? I'm just a brickie.”**

And with that, the Devil disappeared.

## From bricks to modern cryptography

Without knowing the original number of bricks, performing division or calculating a square root, the bricklayer had discovered that:

**87 = 3 × 29**

He had performed integer factorisation.

Centuries later, the difficulty of factoring very large integers would become one of the mathematical foundations of modern RSA cryptography.

The humble bricklayer's method does not offer a practical means of breaking modern encryption. Its underlying mathematics is related to Fermat's difference-of-squares factorisation.

But it demonstrates something rather lovely: a mathematical problem associated with modern digital security can be explored using nothing more than a pile of bricks and a few simple rules.

**Modern cryptography. Ancient tools. Just bricks.**

The illustration above is decorative; the diagrams below show exact brick counts.

![An irregular pile of 87 bricks](images/brickie_87_pile.svg)

## The physical method

1. Build stacks of heights 1, 3, 5, 7, … in order, using bricks from the loose pile.
2. If there are too few loose bricks for the next stack, take apart the smallest remaining stack and return its bricks to the pile. Repeat until the next stack can be built.
3. Build that stack and continue. Stop as soon as no bricks remain loose.
4. Equalise the remaining stack heights by moving bricks between them. Their number and common height are a factor pair.

Every brick stays either in a stack or in the loose pile. The physical steps need no knowledge of the total, algebra, division, or square roots. They work for every odd composite number in theory. For an odd prime they finish with one stack: a valid **1 × N** factorisation, but no wall with more than one row and column.

## The 87-brick example

Each SVG brick represents one brick. The text diagrams use labels instead of individual bricks. Every stage contains 87 bricks.

![Odd stacks totalling 81 bricks, with six loose bricks](images/brickie_87_initial_stacks.svg)

```text
Original pile:              [ loose bricks: 87 ]

Build odd stacks:           [1] [3] [5] [7] [9] [11] [13] [15] [17]
                            stacked: 81             loose: 6
                            81 + 6 = 87

Recycle 1, 3, 5, 7:        [9] [11] [13] [15] [17]  +  loose: 22
                            stacked: 65             65 + 22 = 87
Build the next stack:       [9] [11] [13] [15] [17] [19] + loose: 3
                            stacked: 84             84 + 3 = 87
```

Continue recycling and building. The “loose before” column includes bricks recovered in that row; “stacked after” includes the newly built stack.

<details>
<summary>See the first recycling and building steps</summary>

![Recycling the smallest stack changes the loose pile from six to seven](images/brickie_87_recycling_step1.svg)

![After recycling four stacks, 22 loose bricks allow a stack of 19 to be built](images/brickie_87_recycling_step2.svg)

</details>

| Recycled stacks | Loose before building | New stack | Loose after | Stacked after | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1, 3, 5, 7 | 22 | 19 | 3 | 84 | 87 |
| 9, 11 | 23 | 21 | 2 | 85 | 87 |
| 13, 15 | 30 | 23 | 7 | 80 | 87 |
| 17, 19 | 43 | 25 | 18 | 69 | 87 |
| 21 | 39 | 27 | 12 | 75 | 87 |
| 23 | 35 | 29 | 6 | 81 | 87 |
| 25 | 31 | 31 | 0 | 87 | 87 |

```text
Final odd stacks:           [27] [29] [31]     loose: 0
                            27 + 29 + 31 = 87

Move two bricks from the tallest stack to the shortest:

Finished wall:              [29] [29] [29]     loose: 0
                            29 + 29 + 29 = 87
                            3 columns × 29 bricks high
```

The wall has **3 × 29 = 87** bricks. The bracketed labels represent whole stacks, rather than pictures drawn to scale.

![Final odd stacks of 27, 29 and 31 bricks](images/brickie_87_final_sequence.svg)

![Two bricks move from the stack of 31 to the stack of 27, making three equal stacks of 29](images/brickie_87_equalised_wall.svg)

<details>
<summary>See the entire process at a glance</summary>

![Overview of pile, odd stacks, recycling, final stacks and wall](images/brickie_87_overview.svg)

</details>

## Why it works

The first *n* positive odd numbers add up to *n*². A run of consecutive odd stacks is therefore the difference between two squares: **N = b² − a² = (b − a)(b + a)**. The number of stacks is b − a, and their average height is b + a.

In the example, **13² + 87 = 16²**. The three odd numbers after the first 13 and up to the first 16 are 27, 29 and 31. Their count is 16 − 13 = 3 and their average is 16 + 13 = 29. This is mathematically related to **Fermat's difference-of-squares factorisation**. The complete proof and termination argument are in [MATHEMATICS.md](MATHEMATICS.md).

![A 13 by 13 square and 87 additional unit squares make a 16 by 16 square](images/brickie_87_squares.svg)

## The connection to cryptography

Integer factorisation means finding whole numbers that multiply to give a given number. RSA uses a large number constructed from prime factors; the practical difficulty of factoring suitable large numbers is central to its security. Brickie Sort makes the factorisation problem visible with bricks. It is an educational demonstration, not a practical way to factor cryptographic semiprimes: the required time and physical resources make those inputs infeasible.

## Current context — 6 December 2026

On 5 December 2026, [OpenAI](https://openai.com/index/joint-statement-recent-advances-cryptography/) and [Anthropic](https://www.anthropic.com/news/joint-statement-cryptography) said their researchers, testing unreleased AI models, had separately found mathematical weaknesses in some cryptography. The companies said the findings were not an immediate public threat and did not affect NIST's post-quantum standards; they did not publish their methods. [Associated Press coverage](https://apnews.com/article/ai-artificial-intelligence-encryption-security-anthropic-openai-bd8ee8d5cfe695f147b2acd85f62b592) independently reported the announcement. The joint statement also says these findings are separate from Anthropic's published lattice-cryptography research.

The reported discoveries are the companies' account; their undisclosed details cannot be independently assessed from the statement. Speculation about which systems are affected is not confirmation that RSA-2048 has been broken. Brickie Sort has no claimed connection to those undisclosed findings.

## Python implementation

Python 3.7 or later is required; no external packages are needed.

```console
python brickie_sort.py
python brickie_sort.py --demo
python -m unittest -v
```

Enter an odd integer greater than one. The CLI reports factors, counters, the sequence, actual iterations and elapsed search time. Long sequences are abbreviated; `--demo` prints every physical step and is intended for small inputs. Press Ctrl+C to interrupt. Even numbers and invalid inputs are rejected.

```python
from brickie_sort import factor
result = factor(87)
print(result.factors)  # (3, 29)
print(result.lower, result.upper, result.iterations)
```

The reference loop uses two cumulative odd-number sums, counters and comparisons, without multiplication, division, square roots or floating point in the search. Exact multiplication verifies the result afterwards. The first pair found is the closest pair; its factors need not themselves be prime.

## Experimental v3: filtering candidate walls

[`brickiev3.py`](brickiev3.py) is a separate, experimental implementation for Python 3.10 or later. It keeps the connection to the brick-wall picture, but uses square roots, division and modular arithmetic to search much faster for suitable inputs. The original [`brickie_sort.py`](brickie_sort.py) and its physical and mathematical explanation remain the reference demonstration.

For an odd number, v3 searches for **N = b^2 - a^2**. A possible value of *b* can work only if **b^2 - N** is a perfect square. Instead of checking every value individually, v3 first rules out many impossible values:

- **Modular masks:** A remainder is what is left after division. For each chosen modulus, a mask marks which remainders of *b* could make *b^2 - N* a square. Passing a mask is necessary, but does not by itself prove the answer is a square.
- **Adaptive mask selection:** The program selects rules based on the input and the chunk size, using a heuristic that balances filtering against a budget for stored residues. The choices are not proven optimal. `--fixed` uses predefined rules instead.
- **Mask compression:** If a rule made for a larger modulus repeats with a shorter period, v3 stores that repeating pattern once. It computes the stronger rule first, so compression does not replace it with a potentially weaker test.
- **Simultaneous bitwise filtering:** The Chinese Remainder Theorem (CRT) combines coprime rules into two periodic wheels. V3 packs wheel and extra-mask positions into bits, then uses bitwise AND to filter a window of candidates together. Only surviving positions need an exact square-root check. The packed representation uses memory proportional to one wheel period; large wheel periods can consume substantial memory.

The physical rearrangement of consecutive odd stacks is Brickie Sort's presentation of the problem. Fermat's difference-of-squares factorisation, modular sieving and the CRT are established mathematical techniques; v3 applies them rather than claiming to invent them. The v3 search is experimental and is not a claim of superior performance over established factorisation algorithms or a method for breaking RSA.

```console
python brickiev3.py 87
python brickiev3.py 10097063 --span 100000 --trial-limit 2
python brickiev3.py --self-test
python brickiev3.py --help
```

By default, v3 searches a bounded range; `--span`, `--offset` and `--chunk` control that search, and `--full` requests the entire remaining range, which can take an extremely long time. Small factors and perfect squares are checked first. A search that finds no pair in its requested range is not a primality proof. The filters yield candidates in wheel order, not necessarily increasing order, so for numbers with multiple factor pairs v3 can return a valid pair other than the closest. Returned factors are not certified prime. `--scalar` selects the scalar filtering engine for comparison.

### Earlier experimental versions

The earlier [masked V1](experimental/brickie_v1_masked.py) and [adaptive V2](experimental/brickiev2.py) are included for comparison. They are separate from the original brick-based reference implementation. To run their existing checks, or compare all three versions on the same bounded range:

```console
python experimental/brickie_v1_masked.py --self-test
python experimental/brickiev2.py --self-test
python experimental/benchmark_versions.py 624812214035857151529039098797 --span 100000000 --chunk 100000000 --repeats 3
```

The comparison reports individual times, medians, settings and whether a factor was found. It includes setup time; an unfinished bounded search is not a full factorisation. V1 defaults to the 30-digit example when no number is supplied, so specify a small number (for example `87`) for a quick demonstration.

### One laptop benchmark

For the same 30-digit semiprime, **N = 624812214035857151529039098797**, the author reports completed runs of 1394.8242 seconds for V1, 600.2035 seconds for V2, and 162.9586 seconds for V3. V3 was **8.56 times faster than V1 on this particular benchmark**, calculated as 1394.8242 / 162.9586. This single-input comparison does not establish performance against established factorisation algorithms. See [BENCHMARKS.md](BENCHMARKS.md) for details and limitations.

## Benchmarks and limitations

The search can be extremely slow for large inputs, particularly primes and numbers with widely separated closest factors. Its worst case takes O(N) counter increments for input N, with additional arbitrary-precision arithmetic costs. The physical demonstration also stores and prints stacks. See [BENCHMARKS.md](BENCHMARKS.md) for actual measurements and how to reproduce them.

## Authorship and references

The author has investigated integer factorisation personally for approximately 30 years; Brickie Sort emerged later in that investigation. Its distinctive presentation is the physical redistribution of consecutive odd numbers, accessible without formal mathematical training. No mathematical novelty, historical priority, superior performance or cryptographic breakthrough is claimed. **No claims are being made. The method simply works.** See [HISTORY.md](HISTORY.md).

The whole project, including the code, story and illustrations, is released under the [MIT License](LICENSE). The public author and copyright holder is Rod-Vadar.

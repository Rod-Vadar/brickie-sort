# Reference benchmarks

These are single observed runs of `factor` using `time.perf_counter()`, not performance guarantees. Timings include result creation and exact verification; demonstration and console output are excluded. Small timings are especially sensitive to system activity and timer resolution. Iterations count individual counter increments. Run on Python 3.14.3, Windows, Intel64 Family 6 Model 142 Stepping 10, GenuineIntel (the more specific processor model was unavailable).

| Input | Factors found | Iterations | Seconds |
| ---: | ---: | ---: | ---: |
| 87 | 3 × 29 | 29 | 0.000045 |
| 899 | 29 × 31 | 31 | 0.000035 |
| 10,403 | 101 × 103 | 103 | 0.000075 |
| 100,160,063 | 10,007 × 10,009 | 10,009 | 0.007770 |
| 100,003 | 1 × 100,003 | 100,003 | 0.054911 |
| 100,001 | 11 × 9,091 | 9,091 | 0.003669 |
| 99,991 | 1 × 99,991 | 99,991 | 0.047255 |

The close-factor examples need far fewer iterations than similarly sized primes. The worst case is O(N) counter increments for input N, with increasing arbitrary-precision arithmetic costs as N grows. Large numbers with widely separated closest factors can therefore take an extremely long time. Results depend on Python, hardware, and system load.

To reproduce on your machine, run this from the project directory:

```python
import platform
from time import perf_counter
from brickie_sort import factor

print(platform.python_version(), platform.processor())
for n in (87, 899, 10403, 100160063, 100003, 100001, 99991):
    start = perf_counter()
    result = factor(n)
    elapsed = perf_counter() - start
    print(n, result.factors, result.iterations, f"{elapsed:.6f}")
```

## Reported laptop comparison: experimental versions

The author reports these completed single runs on the same laptop and the same 30-digit semiprime, **N = 624812214035857151529039098797**. These are the author's supplied measurements; they were not rerun for this publication review.

| Version | Elapsed time (seconds) |
| --- | ---: |
| V1 | 1394.8242 |
| V2 | 600.2035 |
| V3 | 162.9586 |

For this particular input and those runs, V3 took about **8.56 times less time** than V1 (1394.8242 / 162.9586). This is one comparison, not evidence of a general speedup or of performance against established factorisation algorithms. Exact commands, settings, hardware details and timing boundaries for these runs were not supplied; they are needed to independently reproduce the timings. Earlier masked and v2 implementations are now included in `experimental/`. The exact file revisions, commands and settings used for the reported timings have not yet been confirmed.

The supplied factor pair is 683914725103817 x 913582046271941; multiplication confirms that it equals N. V3's `--self-test` checks a small interval around this known factor alignment, in both fixed and adaptive modes, and compares packed and scalar filters. That is a correctness check of a known region, not a rerun of the full benchmark. The timings above are distinct from the reference-loop measurements in the first table.

### Repeating a bounded comparison

Run the following to compare V1, V2 and V3 on the same initial range, including setup time and three repetitions:

```console
python experimental/benchmark_versions.py 624812214035857151529039098797 --span 100000000 --chunk 100000000 --repeats 3
```

The JSON output records each time, median, Python version, platform, factors found, filter counts and next offset. This short range is not the complete factorisation and must not be compared directly with the completed-run timings above. A single short run can be dominated by setup and system activity. Vary the input and factor sizes, factor gaps, search span and chunk size, and repeat runs before drawing performance conclusions.

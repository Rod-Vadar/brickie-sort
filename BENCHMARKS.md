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

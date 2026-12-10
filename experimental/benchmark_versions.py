"""Compare three Brickie sieve versions on the same bounded search.

This measures search() including mask setup. It does not benchmark ECM, and a
bounded search that finds no factors is not a completed factorisation.
"""
import argparse
import json
import platform
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import brickiev3
import brickie_v1_masked
import brickiev2


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('number', type=int)
    parser.add_argument('--span', type=int, default=100_000_000)
    parser.add_argument('--chunk', type=int, default=100_000_000)
    parser.add_argument('--offset', type=int, default=0)
    parser.add_argument('--trial-limit', type=int, default=97)
    parser.add_argument('--repeats', type=int, default=3)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error('--repeats must be positive')
    report = {'input': args.number, 'span': args.span, 'chunk': args.chunk,
              'offset': args.offset, 'trial_limit': args.trial_limit,
              'repeats': args.repeats, 'python': platform.python_version(),
              'platform': platform.platform(), 'processor': platform.processor(),
              'note': 'Times include mask setup; bounded results may be incomplete.',
              'versions': {}}
    for name, module in (('v1', brickie_v1_masked), ('v2', brickiev2), ('v3', brickiev3)):
        timings, outcomes = [], []
        for _ in range(args.repeats):
            start = time.perf_counter()
            pair, hits, tests, next_offset = module.search(
                args.number, span=args.span, offset=args.offset,
                trial_limit=args.trial_limit, chunk=args.chunk, progress=False)
            elapsed = time.perf_counter() - start
            if pair is not None and (pair[0] <= 1 or pair[0] * pair[1] != args.number):
                raise ArithmeticError(f'{name} returned invalid factors: {pair}')
            timings.append(elapsed)
            outcomes.append({'pair': pair, 'wheel_hits': hits, 'exact_tests': tests,
                             'next_offset': next_offset})
        report['versions'][name] = {'seconds': timings,
                                    'median_seconds': statistics.median(timings),
                                    'outcomes': outcomes}
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()

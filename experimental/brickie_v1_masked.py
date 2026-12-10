"""Brickie Sort - experimental compact-mask / perimeter edition.

Python 3.10+; no third-party libraries required.

The Brickie identity for a sequence of k consecutive positive odd numbers is
    N = k * (first_odd + k - 1).
For an odd factor pair p <= q, the same rectangle can be described by
    a = (q - p) // 2, b = (q + p) // 2, N = b*b - a*a.
We search b (one quarter of the rectangle perimeter), using modular masks
and two small CRT wheels to skip impossible positions.

This is an experimental implementation of established Fermat/modular sieve
ideas, not a general fast factoring algorithm. It does not use known factors,
ECM, Pollard p-1, or quaternion counts during its search.
"""

from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from math import gcd, isqrt
from time import perf_counter

# Change these defaults if running the file using the VS Code Run button.
DEFAULT_N = 624812214035857151529039098797
DEFAULT_SPAN = 1_000_000_000  # maximum b positions per run, unless --full
DEFAULT_TRIAL_LIMIT = 97
DEFAULT_CHUNK = 1_000_000_000

# Within and between the two wheels, moduli must be pairwise coprime.
# Prime powers are stronger tests than the corresponding primes, in some cases.
# These groups are a modest-memory starting configuration, not a proven optimum.
WHEEL_A = (256, 9, 5, 7, 11)
WHEEL_B = (13, 17, 19, 23, 29)
EXTRA_MODULI = (31, 37, 41, 43, 47, 53, 59, 61, 25, 49, 121, 169)


def ceil_sqrt(n):
    """Smallest integer b for which b*b >= n, with no floating point."""
    root = isqrt(n)
    return root + (root * root < n)


def allowed_mask(n, m):
    """Build a small table: mask[r] is 1 if r*r - N could be a square.

    Example: squares modulo 5 are only 0, 1, 4. If (b*b-N) % 5
    is not in that set, b cannot be an exact solution. The rule repeats
    every m positions. Passing the rule does NOT prove it is a square.
    Even very large N is reduced to a small remainder before building the table.
    """
    squares = {x * x % m for x in range(m)}
    n_mod = n % m
    return bytes((r * r - n_mod) % m in squares for r in range(m))


def build_wheel(n, moduli):
    """Combine small masks using the Chinese Remainder Theorem (CRT).

    Suppose r is an allowed remainder modulo M and s is an allowed remainder
    modulo m. A number with the first remainder is x = r + M*t.
    To satisfy the second remainder, t = (s-r)*inverse(M,m) modulo m.
    We generate only allowed combinations, never a full array of length M*m.
    """
    period, residues = 1, [0]
    for m in moduli:
        if gcd(period, m) != 1:
            raise ValueError('Wheel moduli must be pairwise coprime')
        allowed = [r for r, ok in enumerate(allowed_mask(n, m)) if ok]
        inverse = pow(period, -1, m)
        residues = [r + period * (((s-r)*inverse) % m)
                    for r in residues for s in allowed]
        period *= m
    return period, sorted(residues)


@dataclass
class TwoWheels:
    period_a: int
    residues_a: list
    period_b: int
    transformed_b: list
    inverse: int
    extra: list

    @classmethod
    def make(cls, n):
        ma, ra = build_wheel(n, WHEEL_A)
        mb, rb = build_wheel(n, WHEEL_B)
        if gcd(ma, mb) != 1:
            raise ValueError('The two wheel periods must be coprime')
        inv = pow(ma, -1, mb)
        # Transform and sort wheel B once. The list lets us jump directly
        # to entries within a requested interval using binary search.
        transformed = sorted(r * inv % mb for r in rb)
        # Extra masks are kept separate to avoid a gigantic combined wheel.
        # Apply the strongest individual masks first (smallest passing fraction).
        extra = [(m, allowed_mask(n, m)) for m in EXTRA_MODULI]
        extra.sort(key=lambda item: sum(item[1]) / item[0])
        return cls(ma, ra, mb, transformed, inv, extra)

    def intersection(self, low, high):
        """Yield b in [low, high] satisfying BOTH wheels.

        For each permitted residue r of wheel A, b = r + M*t.
        Wheel B requires t + r*inverse(M,K) to belong to its transformed
        residue list modulo K. Convert the interval for b into an interval
        for that shifted t, then use binary search to jump over rejected entries.
        We never materialise the combined wheel, nor walk every b in the range.

        The output need not be globally sorted: each residue of A is handled
        in turn. For an odd semiprime there is only one nontrivial factor pair.
        """
        M, K = self.period_a, self.period_b
        T = self.transformed_b
        if low > high or not T:
            return
        for r in self.residues_a:
            t_low = (low - r + M - 1) // M  # ceiling division
            t_high = (high - r) // M
            if t_low > t_high:
                continue
            shift = r * self.inverse % K
            u_low, u_high = t_low + shift, t_high + shift
            first_cycle, last_cycle = u_low // K, u_high // K
            for cycle in range(first_cycle, last_cycle + 1):
                origin = cycle * K
                i = bisect_left(T, u_low - origin)
                j = bisect_right(T, u_high - origin)
                for index in range(i, j):
                    t = origin + T[index] - shift
                    yield r + M * t

    def passes_extra(self, b):
        """Additional constraints must all pass, not just one of them."""
        for m, mask in self.extra:
            if not mask[b % m]:
                return False
        return True


def scan_interval(n, wheels, low, high, stop_at_factor=True):
    """Scan a bounded interval; return (factor pair, wheel hits, exact tests).

    Exact square roots are taken only after all modular filters pass.
    Python integers are exact even for very large input numbers.
    """
    pair, wheel_hits, exact_tests = None, 0, 0
    for b in wheels.intersection(low, high):
        wheel_hits += 1
        if not wheels.passes_extra(b):
            continue
        exact_tests += 1
        d = b*b - n
        if d < 0:
            continue
        a = isqrt(d)
        if a*a == d:
            p, q = b-a, b+a
            # Never report the trivial 1 x N rectangle as a factorisation.
            if 1 < p <= q < n and p*q == n:
                pair = (p, q)
                if stop_at_factor:
                    break
    return pair, wheel_hits, exact_tests


def search(n, span=DEFAULT_SPAN, offset=0, trial_limit=DEFAULT_TRIAL_LIMIT,
           chunk=DEFAULT_CHUNK, progress=True):
    """Find a nontrivial factor pair or report an incomplete bounded search.

    N is intended to be a positive odd semiprime. Small-factor checks and the
    square case are handled separately. The code also works for many other
    composite integers, but does not certify that returned factors are prime.
    offset is relative to ceil_sqrt(N), useful for resuming a bounded search.
    """
    if n < 4 or offset < 0 or trial_limit < 2 or chunk < 1 or (span is not None and span < 1):
        raise ValueError('Require N >= 4, offset >= 0, trial limit >= 2 and positive span/chunk')
    if n % 2 == 0:
        return (2, n//2), 0, 0, None
    root = isqrt(n)
    if root*root == n:
        return (root, root), 0, 0, None

    # Every possible odd short side up to trial_limit is excluded cheaply.
    # This also gives a stronger upper bound on the perimeter search.
    for d in range(3, min(root, trial_limit)+1, 2):
        if n % d == 0:
            return (d, n//d), 0, 0, None
    minimum_side = max(3, (trial_limit + 1) | 1)
    b_min = ceil_sqrt(n)
    if minimum_side > root:
        return None, 0, 0, None
    # For p <= sqrt(N), p + N/p decreases as p increases.
    # Hence b cannot exceed floor((minimum_side + N/minimum_side)/2).
    b_max = (minimum_side + n//minimum_side)//2
    low = b_min + offset
    high = b_max if span is None else min(b_max, low + span - 1)
    if low > high:
        return None, 0, 0, None

    start_time = perf_counter()
    wheels = TwoWheels.make(n)
    if progress:
        print(f'Wheel A: {len(wheels.residues_a):,} residues / {wheels.period_a:,}')
        print(f'Wheel B: {len(wheels.transformed_b):,} residues / {wheels.period_b:,}')
        print(f'Mask setup: {perf_counter()-start_time:.4f} seconds')
        print(f'Perimeter counter b: {low:,} to {high:,}')

    wheel_hits = exact_tests = 0
    for left in range(low, high+1, chunk):
        right = min(high, left+chunk-1)
        pair, hits, tests = scan_interval(n, wheels, left, right)
        wheel_hits += hits
        exact_tests += tests
                # Report progress every 25 blocks, or when finished.
        if progress and ((right - low + 1) % (25 * chunk) == 0
                         or pair or right == high):
            print(f'Block ending at offset {right-b_min:,}: '
                  f'{hits:,} wheel hits, {tests:,} exact tests, '
                  f'{perf_counter()-start_time:.3f}s total', flush=True)
        if pair:
            return pair, wheel_hits, exact_tests, None
    # No factor found in this interval is not proof that N is prime.
    next_offset = high-b_min+1 if high < b_max else None
    return None, wheel_hits, exact_tests, next_offset


def show_pair(n, pair):
    p, q = pair
    print(f'Factors: {p:,} x {q:,} = {n:,}')
    if p % 2 and q % 2:
        a, b = (q-p)//2, (p+q)//2
        print(f'Square counters: a = {a:,}; b = {b:,}')
        print(f'Brickie sequence: {q-p+1:,} ... {q+p-1:,} '
              f'({p:,} consecutive odd numbers, mean {q:,})')


def self_test():
    """Test wheel intersections against direct modular checks and known products."""
    for n, expected in [(87, (3, 29)), (899, (29, 31)),
                        (1009*10007, (1009, 10007)), (101*101, (101, 101))]:
        pair, _, _, _ = search(n, span=100_000, trial_limit=2, progress=False)
        assert pair == expected, (n, pair, expected)
        print(f'PASS factorisation: {n:,} -> {pair}')
    for n, low, high in [(87, 10, 10_000), (899, 30, 30_000),
                         (560000000000052700000000000867, 750000000000034-5000,
                          750000000000034+5000)]:
        wheels = TwoWheels.make(n)
        masks = [(m, allowed_mask(n, m)) for m in WHEEL_A+WHEEL_B+EXTRA_MODULI]
        expected = {b for b in range(low, high+1) if all(mask[b%m] for m, mask in masks)}
        actual = [b for b in wheels.intersection(low, high) if wheels.passes_extra(b)]
        assert len(actual) == len(set(actual)) and set(actual) == expected
        print(f'PASS mask intersection: N={n:,}, {len(actual):,} candidates')
    # A known 30-digit example, only a small interval around the known answer.
    # This verifies the filters do not discard the solution, not a blind search.
    n = 560000000000052700000000000867
    p, q = 700000000000051, 800000000000017
    assert p*q == n
    b = (p+q)//2
    assert scan_interval(n, TwoWheels.make(n), b-5000, b+5000)[0] == (p, q)
    print('PASS known 30-digit alignment (bounded region, not full factorisation)')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('number', nargs='?', type=int, default=DEFAULT_N)
    parser.add_argument('--span', type=int, default=DEFAULT_SPAN,
                        help='maximum number of perimeter positions in this run')
    parser.add_argument('--offset', type=int, default=0,
                        help='starting offset from ceil(sqrt(N)); useful for resuming')
    parser.add_argument('--chunk', type=int, default=DEFAULT_CHUNK)
    parser.add_argument('--trial-limit', type=int, default=DEFAULT_TRIAL_LIMIT)
    parser.add_argument('--full', action='store_true', help='search entire remaining range (may take extremely long)')
    parser.add_argument('--self-test', action='store_true')
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    start = perf_counter()
    print(f'N = {args.number:,}')
    pair, hits, tests, next_offset = search(args.number, None if args.full else args.span,
                                            args.offset, args.trial_limit, args.chunk)
    if pair:
        show_pair(args.number, pair)
    else:
        print('No nontrivial factor pair found in the requested range.')
        if next_offset is not None:
            print(f'To continue, use --offset {next_offset}')
    print(f'Wheel hits: {hits:,}; exact square tests: {tests:,}')
    print(f'Elapsed time: {perf_counter()-start:.4f} seconds')


if __name__ == '__main__':
    main()

"""Brickie Sort v3 - experimental adaptive packed-bit mask edition.

Python 3.10+; no third-party libraries required.

The Brickie identity for a sequence of k consecutive positive odd numbers is
    N = k * (first_odd + k - 1).
For an odd factor pair p <= q, the same rectangle can be described by
    a = (q - p) // 2, b = (q + p) // 2, N = b*b - a*a.
We search b (one quarter of the rectangle perimeter), using modular masks
and two adaptively selected CRT wheels to skip impossible positions.
V3 intersects packed binary windows before emitting exact-test candidates.

This is an experimental implementation of established Fermat/modular sieve
ideas, not a general fast factoring algorithm. It does not use known factors,
ECM, Pollard p-1, or quaternion counts during its search.
"""

from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from math import gcd, isqrt, log
from time import perf_counter

# Change these defaults if running the file using the VS Code Run button.
DEFAULT_N = 87
DEFAULT_SPAN = 1_000_000_000  # maximum b positions per run, unless --full
DEFAULT_TRIAL_LIMIT = 97
DEFAULT_CHUNK = 1_000_000_000
PROGRESS_SECONDS = 4.0  # report progress at most once every four seconds
MAX_WHEEL_B_RESIDUES = 250_000  # caps list entries, not exact memory in bytes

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


@dataclass(frozen=True)
class Mask:
    # source is the original modulus. period may be smaller after compression.
    prime: int
    source: int
    period: int
    bits: bytes
    count: int

    @property
    def density(self):
        return self.count / self.period


def compress_mask(n, prime, modulus):
    """Keep the exact stronger rule, but remove redundant repetitions.

    For example, a mask calculated modulo 256 may repeat every 16 entries.
    We must compute the 256 mask FIRST: a fresh modulo 16 test may be weaker.
    A prime-power period can only shrink to a smaller power of that prime.
    """
    bits = allowed_mask(n, modulus)
    period = modulus
    while period > 1:
        smaller = period // prime
        if bits != bits[:smaller] * prime:
            break
        bits = bits[:smaller]
        period = smaller
    return Mask(prime, modulus, period, bits, sum(bits))


def available_masks(n):
    """Collect distinct masks, grouped by prime, without knowing the factors.

    Within a prime group, higher powers imply lower powers. Across distinct
    primes the periods are coprime and CRT gives exact combined densities.
    We discard identical compressed masks to avoid doing the same work twice.
    """
    groups = {}
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61):
        powers = (8, 16, 32, 64, 128, 256, 512) if p == 2 else (p, p*p, p**3)
        unique = {}
        for m in powers:
            if m > 8192:
                continue
            rule = compress_mask(n, p, m)
            if rule.count < rule.period:
                unique.setdefault((rule.period, rule.bits), rule)
        groups[p] = list(unique.values())
    return groups


def choose_wheel(groups, cap):
    """Greedily choose one mask per prime within a residue-list budget.

    A wheel with c entries combined with a mask with d allowed residues
    contains c*d entries. The score favours a large reduction in density
    for a small increase in list size. This is a heuristic, not an optimality
    proof. Upgrades replace a weaker rule from the same prime group.
    """
    selected = {}
    count = 1
    while True:
        best = None
        for p, options in groups.items():
            old = selected.get(p)
            old_count = old.count if old else 1
            old_density = old.density if old else 1.0
            for rule in options:
                if not rule.count or rule.density >= old_density:
                    continue
                new_count = count // old_count * rule.count
                if new_count > cap:
                    continue
                growth = max(1.0, rule.count / old_count)
                score = log(old_density / rule.density) / log(1 + growth)
                if best is None or score > best[0]:
                    best = (score, p, rule, new_count)
        if best is None:
            break
        _, p, rule, count = best
        selected[p] = rule
    return list(selected.values())


def wheel_stats(rules):
    period = count = 1
    for rule in rules:
        period *= rule.period
        count *= rule.count
    return period, count


def select_masks(n, chunk):
    """Compare several memory budgets using a simple work estimate.

    Wheel A costs a binary lookup per stored residue, and the intersection
    costs about chunk * combined density candidate visits. Wheel B may
    be larger because it is searched by binary lookup, not walked directly.
    The weight 8 is a heuristic; it is NOT a measured timing prediction.
    """
    groups = available_masks(n)
    best = None
    for cap_a in (64, 256, 1024, 4096):
        for cap_b in (50_000, MAX_WHEEL_B_RESIDUES):
            a = choose_wheel(groups, cap_a)
            used = {r.prime for r in a}
            b = choose_wheel({p: rs for p, rs in groups.items() if p not in used}, cap_b)
            ma, ca = wheel_stats(a)
            mb, cb = wheel_stats(b)
            score = 8 * ca + chunk * (ca / ma) * (cb / mb)
            if best is None or score < best[0]:
                best = (score, a, b)
    _, a, b = best
    used = {r.prime: r for r in a+b}
    extra = []
    for p, options in groups.items():
        if not options:
            continue
        strongest = min(options, key=lambda r: (r.density, r.period))
        # Keep a stronger version only if it contributes an additional test.
        if p not in used or strongest.density < used[p].density:
            extra.append(strongest)
    return a, b, extra


def build_wheel(rules):
    """Combine already-computed masks by CRT, generating only survivors."""
    period, residues = 1, [0]
    for rule in rules:
        m = rule.period
        if gcd(period, m) != 1:
            raise ValueError('Wheel moduli must be pairwise coprime')
        allowed = [r for r, ok in enumerate(rule.bits) if ok]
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
    rules_a: list
    rules_b: list

    @classmethod
    def make(cls, n, chunk=DEFAULT_CHUNK, adaptive=True):
        # Fixed mode permits a fair comparison with the original version.
        if adaptive:
            a, b, extra_rules = select_masks(n, chunk)
        else:
            def original(m):
                bits = allowed_mask(n, m)
                return Mask(0, m, m, bits, sum(bits))
            a = [original(m) for m in WHEEL_A]
            b = [original(m) for m in WHEEL_B]
            extra_rules = [original(m) for m in EXTRA_MODULI]
        ma, ra = build_wheel(a)
        mb, rb = build_wheel(b)
        if gcd(ma, mb) != 1:
            raise ValueError('The two wheel periods must be coprime')
        inv = pow(ma, -1, mb)
        # Transform and sort wheel B once. The list lets us jump directly
        # to entries within a requested interval using binary search.
        transformed = sorted(r * inv % mb for r in rb)
        # Extra masks are kept separate to avoid a gigantic combined wheel.
        # Apply the strongest individual masks first (smallest passing fraction).
        extra = [(r.period, r.bits) for r in extra_rules]
        extra.sort(key=lambda item: sum(item[1]) / item[0])
        return cls(ma, ra, mb, transformed, inv, extra, a, b)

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



# A packed integer uses one bit per position. Bit 0 represents the first
# position in a window. AND combines the transparent holes of two masks.
def pack_positions(period, positions):
    data = bytearray((period + 7)//8)
    for i in positions:
        data[i//8] |= 1 << (i % 8)
    return bytes(data)


class PeriodicBits:
    """Store a periodic binary pattern with byte-aligned repetition.

    Repeating the pattern up to eight times makes its length a multiple of
    eight. We can then extract windows using byte slices and integer shifts,
    rather than constructing an integer for the entire search interval.
    """
    def __init__(self, pattern):
        self.period = len(pattern)
        copies = 8 // gcd(self.period, 8)
        self.data = pack_positions(self.period * copies,
                                   (i for i, ok in enumerate(pattern * copies) if ok))

    def window(self, start, length):
        # start may be negative; modulo places it inside the repeated pattern.
        byte, shift = divmod(start % (8 * len(self.data)), 8)
        need = (length + shift + 7)//8
        data = self.data
        if byte + need <= len(data):
            raw = data[byte:byte+need]
        else:
            # Repeat only enough bytes for the requested small window.
            raw = (data[byte:] + data * ((need + len(data)-1)//len(data)))[:need]
        # Bits beyond length are harmless: the initial wheel B window is
        # already truncated to exactly length bits.
        return int.from_bytes(raw, 'little') >> shift


class PackedWheels:
    """Use wheel A as arithmetic progressions b=r+M*t.

    For each progression, wheel B and the extra modular conditions become
    binary patterns on t. Intersect small windows of these patterns in C-backed
    Python integer operations, then emit only the set bits that survive.
    No array proportional to the entire search interval is allocated.
    """
    def __init__(self, wheels):
        self.wheels = wheels
        M, K = wheels.period_a, wheels.period_b
        self.b_data = pack_positions(K, wheels.transformed_b)
        self.extra = []
        for m, mask in wheels.extra:
            g = gcd(M, m)
            period = m//g
            inv = pow(M//g, -1, period) if period > 1 else 0
            # When M and m share a prime, r modulo g selects a pattern.
            # Build these lazily; unused residue classes cost no memory.
            self.extra.append((m, mask, g, period, inv, {}))

    def windows(self, low, high):
        w = self.wheels
        M, K = w.period_a, w.period_b
        for r in w.residues_a:
            lo, hi = (low-r+M-1)//M, (high-r)//M
            if lo > hi:
                continue
            shift = r*w.inverse % K
            u_low, u_high = lo+shift, hi+shift
            for cycle in range(u_low//K, u_high//K+1):
                origin = cycle*K
                start = max(0, u_low-origin)
                end = min(K-1, u_high-origin)
                # Limit temporary integers even if --chunk is very large.
                for left in range(start, end+1, 32768):
                    right = min(end, left+32767)
                    length = right-left+1
                    byte, bit = divmod(left, 8)
                    bits = int.from_bytes(self.b_data[byte:byte+(bit+length+7)//8], 'little') >> bit
                    bits &= (1 << length)-1
                    hits = bits.bit_count()  # wheel hits counted without enumerating them
                    t0 = origin+left-shift
                    for m, mask, g, period, inv, cache in self.extra:
                        if not bits:
                            break
                        rem = r % g
                        if rem not in cache:
                            cache[rem] = PeriodicBits(bytes(mask[(rem+M*t)%m] for t in range(period)))
                        phase = ((r-rem)//g * inv) % period
                        bits &= cache[rem].window(t0+phase, length)
                    yield r+M*t0, M, bits, hits

    def candidates(self, low, high):
        """Expose final candidates for correctness tests."""
        for base, step, bits, _ in self.windows(low, high):
            while bits:
                lsb = bits & -bits
                yield base + step*(lsb.bit_length()-1)
                bits ^= lsb


def scan_packed(n, packed, low, high, stop_at_factor=True):
    """Same result as v2, but only final set bits are individually visited."""
    pair, hits, tests = None, 0, 0
    for base, step, bits, count in packed.windows(low, high):
        hits += count
        while bits:
            lsb = bits & -bits
            bits ^= lsb
            b = base + step*(lsb.bit_length()-1)
            tests += 1
            d = b*b-n
            if d >= 0:
                a = isqrt(d)
                if a*a == d and 1 < b-a <= b+a < n:
                    pair = (b-a, b+a)
                    if stop_at_factor:
                        return pair, hits, tests
    return pair, hits, tests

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
           chunk=DEFAULT_CHUNK, progress=True, adaptive=True, packed_mode=True):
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
    wheels = TwoWheels.make(n, chunk, adaptive)
    packed = PackedWheels(wheels) if packed_mode else None
    if progress:
        print("Engine: packed bitwise masks" if packed_mode else "Engine: v2 scalar masks")
        print(f'Wheel A: {len(wheels.residues_a):,} residues / {wheels.period_a:,}')
        print(f'Wheel B: {len(wheels.transformed_b):,} residues / {wheels.period_b:,}')
        print('Wheel A rules (source -> actual period): ' +
              ', '.join(f'{r.source}->{r.period}' for r in wheels.rules_a))
        print('Wheel B rules (source -> actual period): ' +
              ', '.join(f'{r.source}->{r.period}' for r in wheels.rules_b))
        print(f'Mask setup: {perf_counter()-start_time:.4f} seconds')
        print(f'Perimeter counter b: {low:,} to {high:,}')

    wheel_hits = exact_tests = 0
    last_report = perf_counter()
    for left in range(low, high+1, chunk):
        right = min(high, left+chunk-1)
        pair, hits, tests = (scan_packed(n, packed, left, right) if packed_mode
                             else scan_interval(n, wheels, left, right))
        wheel_hits += hits
        exact_tests += tests
        now = perf_counter()
        # Report cumulative counts, not only the most recent block.
        # A successful block is not necessarily fully searched (early exit).
        if progress and (now - last_report >= PROGRESS_SECONDS or pair or right == high):
            label = 'Factor found in block ending at' if pair else 'Searched through'
            print(f'{label} offset {right-b_min:,}: '
                  f'{wheel_hits:,} wheel hits, {exact_tests:,} exact tests, '
                  f'{now-start_time:.3f}s total', flush=True)
            last_report = now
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
        # Compare the intersection with direct evaluation of the ORIGINAL
        # (uncompressed) rules, not only the stored compressed tables.
        masks = [(r.source, allowed_mask(n, r.source)) for r in wheels.rules_a+wheels.rules_b]
        masks += [(r.source, allowed_mask(n, r.source)) for rs in available_masks(n).values()
                  for r in rs]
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
    # Validate both the fixed and adaptive modes on the user's completed example.
    p, q = 683914725103817, 913582046271941
    n = p*q
    b = (p+q)//2
    for adaptive in (False, True):
        assert scan_interval(n, TwoWheels.make(n, adaptive=adaptive), b-5000, b+5000)[0] == (p,q)
    print('PASS both modes on laptop benchmark (known alignment only)')
    # Compare packed and scalar candidates, including negative t phases,
    # partial bytes, cycle boundaries and extra masks sharing wheel primes.
    from random import Random
    rng = Random(42)
    for n in (87, 899, 1009*10007, 624812214035857151529039098797,
              560000000000052700000000000867):
        for adaptive in (True, False):
            w = TwoWheels.make(n, adaptive=adaptive)
            packed = PackedWheels(w)
            starts = [ceil_sqrt(n), w.period_a*w.period_b-1000]
            starts += [rng.randrange(0, 10**15) for _ in range(3)]
            for low in starts:
                high = low + 100000
                expected = sorted(b for b in w.intersection(low, high) if w.passes_extra(b))
                assert sorted(packed.candidates(low, high)) == expected
                assert scan_packed(n, packed, low, high, False) == scan_interval(n, w, low, high, False)
            print(f'PASS packed/scalar agreement: N={n:,}, adaptive={adaptive}')
    for p,q in ((683914725103817,913582046271941),(700000000000051,800000000000017)):
        n,b=p*q,(p+q)//2
        w=TwoWheels.make(n)
        assert scan_packed(n,PackedWheels(w),b-5000,b+5000)[0]==(p,q)
    print('PASS both 30-digit alignments with packed engine (known regions only)')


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
    parser.add_argument('--fixed', action='store_true', help='use original fixed wheels for comparison')
    parser.add_argument('--scalar', action='store_true', help='use v2 scalar engine for comparison')
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    start = perf_counter()
    print(f'N = {args.number:,}')
    pair, hits, tests, next_offset = search(args.number, None if args.full else args.span,
                                            args.offset, args.trial_limit, args.chunk, adaptive=not args.fixed, packed_mode=not args.scalar)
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

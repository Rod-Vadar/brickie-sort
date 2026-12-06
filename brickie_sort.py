"""Reference Brickie Sort: factor odd integers using cumulative odd sums."""

from dataclasses import dataclass
from time import perf_counter
import argparse


@dataclass(frozen=True)
class Result:
    number: int
    lower: int
    upper: int
    iterations: int

    @property
    def factors(self):
        return self.upper - self.lower, self.upper + self.lower


def factor(number):
    """Return the first factor pair found for an odd integer greater than one.

    Each iteration extends exactly one odd-number sequence. KeyboardInterrupt
    is deliberately allowed to propagate so callers can stop long searches.
    """
    if isinstance(number, bool) or not isinstance(number, int):
        raise TypeError("number must be an integer")
    if number <= 1 or number % 2 == 0:
        raise ValueError("number must be an odd integer greater than one")

    lower = upper = lower_sum = upper_sum = iterations = 0
    while upper_sum - lower_sum != number:
        if upper_sum - lower_sum < number:
            upper += 1
            upper_sum += upper + upper - 1
        else:
            lower += 1
            lower_sum += lower + lower - 1
        iterations += 1

    result = Result(number, lower, upper, iterations)
    p, q = result.factors
    if p * q != number:
        raise ArithmeticError("factor verification failed")
    return result


def demonstrate(number):
    """Yield (stacks, loose) after each physical build or recycle action.

    Intended for small inputs: snapshots deliberately contain every stack.
    """
    if isinstance(number, bool) or not isinstance(number, int):
        raise TypeError("number must be an integer")
    if number <= 1 or number % 2 == 0:
        raise ValueError("number must be an odd integer greater than one")
    stacks = []
    loose = number
    next_height = 1
    yield tuple(stacks), loose
    while True:
        if loose >= next_height:
            stacks.append(next_height)
            loose -= next_height
            next_height += 2
        else:
            loose += stacks.pop(0)
        yield tuple(stacks), loose
        if loose == 0:
            return


def sequence_text(result, limit=20):
    first = result.lower + result.lower + 1
    last = result.upper + result.upper - 1
    count = result.upper - result.lower
    if count > limit:
        return f"{first} + ... + {last} ({count} stacks)"
    return " + ".join(str(value) for value in range(first, last + 1, 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="show every physical redistribution step (small inputs only)")
    args = parser.parse_args()
    print("BRICKIE SORT\nInteger factorisation using consecutive odd numbers\n")
    try:
        number = int(input("Enter an odd integer: "))
        start = perf_counter()
        result = factor(number)
        elapsed = perf_counter() - start
        p, q = result.factors
        print(f"\nFactor 1: {p}\nFactor 2: {q}")
        print("Trivial factorisation (prime)." if p == 1 else "Nontrivial factorisation.")
        print(f"\nLower counter: {result.lower}\nUpper counter: {result.upper}")
        print(f"\nConsecutive odd sequence:\n{sequence_text(result)} = {number}")
        if p == 1:
            print(f"\nTrivial arrangement: 1 x {q} (no nontrivial rectangular wall)")
        else:
            print(f"\nNontrivial rectangular wall: {p} x {q}")
        print(f"Verification: {p} x {q} = {p * q}")
        print(f"Iterations: {result.iterations}\nElapsed time: {elapsed:.6f} seconds")
        if args.demo:
            print("\nPhysical demonstration (stacks; loose bricks):")
            for stacks, loose in demonstrate(number):
                print(f"{list(stacks)}; loose: {loose}")
    except (TypeError, ValueError) as exc:
        print(f"Invalid input: {exc}")
        return 2
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.")
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

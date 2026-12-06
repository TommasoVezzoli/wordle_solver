"""Run the solver against every word in the answer list and report its statistics.

Usage:
    python benchmark.py            # all 2,315 answers
    python benchmark.py --n 200    # first 200 answers, for a quick check
"""
import argparse
import contextlib
import io
import time
from collections import Counter

from guesser import Guesser
from wordle import Wordle

MAX_GUESSES = 6


def solve(guesser, wordle, target):
    """Play one game against `target`; return the number of guesses, or None if it failed."""
    guesser.restart_game()
    wordle.restart_game()
    wordle._word = target
    result = '+++++'
    for n in range(1, MAX_GUESSES + 1):
        guess = guesser.get_guess(result)
        result, _ = wordle.check_guess(guess)
        if result == target:
            return n
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--n', type=int, default=None, help='number of answers to test (default: all)')
    args = parser.parse_args()

    guesser = Guesser('console')
    wordle = Wordle()
    targets = guesser.word_list[:args.n] if args.n else guesser.word_list

    start = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        outcomes = [solve(guesser, wordle, t) for t in targets]
    elapsed = time.time() - start

    solved = [n for n in outcomes if n is not None]
    dist = Counter(solved)
    print(f"Answers tested:   {len(targets)}")
    print(f"Solved in <= 6:   {len(solved) / len(targets):.2%}")
    print(f"Mean guesses:     {sum(solved) / len(solved):.3f} (solved games)")
    print("Distribution:     " + ", ".join(f"{k}: {dist[k]}" for k in range(1, MAX_GUESSES + 1)))
    print(f"Failed:           {[t for t, n in zip(targets, outcomes) if n is None]}")
    print(f"Time:             {elapsed:.1f} s")


if __name__ == '__main__':
    main()

"""Divisor Sum Sprint: sigma(X) for up to 128 integers below 2^62. handwritten dec17

Input: first line N, then N lines each holding one X; one sigma(X)
per line out. Also serves /input/<id>.in -> <output>/<id>.out when
input files are present. Factorisation is deterministic Miller-Rabin
for 64-bit integers plus Pollard rho with a fixed seed ladder, after
stripping small primes. Standard library only.
"""

import os
import sys
from math import gcd

SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
                53, 59, 61, 67, 71, 73, 79, 83, 89, 97)
# Deterministic Miller-Rabin bases for n < 2^64.
BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in SMALL_PRIMES:
        if n % p == 0:
            return n == p
    d = n - 1
    r = 0
    while d % 2 == 0:
        d //= 2
        r += 1
    for a in BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard(n):
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    seed = 1
    while True:
        x = seed % n
        y = x
        c = seed
        d = 1
        steps = 0
        while d == 1 and steps < 1 << 20:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(abs(x - y), n)
            steps += 1
        if d != 1 and d != n:
            return d
        seed += 1


def factor(n, out):
    if n == 1:
        return
    if is_prime(n):
        out[n] = out.get(n, 0) + 1
        return
    d = pollard(n)
    factor(d, out)
    factor(n // d, out)


def sigma(x):
    if x <= 1:
        return x
    factors = {}
    n = x
    for p in SMALL_PRIMES:
        while n % p == 0:
            factors[p] = factors.get(p, 0) + 1
            n //= p
        if n == 1:
            break
    if n > 1:
        factor(n, factors)
    result = 1
    for p, e in factors.items():
        result *= (pow(p, e + 1) - 1) // (p - 1)
    return result


def solve(text):
    values = [int(tok) for tok in text.split()]
    if not values:
        return ""
    if len(values) > 1 and values[0] == len(values) - 1:
        values = values[1:]
    elif len(values) > 1 and 0 < values[0] < len(values):
        values = values[1:1 + values[0]]
    return "".join("%d\n" % sigma(x) for x in values)


def main():
    inputs = []
    if os.path.isdir("/input"):
        inputs = sorted(f for f in os.listdir("/input") if f.endswith(".in"))
    if inputs:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        os.makedirs(out_dir, exist_ok=True)
        for name in inputs:
            with open(os.path.join("/input", name), "r", encoding="utf-8") as fh:
                answer = solve(fh.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w",
                      encoding="utf-8") as fh:
                fh.write(answer)
    else:
        sys.stdout.write(solve(sys.stdin.read()))


if __name__ == "__main__":
    main()

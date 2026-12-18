import random

import cosim


def test(main, const, iface):
    # All ten 25-bit fields must reach the adder across eight registers.
    vec = [random.randint(0, 2**17 - 1) for _ in range(10)]
    expected = sum(vec)
    main.add(vec)
    result = main.result.read()
    assert result == expected, f"got {result}, want {expected}"


if __name__ == "__main__":
    cosim.run(test)

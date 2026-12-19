import random

import cosim


def test(main, const, iface):
    # Both 16-bit arguments must reach the adder through one register.
    a = random.randint(0, 2 ** 16 - 1)
    b = random.randint(0, 2 ** 16 - 1)
    expected = a + b
    main.add(a, b)
    result = main.result.read()
    assert result == expected, f"got {result}, want {expected}"


if __name__ == "__main__":
    cosim.run(test)

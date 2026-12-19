import random

import cosim


def test(main, const, iface):
    # The first argument spans two registers and must retain its high bits.
    c = random.randint(2**33, 2 ** 40 - 1)
    s = random.randint(0, 2 ** 16 - 1)
    expected = c + s
    main.add(c, s)
    result = main.result.read()
    assert result == expected, f"got {result}, want {expected}"


if __name__ == "__main__":
    cosim.run(test)

import random

import cosim


def test(main, const, iface):
    # The second argument starts after the 16-bit field and spans two registers.
    s = random.randint(0, 2 ** 16 - 1)
    c = random.randint(2**33, 2 ** 40 - 1)
    expected = s + c
    main.add(s, c)
    result = main.result.read()
    assert result == expected, f"got {result}, want {expected}"


if __name__ == "__main__":
    cosim.run(test)

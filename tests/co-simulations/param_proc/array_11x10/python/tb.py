import random

import cosim


def test(main, const, iface):
    # The sum must include the term split across the last two registers.
    vec = [random.randint(0, 2**10 - 1) for _ in range(11)]
    expected = sum(vec)
    main.add(vec)
    result = main.result.read()
    assert result == expected, f"got {result}, want {expected}"


if __name__ == "__main__":
    cosim.run(test)

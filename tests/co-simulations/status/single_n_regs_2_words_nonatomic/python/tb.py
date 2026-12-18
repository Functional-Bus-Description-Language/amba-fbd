import random

import cosim


def test(main, const, iface):
    # The upper field starts at bit 30, so its two lowest bits share the first word.
    lower = random.randint(0, 2**30 - 1)
    upper = random.randint(0, 2**20 - 1)
    main.lower.write(lower)
    main.upper.write(upper)
    got = main.st.read()
    expected = (upper << 30) | lower
    assert got == expected, f"got {got}, want {expected}"


if __name__ == "__main__":
    cosim.run(test)

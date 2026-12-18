import random

import cosim


def test(main, const, iface):
    # Force a nonzero upper word so a nonatomic read must include both registers.
    value = random.randint(2**33, 2**48 - 1)
    main.cfg.write(value)
    got = main.cfg.read()
    assert got == value, f"cfg: got {got}, want {value}"


if __name__ == "__main__":
    cosim.run(test)

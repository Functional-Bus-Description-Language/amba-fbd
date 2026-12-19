import random

import cosim


def test(main, const, iface):
    # The seven-bit configuration must retain every bit written.
    value = random.randint(0, 2**7 - 1)
    main.cfg.write(value)
    got = main.cfg.read()
    assert got == value, f"cfg: got {got}, want {value}"

    # The HDL connects the configuration output directly to the status input.
    got = main.st.read()
    assert got == value, f"st: got {got}, want {value}"


if __name__ == "__main__":
    cosim.run(test)

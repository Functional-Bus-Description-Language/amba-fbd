import cosim


def test(main, const, iface):
    # Each 34-bit value must retain its high bits when reconstructed from two words.
    assert main.sts.read() == [main.S0, main.S1, main.S2]

    # Individual reads must use the same two-word stride.
    assert main.sts.read(0) == main.S0
    assert main.sts.read(1) == main.S1
    assert main.sts.read(2) == main.S2

    # Out-of-order requests must preserve the caller's ordering.
    assert main.sts.read([2, 0, 1]) == [main.S2, main.S0, main.S1]


if __name__ == "__main__":
    cosim.run(test)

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

    # An exact two-word fit must retain all 32 high bits, including bit 63.
    expected = [0x0123456789ABCDEF, 0xFEDCBA9876543210]
    assert main.wide.read() == expected

    # Indexed reads must advance two words per element even with no partial word.
    assert main.wide.read(1) == expected[1]
    assert main.wide.read([1, 0]) == expected[::-1]


if __name__ == "__main__":
    cosim.run(test)

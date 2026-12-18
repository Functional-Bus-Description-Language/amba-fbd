import cosim


def test(main, const, iface):
    # The full-width binary initializer must be visible before any write.
    assert main.cfg0.read() == 0b010101
    assert main.st0.read() == 0b010101

    # The shorter initializer must be zero-extended to four bits on both paths.
    assert main.cfg1.read() == 0b0011
    assert main.st1.read() == 0b0011


if __name__ == "__main__":
    cosim.run(test)

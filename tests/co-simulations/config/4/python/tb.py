import cosim


def test(main, const, iface):
    # All 100 bits must change atomically, including the four bits in the last word.
    value = 2 ** const["main"]["WIDTH"] - 1
    main.cfg.write(value)
    got = main.cfg.read()
    assert got == value, f"cfg: got {got}, want {value}"


if __name__ == "__main__":
    cosim.run(test)

import cosim


def test(main, const, iface):
    # Complementing the pattern flips both full words and the final two bits together.
    maximum = 2 ** const["main"]["WIDTH"] - 1
    pattern = 0x1_01234567_89ABCDEF
    for value in (maximum, pattern, maximum ^ pattern):
        main.cfg.write(value)
        got = main.cfg.read()
        assert got == value, f"cfg: got {got:#x}, want {value:#x}"


if __name__ == "__main__":
    cosim.run(test)

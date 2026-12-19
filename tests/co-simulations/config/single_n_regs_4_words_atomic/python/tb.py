import cosim


def test(main, const, iface):
    # The two distinct middle words and the final four bits must commit with the low word.
    maximum = 2 ** const["main"]["WIDTH"] - 1
    pattern = 0xA_01234567_89ABCDEF_13579BDF
    for value in (maximum, pattern, maximum ^ pattern):
        main.cfg.write(value)
        got = main.cfg.read()
        assert got == value, f"cfg: got {got:#x}, want {value:#x}"


if __name__ == "__main__":
    cosim.run(test)

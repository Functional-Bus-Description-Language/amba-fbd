import cosim


def test(main, const, iface):
    # Each write changes both words, which must appear together on the HDL output.
    for value in (const["main"]["VALID_VALUE"], 0x1234_56789ABC, 0xEDCB_A9876543):
        main.cfg.write(value)
        got = main.cfg.read()
        assert got == value, f"cfg: got {got:#x}, want {value:#x}"


if __name__ == "__main__":
    cosim.run(test)

import cosim


def test(main, const, iface):
    # Each low word must reach the HDL output while the previous upper bits are still visible.
    for value in (0x1234_56789ABC, 0xEDCB_A9876543):
        main.cfg.write(value)
        got = main.cfg.read()
        assert got == value, f"cfg: got {got:#x}, want {value:#x}"


if __name__ == "__main__":
    cosim.run(test)

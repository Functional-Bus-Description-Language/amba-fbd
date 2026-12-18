import cosim


def test(main, const, iface):
    # The HDL checks that both words change together from zero to VALID_VALUE.
    value = const["main"]["VALID_VALUE"]
    main.cfg.write(value)
    got = main.cfg.read()
    assert got == value, f"cfg: got {got}, want {value}"


if __name__ == "__main__":
    cosim.run(test)

import cosim


def test(main, const, iface):
    # The ninth item carries into bit 40, changing both words of the return.
    start = 2**40 - 8
    count = 16
    values = main.fifo.read(count)
    assert len(values) == count
    for i, (value,) in enumerate(values):
        expected = start + i
        assert value == expected, f"item {i}: got {value:#x}, want {expected:#x}"


if __name__ == "__main__":
    cosim.run(test)

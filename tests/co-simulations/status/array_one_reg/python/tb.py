import cosim


def test(main, const, iface):
    # Unused bits in the single word must not yield extra elements.
    assert main.sts.read() == list(range(4))

    # The first and last fields must be returned in request order.
    assert main.sts.read([0, 3]) == [0, 3]

    # A scalar read must isolate the third five-bit field.
    assert main.sts.read(2) == 2


if __name__ == "__main__":
    cosim.run(test)

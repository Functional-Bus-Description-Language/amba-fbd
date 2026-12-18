import cosim


def test(main, const, iface):
    # Each of the nine registers holds its own zero-based index.
    assert main.sts.read() == list(range(9))

    # A sparse read returns only the selected indices, in request order.
    assert main.sts.read([2, 7]) == [2, 7]

    # A single index must return a scalar.
    assert main.sts.read(5) == 5


if __name__ == "__main__":
    cosim.run(test)

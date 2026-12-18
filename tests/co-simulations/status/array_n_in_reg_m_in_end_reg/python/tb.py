import cosim


def test(main, const, iface):
    # The partial last word contributes exactly two elements, ending at index five.
    assert main.sts.read() == list(range(6))

    # Index five must select the last valid field in the partial word.
    assert main.sts.read([1, 5]) == [1, 5]

    # Index zero must still resolve to the first field of the full word.
    assert main.sts.read(0) == 0


if __name__ == "__main__":
    cosim.run(test)

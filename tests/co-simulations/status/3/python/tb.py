import cosim


def test(main, const, iface):
    # Two full words must yield eight indices, including the last byte of word two.
    assert main.status_array0.read() == list(range(8))
    assert main.status_array0.read([2, 7]) == [2, 7]
    assert main.status_array0.read(5) == 5

    # Unused bits in the single word must not yield extra elements.
    assert main.status_array1.read() == list(range(4))
    assert main.status_array1.read([0, 3]) == [0, 3]
    assert main.status_array1.read(2) == 2

    # The partial last word contributes exactly two elements, ending at index five.
    assert main.status_array2.read() == list(range(6))
    assert main.status_array2.read([1, 5]) == [1, 5]
    assert main.status_array2.read(0) == 0


if __name__ == "__main__":
    cosim.run(test)

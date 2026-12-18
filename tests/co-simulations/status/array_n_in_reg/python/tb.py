import cosim


def test(main, const, iface):
    # Two full words must yield eight indices, including the last byte of word two.
    assert main.sts.read() == list(range(8))

    # Indices two and seven select bytes from different words.
    assert main.sts.read([2, 7]) == [2, 7]

    # Index five must select the second byte of the second word.
    assert main.sts.read(5) == 5


if __name__ == "__main__":
    cosim.run(test)

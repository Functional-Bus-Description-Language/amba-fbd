import cosim


def test(main, const, iface):
    # With the current BFM timing, both upper counters will have decremented twice
    # at the first read. The atomic snapshot must preserve that value across words.
    got = main.st.read()
    expected = 0xFD_FFFFFFFD_FFFFFFFF
    assert got == expected, f"got {got:#x}, want {expected:#x}"


if __name__ == "__main__":
    cosim.run(test)

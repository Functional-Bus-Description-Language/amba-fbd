import cosim


def test(main, const, iface):
    # With the current BFM timing, both upper counters will have decremented twice
    # at the first read. The atomic snapshot must preserve that value across words.
    got = main.st.read()
    expected = 0xFD_FFFFFFFD_FFFFFFFF
    assert got == expected, f"got {got:#x}, want {expected:#x}"

    # Only the top byte of the first word belongs to st. The low bits retain cfg's initial value.
    assert main.cfg.addr == main.st.start_addr
    assert main.cfg.read() == 1


if __name__ == "__main__":
    cosim.run(test)

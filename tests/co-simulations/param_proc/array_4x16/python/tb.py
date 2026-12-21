import cosim


def test(main, const, iface):
    # A nonzero value immediately after the array exposes a stray zero write.
    assert main.sentinel.addr == main.send.param_start_addr + 2
    main.sentinel.write(0xDEADBEEF)

    # The final two terms must fill the second word without touching the third.
    main.send([1, 2, 0x1234, 0xABCD])
    assert main.last_word.read() == 0xABCD1234
    assert main.sentinel.read() == 0xDEADBEEF

    # A zero-valued final word is still required to replace the previous terms.
    main.send([3, 4, 0, 0])
    assert main.last_word.read() == 0
    assert main.sentinel.read() == 0xDEADBEEF


if __name__ == "__main__":
    cosim.run(test)

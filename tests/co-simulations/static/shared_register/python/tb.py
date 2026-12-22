import cosim


def test(main, const, iface):
    # Each writable field shares a word with a static and its own status.
    assert main.revision.addr == main.cfg.addr == main.cfg_hi.addr
    assert main.tag.addr == main.flags.addr == main.flags_hi.addr
    assert main.cfg.addr != main.flags.addr

    # Short literals are zero-extended. Reading the whole word must leave
    # the initial values intact for subsequent field reads.
    assert iface.read(main.cfg.addr) == 0x00_0007_0A
    assert iface.read(main.flags.addr) == 0x00_0001_3D
    assert main.cfg.read() == 7
    assert main.flags.read() == 1

    # Only the middle 16 bits are writable. The high byte mirrors cfg.
    main.cfg.write(0xABCD)
    assert main.cfg_hi.read() == 0xAB
    assert main.revision.read() == main.revision.value == 0x0A
    assert iface.read(main.cfg.addr) == 0xAB_ABCD_0A

    # Setting the top mask bit preserves bit zero and the octal tag.
    main.flags.update_set(15)
    assert main.flags_hi.read() == 0x80
    assert main.tag.read() == main.tag.value == 0o75
    assert iface.read(main.flags.addr) == 0x80_8001_3D


if __name__ == "__main__":
    cosim.run(test)

import cosim


def test(main, const, iface):
    blocks = (main.blk0, main.blk1, main.blk1.blk2)

    # blk2's offset of two is relative to blk1 at register four.
    assert main.start_addr == 0
    assert tuple(block.start_addr for block in blocks) == (2, 4, 6)

    def check_values(expected):
        # Each block must retain its own configuration and mirror it on its status input.
        for i, block in enumerate(blocks):
            cfg = block.cfg.read()
            assert cfg == expected[i], f"blk{i}.cfg: got {cfg:#x}, want {expected[i]:#x}"
            st = block.st.read()
            assert st == expected[i], f"blk{i}.st: got {st:#x}, want {expected[i]:#x}"

    # Write all three blocks before reading so overlapping addresses cannot go unnoticed.
    values = (0x12345678, 0xAAAAAAAA, 0x55555555)
    for i, block in enumerate(blocks):
        block.cfg.write(values[i])
    check_values(values)

    # Updating the nested block must leave its parent and the other top-level block unchanged.
    main.blk1.blk2.cfg.write(0xFFFFFFFF)
    check_values((values[0], values[1], 0xFFFFFFFF))


if __name__ == "__main__":
    cosim.run(test)

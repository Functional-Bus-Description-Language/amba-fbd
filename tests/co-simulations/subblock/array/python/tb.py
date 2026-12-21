import cosim


def test(main, const, iface):
    # Three two-register instances occupy the last six registers of the 16-register bus.
    assert tuple(block.start_addr for block in main.blk) == (10, 12, 14)

    # Distinct values expose aliasing when all three writes precede the reads.
    values = (0xFFFFFFFF, 0x80000000, 0x80000002)
    assert len(main.blk) == len(values)
    for i, value in enumerate(values):
        main.blk[i].x.write(value)

    # The hardware index exposes swapped instances even if reads and writes agree.
    for i, block in enumerate(main.blk):
        idx = block.idx.read()
        assert idx == i, f"blk[{i}] reached hardware instance {idx}"
        got = block.x.read()
        assert got == values[i], f"blk[{i}].x: got {got:#x}, want {values[i]:#x}"

    # The sum is 2**33 + 1, so dropping the highest bit would leave only 1.
    expected = sum(values)
    got = main.sum.read()
    assert got == expected, f"sum: got {got:#x}, want {expected:#x}"


if __name__ == "__main__":
    cosim.run(test)

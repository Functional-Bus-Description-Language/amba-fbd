import random

import cosim


def test(main, const, iface):
    # Both top-level blocks and the nested block must retain their own writes.
    for i, block in enumerate([main.blk0, main.blk1, main.blk1.blk2]):
        value = random.randrange(0, 2**32 - 1)
        block.cfg.write(value)
        got = block.cfg.read()
        assert got == value, f"blk{i}.cfg: got {got}, want {value}"

        # The status input in each block mirrors its local configuration output.
        got = block.st.read()
        assert got == value, f"blk{i}.st: got {got}, want {value}"


if __name__ == "__main__":
    cosim.run(test)

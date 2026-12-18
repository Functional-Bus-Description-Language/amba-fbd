import random

import cosim


def test(main, const, iface):
    # Each block in the array contributes one independent term to the total.
    expected = 0
    for block in main.blk:
        x = random.randint(0, 2**block.x.width - 1)
        block.x.write(x)
        expected += x

    # The wider parent register must retain carries from the 32-bit terms.
    got = main.sum.read()
    assert got == expected, f"got {got}, want {expected}"


if __name__ == "__main__":
    cosim.run(test)

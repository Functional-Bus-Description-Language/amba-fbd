import random

import cosim


def test(main, const, iface):
    # The upstream counter starts at zero and advances once per FIFO item.
    count = random.randint(1, 32)
    values = main.fifo.read(count)
    assert len(values) == count
    for i, value in enumerate(values):
        assert value[0] == i, f"read {value[0]}, expecting {i}"


if __name__ == "__main__":
    cosim.run(test)

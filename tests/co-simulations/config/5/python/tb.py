import random

import cosim


def test(main, const, iface):
    # A full write must preserve element order with one element per register.
    count = len(main.cfgs)
    maximum = 2**main.cfgs.width - 1
    data = [random.randint(0, maximum) for _ in range(count)]
    main.cfgs.write(data)
    got = main.cfgs.read()
    assert got == data, f"got {got}, want {data}"

    # A sparse write must leave every unselected element at zero.
    main.cfgs.write([0] * count)
    updates = {0: 123, 3: 9876, 7: 111, 9: 23456}
    main.cfgs.write(updates)
    got = main.cfgs.read()
    expected = [updates.get(i, 0) for i in range(count)]
    assert got == expected, f"got {got}, want {expected}"

    # Writing from index three must preserve the prefix and reach the last element.
    main.cfgs.write([0] * count)
    offset = 3
    data = [random.randint(0, maximum) for _ in range(count - offset)]
    main.cfgs.write(data, offset)
    got = main.cfgs.read()
    expected = [0] * offset + data
    assert got == expected, f"got {got}, want {expected}"


if __name__ == "__main__":
    cosim.run(test)

import random

import config_array
import cosim


def test(main, const, iface):
    def check(expected):
        # Both the register contents and the HDL outputs must reflect the write.
        cfgs = main.cfgs.read()
        assert cfgs == expected, f"cfgs: got {cfgs}, want {expected}"
        sts = main.sts.read()
        assert sts == expected, f"sts: got {sts}, want {expected}"

    # A full write must preserve element order across the entire array.
    count = len(main.cfgs)
    maximum = 2**main.cfgs.width - 1
    data = [random.randint(0, maximum) for _ in range(count)]
    main.cfgs.write(data)
    check(data)

    # Distinct nonzero values make accidental clearing of neighboring fields visible.
    baseline = [maximum - i for i in range(count)]
    main.cfgs.write(baseline)
    check(baseline)

    # Sparse writes must reach index eight in the partial word and preserve its neighbors.
    updates = {0: 12, 5: 31, 8: 79}
    main.cfgs.write(updates)
    expected = [updates.get(i, baseline[i]) for i in range(count)]
    check(expected)

    # Writing from index three must preserve the prefix and reach the partial final word.
    offset = 3
    suffix = list(range(1, count - offset + 1))
    main.cfgs.write(suffix, offset)
    check(expected[:offset] + suffix)

    # Check that only in-range writes reach the bus at the array boundaries.
    config_array.check_write_bounds(main.cfgs, iface)


if __name__ == "__main__":
    cosim.run(test)

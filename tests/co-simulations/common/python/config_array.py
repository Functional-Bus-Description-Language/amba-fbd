def check_write_bounds(cfgs, iface):
    count = len(cfgs)

    # Even a valid first entry must not cause a bus transaction if a later index is invalid.
    for data, offset in [
        ({0: 1, count: 2}, 0),
        ({-1: 1}, 0),
        ({count - 1: 1}, 1),
        ([1], -1),
        ([1], count),
        ([1, 2], count - 1),
    ]:
        before = (iface.read_count, iface.write_count)
        try:
            cfgs.write(data, offset)
        except IndexError:
            pass
        else:
            raise AssertionError(f"accepted invalid write: {data=}, {offset=}")
        assert (iface.read_count, iface.write_count) == before

    # A sparse write shifted exactly onto the final element must preserve the prefix.
    expected = cfgs.read()
    expected[-1] ^= 1
    cfgs.write({1: expected[-1]}, offset=count - 2)
    assert cfgs.read() == expected

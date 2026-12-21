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

    # Both ends of the unsigned range must fit without changing adjacent fields.
    maximum = (1 << cfgs.width) - 1
    expected[:2] = [maximum, 0]
    cfgs.write([maximum, 0])
    assert cfgs.read() == expected

    # Reject the entire batch before a bad value can spill into another field
    # or a valid first entry can reach the bus.
    for invalid, error in ((maximum + 1, ValueError), (-1, ValueError), (1.5, TypeError)):
        for data in ([invalid, 0], [1, invalid], {0: 1, count - 1: invalid}):
            before = (iface.read_count, iface.write_count)
            try:
                cfgs.write(data)
            except error:
                pass
            else:
                raise AssertionError(f"accepted invalid value: {data=}")
            assert (iface.read_count, iface.write_count) == before

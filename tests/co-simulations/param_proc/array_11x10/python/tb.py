import random

import cosim


def test(main, const, iface):
    # Short and long arrays must identify the parameter and both lengths before any transfer.
    before = (iface.read_count, iface.write_count)
    for count in (10, 12):
        try:
            main.add([0] * count)
        except ValueError as err:
            assert "terms" in str(err) and f"got {count}, expected 11" in str(err)
        else:
            raise AssertionError(f"accepted {count} terms")
    assert (iface.read_count, iface.write_count) == before

    # The sum must include the term split across the last two registers.
    vec = [random.randint(0, 2**10 - 1) for _ in range(11)]
    expected = sum(vec)
    main.add(vec)
    result = main.result.read()
    assert result == expected, f"got {result}, want {expected}"


if __name__ == "__main__":
    cosim.run(test)

import random

import cosim


def test(main, const, iface):
    # The first sum carries into bit 40 when all three fields are full.
    depth = const["main"]["DEPTH"]
    limits = [2 ** p["Width"] - 1 for p in main.add.params]
    data = [limits]
    for _ in range(depth - 1):
        data.append([random.randint(0, limit) for limit in limits])
    main.add.write(data)

    # Each pair of writes must produce one sum in the original input order.
    results = main.results.read()
    assert len(results) == depth
    for i, operands in enumerate(data):
        expected = sum(operands)
        assert results[i] == expected, f"item {i}: got {results[i]}, want {expected}"


if __name__ == "__main__":
    cosim.run(test)

import random

import cosim


def test(main, const, iface):
    # A full FIFO must accept one set of three operands per entry.
    depth = const["main"]["DEPTH"]
    data = []
    for _ in range(depth):
        data.append([random.randint(0, 2 ** p["Width"] - 1) for p in main.add.params])
    main.add.write(data)

    # Each upstream item must be the sum of the corresponding downstream entry.
    results = main.result.read(depth)
    for i, dataset in enumerate(data):
        got = results[i][0]
        want = sum(dataset)
        assert got == want, f"{i}: got {got}, want {want}"


if __name__ == "__main__":
    cosim.run(test)

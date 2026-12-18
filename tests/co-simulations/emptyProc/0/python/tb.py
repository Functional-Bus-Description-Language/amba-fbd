import cosim


def test(main, const, iface):
    # Each call without arguments or returns must increment the counter exactly once.
    for expected in range(1, 11):
        main.foo()
        count = main.count.read()
        assert count == expected, f"got {count}, want {expected}"


if __name__ == "__main__":
    cosim.run(test)

import random

import cosim


def test(main, const, iface):
    # Each return should reflect its own independently configured field.
    for i in range(3):
        want1 = random.randint(0, 2**19 - 1)
        want2 = random.randint(0, 2**13 - 1)
        want3 = random.randint(0, 2**7 - 1)
        main.c1.write(want1)
        main.c2.write(want2)
        main.c3.write(want3)

        # The first two fields fill one word, so all three require exactly two reads.
        reads = iface.read_count
        r1, r2, r3 = main.p()
        assert r1 == want1, f"r1: got {r1}, want {want1}"
        assert r2 == want2, f"r2: got {r2}, want {want2}"
        assert r3 == want3, f"r3: got {r3}, want {want3}"
        assert iface.read_count - reads == 2, "expected two return register reads"

        # Reading both words must produce only one exit pulse per call.
        exit_cnt = main.exit_cnt.read()
        assert exit_cnt == i + 1, f"exit_cnt = {exit_cnt}, want {i + 1}"


if __name__ == "__main__":
    cosim.run(test)

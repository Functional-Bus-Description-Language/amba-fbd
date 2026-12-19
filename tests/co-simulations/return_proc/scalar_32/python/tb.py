import random

import cosim


def test(main, const, iface):
    # Each call should return the latest configuration and signal one exit.
    for i in range(3):
        want = random.randint(0, 2**32 - 1)
        main.cfg.write(want)
        got = main.my_proc()
        assert got == want, f"got {got}, want {want}"

        # Repeated calls must each produce a new exit pulse.
        exit_cnt = main.exit_cnt.read()
        assert exit_cnt == i + 1, f"exit_cnt = {exit_cnt}, want {i + 1}"


if __name__ == "__main__":
    cosim.run(test)

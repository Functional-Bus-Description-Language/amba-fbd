import random
import traceback
import sys

import cosim
import amba_fbd as fbd

WRITE_FIFO_PATH = sys.argv[1]
READ_FIFO_PATH = sys.argv[2]
REG_JSON = sys.argv[3]


try:
    iface = cosim.Iface(WRITE_FIFO_PATH, READ_FIFO_PATH)

    main, _ = fbd.generate(iface, REG_JSON)

    for i in range(3):
        want1 = random.randint(0, 2 ** 19 - 1)
        want2 = random.randint(0, 2 ** 13 - 1)
        want3 = random.randint(0, 2 ** 7 - 1)

        print(f"writing c1 = {want1}")
        main.c1.write(want1)
        print(f"writing c2 = {want2}")
        main.c2.write(want2)
        print(f"writing c3 = {want3}")
        main.c3.write(want3)

        print("calling proc")
        reads = iface.read_count
        r1, r2, r3 = main.p()

        assert r1 == want1, f"r1: got {r1}, want {want1}"
        assert r2 == want2, f"r2: got {r2}, want {want2}"
        assert r3 == want3, f"r3: got {r3}, want {want3}"
        assert iface.read_count - reads == 2, "expected two return register reads"

        exit_cnt = main.exit_cnt.read()
        assert exit_cnt == i + 1, f"exit_cnt = {exit_cnt}, want {i+1}"

    iface.end(0)

except Exception as E:
    iface.end(1)
    print(traceback.format_exc())

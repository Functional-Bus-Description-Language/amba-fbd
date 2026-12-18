import cosim


def test(main, const, iface):
    # The hardware ID must match the bus ID in the register map.
    id = main.ID.read()
    assert id == main.ID.value, f"Read wrong ID {id}, expecting {main.ID.value}"
    print(f"ID: {id}\n")

    # The HDL and register map must share the same generation timestamp.
    ts = main.TIMESTAMP.read()
    assert ts == main.TIMESTAMP.value, f"Read wrong TIMESTAMP {ts}, expecting {main.TIMESTAMP.value}"
    print(f"Timestamp: {ts}\n")


if __name__ == "__main__":
    cosim.run(test)

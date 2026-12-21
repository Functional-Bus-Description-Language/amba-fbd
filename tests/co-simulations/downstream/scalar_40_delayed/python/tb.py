import cosim


def test(main, const, iface):
    # Distinct high and low words expose repeated or reordered items in a delayed batch.
    values = [0x0100000002, 0x8000000003, 0xFFFFFFFFFF]
    main.fifo.write([(value,) for value in values])

    # Each strobe must capture one complete 40-bit value in the original order.
    captured = main.captured.read()
    assert captured == values, f"got {captured}, want {values}"


if __name__ == "__main__":
    cosim.run(test)

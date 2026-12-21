import cosim


def test(main, const, iface):
    def check(value):
        # The looped-back parameter must match the original value across all three words.
        main.send(value)
        result = main.result.read()
        assert result == value, f"got {result:#x}, want {value:#x}"

    # Bit 63 must survive at the top of the second word.
    check(1 << 63)

    # Bit 64 must appear only in the third word, leaving the second word zero.
    check(1 << 64)

    # Filling the entire field must preserve both full words and the final bit.
    check((1 << 65) - 1)


if __name__ == "__main__":
    cosim.run(test)

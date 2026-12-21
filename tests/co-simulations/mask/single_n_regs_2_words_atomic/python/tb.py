import cosim


def test(main, const, iface):
    def check(expected):
        # The mask register and its looped-back status must agree after each change.
        mask = main.my_mask.read()
        assert mask == expected, f"mask: got {mask:#x}, want {expected:#x}"
        status = main.st.read()
        assert status == expected, f"status: got {status:#x}, want {expected:#x}"

    # Filling the 40-bit mask must include the upper eight bits.
    main.my_mask.set()
    check(2**main.WIDTH - 1)

    # Bit 39 is the highest valid bit in the second register.
    main.my_mask.set([])
    main.my_mask.set(39)
    check(0x8000000000)

    # Setting the low bit in each word must replace the previous high bit.
    main.my_mask.set([0, 32])
    check(0x0100000001)

    # Clearing the entire mask must zero both words.
    main.my_mask.set()
    main.my_mask.clear()
    check(0)

    # Clearing bit 32 must leave the lower word untouched.
    main.my_mask.set()
    main.my_mask.clear(32)
    check(0xfeffffffff)

    # Clearing the two endpoints must preserve all interior bits.
    main.my_mask.set()
    main.my_mask.clear([0, 39])
    check(0x7ffffffffe)

    # Inverting a mask containing only bit zero must leave just that bit clear.
    main.my_mask.clear()
    main.my_mask.set(0)
    main.my_mask.toggle()
    check(0xfffffffffe)

    # Toggling the top bit must leave the bottom bit clear.
    main.my_mask.toggle(39)
    check(0x7ffffffffe)

    # Toggling across the word boundary must preserve both cleared endpoints.
    main.my_mask.toggle([4, 32])
    check(0x7effffffee)

    # Adding the top bit must preserve the low bit in the other register.
    main.my_mask.set([0])
    main.my_mask.update_set([39])
    check(0x8000000001)

    # Updating both words must retain the previously set endpoints.
    main.my_mask.update_set([4, 32])
    check(0x8100000011)

    # Clearing bit 39 by update must preserve the other 39 bits.
    main.my_mask.set()
    main.my_mask.update_clear([39])
    check(0x7fffffffff)

    # Clearing one bit per word must leave bit 39 clear.
    main.my_mask.update_clear([8, 32])
    check(0x7efffffeff)

    # Repeated indices on both sides of the word boundary must leave both bits clear.
    main.my_mask.clear([31, 32, 31, 32])
    check(0xfe7fffffff)

    # Clearing each endpoint twice must preserve the gaps at bits 31 and 32.
    main.my_mask.update_clear([0, 39, 0, 39])
    check(0x7e7ffffffe)

    # Neither an empty selection nor None may trigger a multi-word update.
    before = (iface.read_count, iface.write_count)
    for update in (main.my_mask.update_set, main.my_mask.update_clear):
        for bits, error in (([], ValueError), (None, TypeError)):
            try:
                update(bits)
            except error:
                pass
            else:
                raise AssertionError(f"accepted invalid bit selection {bits!r}")
    assert (iface.read_count, iface.write_count) == before


if __name__ == "__main__":
    cosim.run(test)

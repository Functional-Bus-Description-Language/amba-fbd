import cosim


def test(main, const, iface):
    def check(expected):
        # The mask register and its looped-back status must agree after each change.
        mask = main.my_mask.read()
        assert mask == expected, f"mask: got {mask:#x}, want {expected:#x}"
        status = main.st.read()
        assert status == expected, f"status: got {status:#x}, want {expected:#x}"

    # Setting all bits must stop at the seven-bit field boundary.
    main.my_mask.set()
    check(2**main.WIDTH - 1)

    # Starting with an empty mask, bit four alone represents 16.
    main.my_mask.set([])
    main.my_mask.set(4)
    check(1 << 4)

    # A list of bit indices must select exactly the requested positions.
    main.my_mask.set([])
    main.my_mask.set([0, 2])
    check(0b0000101)

    # Clearing the entire mask must leave no bits set.
    main.my_mask.set([])
    main.my_mask.set()
    main.my_mask.clear()
    check(0)

    # Clearing the low bit must leave the six higher bits set.
    main.my_mask.set()
    main.my_mask.clear(0)
    check(0b1111110)

    # Clearing two nonadjacent bits must preserve the bits between them.
    main.my_mask.set()
    main.my_mask.clear([0, 3])
    check(0b1110110)

    # Toggling an empty mask must fill the field.
    main.my_mask.clear()
    main.my_mask.toggle()
    check(0b1111111)

    # Toggling bit three must leave its neighbors set.
    main.my_mask.toggle(3)
    check(0b1110111)

    # Toggling two more bits must leave bit three clear.
    main.my_mask.toggle([1, 2])
    check(0b1110001)

    # Updating an empty mask with bit two must set only that bit.
    main.my_mask.clear()
    main.my_mask.update_set(2)
    check(0b0000100)

    # Adding bits four and six must preserve bit two.
    main.my_mask.update_set([4, 6])
    check(0b1010100)

    # Clearing bit two by update must preserve the other six bits.
    main.my_mask.set()
    main.my_mask.update_clear(2)
    check(0b1111011)

    # Clearing both endpoints must keep the earlier gap at bit two.
    main.my_mask.update_clear([0, 6])
    check(0b0111010)

    # Listing bit two twice must still leave only that bit clear.
    main.my_mask.clear([2, 2])
    check(0b1111011)

    # Repeating bit four must clear it once and preserve the gap at bit two.
    main.my_mask.update_clear([4, 4])
    check(0b1101011)

    # An update needs at least one bit and must fail before reading the mask.
    before = (iface.read_count, iface.write_count)
    for update in (main.my_mask.update_set, main.my_mask.update_clear):
        for bits in ([], (), range(0), set()):
            try:
                update(bits)
            except ValueError as err:
                assert "empty" in str(err)
            else:
                raise AssertionError(f"accepted empty bit selection {bits!r}")
    assert (iface.read_count, iface.write_count) == before


if __name__ == "__main__":
    cosim.run(test)

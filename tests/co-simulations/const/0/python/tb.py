import cosim


def test(main, const, iface):
    # The scalar status must expose the package constant used by the HDL.
    expected = const["main"]["C"]
    got = main.st.read()
    assert got == expected, f"got {got}, want {expected}"

    # The status array must preserve the order of the package constant list.
    expected = const["main"]["CL"]
    got = main.stl.read()
    assert got == expected, f"got {got}, want {expected}"


if __name__ == "__main__":
    cosim.run(test)

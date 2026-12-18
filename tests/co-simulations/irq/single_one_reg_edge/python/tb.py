import cosim


def test(main, const, iface):
    # The unmasked IRQ has no software enable control.
    assert not hasattr(main, 'unmasked')

    # Start all inputs low so the first assertion produces a rising edge.
    main.alarm_trigger.write(0)
    main.unmasked_trigger.write(0)

    # Only the unmasked IRQ should fire. Enabling the alarm while high
    # must not replay the edge that occurred while it was disabled.
    assert main.alarm.is_enabled() is True
    main.alarm.disable()
    assert main.alarm.is_enabled() is False
    main.alarm_trigger.write(1)
    main.unmasked_trigger.write(1)
    main.alarm.enable()
    assert main.alarm.is_enabled() is True
    assert main.alarm_cnt.read() == 0
    assert main.unmasked_cnt.read() == 1

    # Each new edge increments both counters, keeping unmasked one ahead.
    for count in range(1, 4):
        main.alarm_trigger.write(0)
        main.unmasked_trigger.write(0)
        main.alarm_trigger.write(1)
        main.unmasked_trigger.write(1)
        assert main.alarm_cnt.read() == count
        assert main.unmasked_cnt.read() == count + 1


if __name__ == "__main__":
    cosim.run(test)

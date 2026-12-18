import sys

import amba_fbd
import cosim

iface = cosim.Iface(sys.argv[1], sys.argv[2])
try:
    main, _ = amba_fbd.generate(iface, sys.argv[3])
    # The unmasked IRQ has no software enable control.
    assert not hasattr(main, 'unmasked')

    # Start all inputs low so the first assertion produces a rising edge.
    main.alarm_trigger.write(0)
    main.unmasked_trigger.write(0)
    main.events_trigger.write(0)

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

    # Events 0 and 31 share a register. Event 32 needs a second read-modify-write.
    main.events.enable([0, 31, 32])
    assert iface.rmw_count == 2
    assert main.events.is_enabled(31) is True

    # Hold all inputs high. Enabled events count once and disabled events stay at zero.
    all_events = (1 << 33) - 1
    main.events_trigger.write(all_events)
    main.events_trigger.write(all_events)
    assert main.events_cnt.read() == [1] + [0] * 30 + [1, 1]

    # Event 31 alone should miss the second edge, even after re-enabling it.
    main.events.disable(31)
    assert main.events.is_enabled(31) is False
    assert main.events.is_enabled(0) is True
    assert main.events.is_enabled(32) is True
    main.events_trigger.write(0)
    main.events_trigger.write(all_events)
    main.events.enable(31)
    assert main.events_cnt.read([0, 31, 32]) == [2, 1, 2]

    # Disable events across both registers so only event 31 catches up.
    main.events.disable([0, 32])
    assert main.events.is_enabled(0) is False
    assert main.events.is_enabled(31) is True
    assert main.events.is_enabled(32) is False
    main.events_trigger.write(0)
    main.events_trigger.write(all_events)
    assert main.events_cnt.read([0, 31, 32]) == [2, 2, 2]

    # Reject indices outside 0..32 before enabling any item in the list.
    for idx in [-1, 33]:
        try:
            main.events.enable([0, idx])
        except IndexError:
            pass
        else:
            raise AssertionError(f"accepted invalid IRQ index {idx}")
        assert not main.events.is_enabled(0)
except Exception:
    iface.end(1)
    raise

iface.end(0)

# Test plan

Version 1.2 is offline. Local versus uses two controllers on one device.

## In development

- Rollback netcode. Compare per-frame state checksums under late, missing and reordered inputs. Verify snapshot restore, audio continuity and safe exit after a disconnect.
- Local Wi-Fi play. Run the same match on two physical devices with different displays. Check discovery or manual pairing, settings compatibility, timeouts and resync.

The early same-machine experiment used two processes. It does not establish Wi-Fi compatibility or readiness for online matches.

## Help wanted

- Repeat an exact combo in each aspect ratio. Include the starting distance and which corner. Try wall carries and projectiles.
- Compare input latency with high-speed footage, the same controller, refresh rate and filter. Report the sample size, median and range.
- Test both gamepads and reconnect them between rounds. Include the controller mode.
- Record an input replay, change nothing, replay it and report the first divergent frame.

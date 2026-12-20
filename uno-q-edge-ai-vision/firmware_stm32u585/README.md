# STM32U585 real-time side — design notes

Code is written once the board is on hand (Arduino App Lab MCU sketch /
Zephyr-based core). Design fixed now so deployment is mechanical:

- **Fixed-period loop** (start 100 Hz, tune after jitter measurement):
  read latest bridge message, update outputs, kick watchdog.
- **Inputs:** bridge messages per `src/bridge_protocol.py`
  (seq, timestamps, persons, best_score, cx, cy).
- **Outputs v1:** LED matrix = person count / left-centre-right arrow
  from `cx`. **Outputs v2 (if actuator available):** servo tracking `cx`
  with a simple P/PI controller — ties into control background.
- **Safety:** if no message for > 500 ms, go to safe state (LED off /
  servo centred). Camera unplug test is part of the checklist.
- **Latency ack:** echo `seq` back to Linux with MCU receive timestamp so
  frame→action latency is computed from logs, not guessed.
- **No dynamic allocation** in the loop; static buffers only.

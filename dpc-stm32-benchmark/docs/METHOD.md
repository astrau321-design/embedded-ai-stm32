# Method and limits
Simulation: first-order DC motor speed model, 100 Hz, load disturbance at 1.8 s.
MPC teaching version: constant-input horizon search. DPC: 16-unit tanh MLP
imitating the MPC policy. Target numbers will replace simulation numbers
only after measurement on the STM32 board (DWT cycles, linker map RAM/Flash).

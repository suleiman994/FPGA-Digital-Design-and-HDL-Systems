# ملخص عربي — FPGA Digital Design

```text
LUT:
combinational logic
```

```text
Flip-Flop:
stored state
```

```text
BRAM:
on-chip memory
```

```text
DSP Slice:
multiply and accumulate
```

## Flow

```text
RTL
→
Simulation
→
Synthesis
→
Timing Constraints
→
Place and Route
→
Bitstream
```

## Timing

```text
Slack
=
required time
-
arrival time
```

```text
slack >= 0
→ timing met
```

## Pipelining

```text
shorter critical path
→ higher Fmax
```

لكن:

```text
more registers
more latency cycles
```

## CDC

```text
single control bit
→ two-flip-flop synchronizer
```

```text
multi-bit stream
→ asynchronous FIFO or handshake
```

الشرح الكامل و60 سؤال مع الإجابات موجودة داخل README.

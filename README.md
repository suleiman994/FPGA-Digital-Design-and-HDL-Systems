<div align="center">

# FPGA Digital Design and HDL Systems

### LUTs · Flip-Flops · BRAM · DSP · FSM · Verilog · Simulation · Synthesis · Timing · Pipelining · Fixed Point · CDC

**Embedded Systems, FPGA, GPU, ASIC and PCB — Phase 5**

</div>

---

## Project Objective

This repository models FPGA architecture and implements synthesizable HDL examples.

```text
requirements
→
RTL
→
simulation
→
synthesis
→
timing analysis
→
placement and routing
→
hardware validation
```

Included:

- Python digital-logic models.
- Full adder and ripple-carry adder.
- Counter, PWM, UART, traffic-light FSM, FIR, and CDC synchronizer.
- Synthesizable Verilog RTL and testbench.
- Critical-path, slack, Fmax, latency, and throughput analysis.
- Resource scaling for LUTs, registers, DSPs, and BRAM.
- Fixed-point FIR accuracy study.
- Clock-domain crossing and conceptual MTBF trend.
- Nine figures, one GIF, CSV results, JSON summary, tests, Arabic notes, and exactly 60 Q&A.

---

# 1. FPGA

An FPGA is a reconfigurable digital device containing programmable logic, routing, memories, arithmetic blocks, and I/O.

# 2. Configuration Memory

Configuration memory stores the programmed hardware structure.

# 3. LUT

A lookup table implements a small combinational truth table.

# 4. Flip-Flop

A flip-flop stores one bit on a clock edge.

# 5. CLB

A configurable logic block combines LUTs, registers, carry logic, and local routing.

# 6. Carry Chain

A carry chain accelerates arithmetic carry propagation.

# 7. Block RAM

Block RAM provides larger synchronous on-chip memory.

# 8. Distributed RAM

Distributed RAM uses LUT resources as small memories.

# 9. DSP Slice

A DSP slice implements fast multiplication, addition, accumulation, and related arithmetic.

# 10. I/O Bank

An I/O bank connects FPGA logic to external pins and voltage standards.

# 11. Clock Network

A clock network distributes low-skew clock signals.

# 12. PLL

A phase-locked loop generates or conditions clocks.

# 13. MMCM

A mixed-mode clock manager creates phase and frequency relationships.

# 14. Transceiver

A high-speed serial transceiver handles multi-gigabit links.

# 15. Combinational Logic

Combinational outputs depend only on current inputs.

# 16. Sequential Logic

Sequential outputs depend on current inputs and stored state.

# 17. Synchronous Design

A synchronous design updates state on clock edges.

# 18. Asynchronous Logic

Asynchronous logic changes without a shared clock and requires careful timing analysis.

# 19. Boolean Algebra

Boolean algebra describes binary logic relationships.

# 20. Truth Table

A truth table lists outputs for every input combination.

# 21. Full Adder

A full adder adds two bits and a carry input.

# 22. Ripple-Carry Adder

A ripple-carry adder connects full adders through a carry chain.

# 23. Finite-State Machine

An FSM represents behavior using states, transitions, inputs, and outputs.

# 24. Moore Machine

A Moore machine derives outputs from state.

# 25. Mealy Machine

A Mealy machine derives outputs from state and inputs.

# 26. HDL

A hardware description language describes digital structure and behavior.

# 27. Verilog

Verilog is a widely used HDL for RTL design and verification.

# 28. SystemVerilog

SystemVerilog extends Verilog with stronger design and verification features.

# 29. VHDL

VHDL is a strongly typed HDL used in FPGA and ASIC design.

# 30. RTL

Register-transfer level describes state transfers and combinational operations between registers.

# 31. Blocking Assignment

Blocking assignment executes immediately inside a procedural block.

# 32. Nonblocking Assignment

Nonblocking assignment schedules updates and is normally used in clocked logic.

# 33. Testbench

A testbench drives inputs and checks outputs in simulation.

# 34. Simulation

Simulation evaluates HDL behavior without creating hardware.

# 35. Synthesis

Synthesis maps RTL into gates, LUTs, registers, memories, and arithmetic resources.

# 36. Elaboration

Elaboration resolves hierarchy, parameters, and generated structures.

# 37. Implementation

Implementation places and routes the synthesized design.

# 38. Timing Constraint

A timing constraint defines required clocks, I/O delays, and exceptions.

# 39. Setup Time

Setup time is the required data stability before a clock edge.

# 40. Hold Time

Hold time is the required data stability after a clock edge.

# 41. Slack

Slack is required time minus arrival time.

# 42. Timing Closure

Timing closure means all required paths satisfy timing constraints.

# 43. Critical Path

The critical path is the slowest timing path limiting clock frequency.

# 44. Pipelining

Pipelining inserts registers to shorten combinational paths.

# 45. Latency

Latency is the time or cycles from input to corresponding output.

# 46. Throughput

Throughput is the number of completed results per unit time.

# 47. Initiation Interval

Initiation interval is the cycle spacing between accepted inputs.

# 48. Parallelism

Parallelism duplicates hardware to process multiple operations simultaneously.

# 49. Resource Utilization

Resource utilization compares used LUTs, registers, DSPs, and memories with device capacity.

# 50. Fixed-Point Arithmetic

Fixed-point arithmetic represents fractional values using an implicit binary scale.

# 51. Quantization

Quantization maps continuous values to finite digital levels.

# 52. Overflow

Overflow occurs when a result exceeds the representable range.

# 53. Saturation

Saturation clamps an overflowing value to the nearest representable limit.

# 54. PWM

PWM controls average output through pulse duty cycle.

# 55. UART Transmitter

A UART transmitter serializes start, data, and stop bits.

# 56. Clock-Domain Crossing

A clock-domain crossing transfers information between unrelated clocks.

# 57. Metastability

Metastability is an uncertain temporary flip-flop state caused by timing violation.

# 58. Synchronizer

A synchronizer reduces the probability that metastability propagates.

# 59. Asynchronous FIFO

An asynchronous FIFO transfers multi-bit streams across clock domains.

# 60. Main Lesson

FPGA design requires functional correctness, synthesizable RTL, timing closure, CDC safety, resource control, and hardware validation.

---

# Generated Results

<p align="center"><img src="./results/figures/01_fpga_architecture.png" width="970"></p>
<p align="center"><img src="./results/figures/02_combinational_sequential_logic.png" width="950"></p>
<p align="center"><img src="./results/figures/03_timing_and_pipelining.png" width="950"></p>
<p align="center"><img src="./results/figures/04_resource_utilization.png" width="950"></p>
<p align="center"><img src="./results/figures/05_fixed_point_fir.png" width="950"></p>
<p align="center"><img src="./results/figures/06_clock_domain_crossing.png" width="950"></p>
<p align="center"><img src="./results/figures/07_pwm_uart_waveforms.png" width="950"></p>
<p align="center"><img src="./results/figures/08_throughput_latency_tradeoff.png" width="950"></p>
<p align="center"><img src="./results/figures/09_fpga_design_summary.png" width="930"></p>
<p align="center"><img src="./results/animations/traffic_light_fsm.gif" width="850"></p>

---

# Project Structure

```text
fpga-digital-design-and-hdl-systems/
├── README.md
├── requirements.txt
├── run.py
├── hdl/
│   ├── rtl/
│   │   ├── counter.v
│   │   ├── pwm.v
│   │   ├── traffic_light_fsm.v
│   │   ├── uart_tx.v
│   │   ├── fir_accelerator.v
│   │   └── cdc_synchronizer.v
│   └── tb/tb_counter.v
├── src/
│   ├── digital/logic_models.py
│   └── analysis/timing_analysis.py
├── experiments/fpga_digital_design.py
├── tests/test_fpga_digital_design.py
├── results/
└── docs/exam_notes_ar.md
```

---

# Installation and Run

```bash
git clone https://github.com/suleiman994/FPGA-Digital-Design-and-HDL-Systems.git
cd FPGA-Digital-Design-and-HDL-Systems
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 run.py
pytest -q
```

---

# Questions and Answers

## 1. What is an FPGA?

**Answer:** A reconfigurable digital device.

## 2. What stores FPGA configuration?

**Answer:** Configuration memory.

## 3. What does a LUT implement?

**Answer:** A small combinational truth table.

## 4. What does a flip-flop store?

**Answer:** One bit of synchronous state.

## 5. What is a CLB?

**Answer:** A configurable logic block.

## 6. Why are carry chains useful?

**Answer:** They accelerate arithmetic.

## 7. What is Block RAM?

**Answer:** Dedicated on-chip memory.

## 8. What is distributed RAM?

**Answer:** LUT-based memory.

## 9. What is a DSP slice?

**Answer:** Dedicated arithmetic hardware.

## 10. What is an I/O bank?

**Answer:** A group of configurable external pins.

## 11. Why use dedicated clock networks?

**Answer:** To reduce clock skew.

## 12. What does a PLL do?

**Answer:** Generates or conditions clocks.

## 13. What does an MMCM do?

**Answer:** Creates clock frequency and phase relationships.

## 14. What is a transceiver?

**Answer:** A high-speed serial interface block.

## 15. What is combinational logic?

**Answer:** Logic without stored state.

## 16. What is sequential logic?

**Answer:** Logic using stored state.

## 17. What is synchronous design?

**Answer:** State changes on clock edges.

## 18. What is asynchronous logic?

**Answer:** Logic without one shared clock.

## 19. What is Boolean algebra?

**Answer:** Mathematics of binary logic.

## 20. What is a truth table?

**Answer:** All input-output combinations.

## 21. What is a full adder?

**Answer:** A one-bit adder with carry.

## 22. What is a ripple-carry adder?

**Answer:** Cascaded full adders.

## 23. What is an FSM?

**Answer:** A state-based control model.

## 24. What is a Moore machine?

**Answer:** Outputs depend on state.

## 25. What is a Mealy machine?

**Answer:** Outputs depend on state and inputs.

## 26. What is an HDL?

**Answer:** A language for describing hardware.

## 27. What is Verilog?

**Answer:** A hardware description language.

## 28. What is SystemVerilog?

**Answer:** An extension of Verilog.

## 29. What is VHDL?

**Answer:** A strongly typed HDL.

## 30. What is RTL?

**Answer:** Register-transfer-level design.

## 31. When is blocking assignment common?

**Answer:** Combinational procedural logic.

## 32. When is nonblocking assignment common?

**Answer:** Clocked sequential logic.

## 33. What is a testbench?

**Answer:** Simulation stimulus and checking code.

## 34. What is simulation?

**Answer:** Behavior evaluation without hardware generation.

## 35. What is synthesis?

**Answer:** Mapping RTL to hardware resources.

## 36. What is elaboration?

**Answer:** Resolving hierarchy and parameters.

## 37. What is implementation?

**Answer:** Placement and routing.

## 38. What is a timing constraint?

**Answer:** A required clock or I/O timing rule.

## 39. What is setup time?

**Answer:** Required stability before a clock edge.

## 40. What is hold time?

**Answer:** Required stability after a clock edge.

## 41. What is slack?

**Answer:** Required time minus arrival time.

## 42. What is timing closure?

**Answer:** All timing requirements are satisfied.

## 43. What is the critical path?

**Answer:** The slowest timing path.

## 44. Why pipeline logic?

**Answer:** To shorten paths and increase frequency.

## 45. What is latency?

**Answer:** Input-to-output delay.

## 46. What is throughput?

**Answer:** Results completed per unit time.

## 47. What is initiation interval?

**Answer:** Cycles between accepted inputs.

## 48. What is spatial parallelism?

**Answer:** Duplicating hardware operations.

## 49. What is resource utilization?

**Answer:** Used resources divided by available resources.

## 50. What is fixed-point arithmetic?

**Answer:** Integer arithmetic with an implied scale.

## 51. What is quantization?

**Answer:** Mapping values to finite levels.

## 52. What is overflow?

**Answer:** Exceeding numeric range.

## 53. What is saturation?

**Answer:** Clamping to the valid range.

## 54. What is PWM?

**Answer:** Pulse-width modulation.

## 55. What does a UART transmitter send?

**Answer:** Start, data, and stop bits.

## 56. What is a clock-domain crossing?

**Answer:** A transfer between unrelated clocks.

## 57. What is metastability?

**Answer:** An uncertain temporary flip-flop state.

## 58. What is a synchronizer?

**Answer:** A circuit reducing metastability propagation.

## 59. When is an asynchronous FIFO useful?

**Answer:** For multi-bit data streams across clock domains.

## 60. What is the next project?

**Answer:** Zynq SoC hardware/software co-design.

---

# Series Roadmap

- [x] Phase 1: Embedded systems and computer-architecture foundations
- [x] Phase 2: Microprocessors and microprocessor architectures
- [x] Phase 3: Real-time embedded systems
- [x] Phase 4: Embedded C/C++, interrupts, DMA, and peripherals
- [x] Phase 5: FPGA systems and digital hardware design
- [ ] Phase 6: Zynq SoC hardware/software co-design
- [ ] Phase 7: ASIC and ASSP architectures and design flow
- [ ] Phase 8: GPU and embedded-GPU computing
- [ ] Phase 9: PCB technology and embedded-hardware design
- [ ] Phase 10: Integrated heterogeneous real-time embedded system

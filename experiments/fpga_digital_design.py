"""Embedded Systems Series Phase 5: FPGA systems and digital hardware design."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.digital.logic_models import (
    Counter,
    TrafficLightFSM,
    fir_fixed_point,
    full_adder,
    pwm_waveform,
    ripple_carry_add,
    toggle_rate,
    two_flip_flop_synchronizer,
    uart_tx_bits,
)
from src.analysis.timing_analysis import (
    LogicStage,
    aggregate_resources,
    critical_path_delay,
    maximum_frequency_mhz,
    pipeline_metrics,
    resource_utilization,
    setup_slack,
    synchronizer_mtbf_seconds,
    throughput_latency_tradeoff,
)

FIG = ROOT / "results" / "figures"
ANI = ROOT / "results" / "animations"
MET = ROOT / "results" / "metrics"


def save_fpga_architecture() -> None:
    fig, ax = plt.subplots(figsize=(15, 7))
    ax.set_xlim(0, 15)
    ax.set_ylim(0, 7)
    ax.axis("off")

    labels = [
        (0.5, 4.8, "I/O Banks"),
        (2.5, 4.8, "Configurable\nLogic Blocks"),
        (5.0, 4.8, "DSP Slices"),
        (7.5, 4.8, "Block RAM"),
        (10.0, 4.8, "Clocking\nResources"),
        (12.5, 4.8, "High-Speed\nTransceivers"),
    ]
    for x, y, label in labels:
        ax.add_patch(
            plt.Rectangle(
                (x, y),
                1.8,
                1.0,
                fill=False,
                linewidth=2,
            )
        )
        ax.text(
            x + 0.9,
            y + 0.5,
            label,
            ha="center",
            va="center",
            fontsize=9.5,
        )

    lower = [
        (1.3, 2.0, "LUTs"),
        (3.5, 2.0, "Flip-Flops"),
        (5.7, 2.0, "Carry Chains"),
        (7.9, 2.0, "Routing"),
        (10.1, 2.0, "Configuration\nMemory"),
        (12.3, 2.0, "Embedded\nProcessors"),
    ]
    for x, y, label in lower:
        ax.add_patch(
            plt.Rectangle(
                (x, y),
                1.45,
                0.95,
                fill=False,
                linewidth=1.7,
            )
        )
        ax.text(
            x + 0.725,
            y + 0.475,
            label,
            ha="center",
            va="center",
            fontsize=9,
        )

    ax.text(
        7.5,
        6.4,
        "Typical FPGA Architecture",
        ha="center",
        fontsize=20,
    )
    ax.text(
        7.5,
        0.65,
        "Programmable logic combines configurable computation, storage, routing, clocking, and interfaces.",
        ha="center",
        fontsize=10.5,
    )
    fig.tight_layout()
    fig.savefig(
        FIG / "01_fpga_architecture.png",
        dpi=190,
    )
    plt.close(fig)


def logic_and_state_study():
    rows = []
    for a in [0, 1]:
        for b in [0, 1]:
            for carry in [0, 1]:
                total, carry_out = full_adder(a, b, carry)
                rows.append({
                    "a": a,
                    "b": b,
                    "carry_in": carry,
                    "sum": total,
                    "carry_out": carry_out,
                })
    truth_table = pd.DataFrame(rows)

    result, carry, trace = ripple_carry_add(
        0b10110101,
        0b01101111,
        width=8,
    )
    adder_trace = pd.DataFrame(trace)

    fsm = TrafficLightFSM()
    fsm_rows = []
    for tick in range(30):
        state = fsm.tick(reset=(tick == 0))
        fsm_rows.append({
            "tick": tick,
            **state,
        })
    fsm_table = pd.DataFrame(fsm_rows)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.3))
    axes[0].step(
        fsm_table["tick"],
        fsm_table["red"],
        where="post",
        label="red",
    )
    axes[0].step(
        fsm_table["tick"],
        fsm_table["green"] + 1.2,
        where="post",
        label="green + offset",
    )
    axes[0].step(
        fsm_table["tick"],
        fsm_table["yellow"] + 2.4,
        where="post",
        label="yellow + offset",
    )
    axes[0].set_xlabel("Clock tick")
    axes[0].set_ylabel("Output with offset")
    axes[0].set_title("Sequential Logic: Traffic-Light FSM")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].bar(
        adder_trace["bit"],
        adder_trace["carry_out"],
        label="carry out",
    )
    axes[1].plot(
        adder_trace["bit"],
        adder_trace["sum"],
        marker="o",
        label="sum bit",
    )
    axes[1].set_xlabel("Bit position")
    axes[1].set_ylabel("Logic value")
    axes[1].set_title(
        f"Combinational Ripple Adder: result={result}, carry={carry}"
    )
    axes[1].set_ylim(-0.1, 1.2)
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(
        FIG / "02_combinational_sequential_logic.png",
        dpi=190,
    )
    plt.close(fig)

    return truth_table, adder_trace, fsm_table


def timing_pipeline_study():
    stages = [
        LogicStage("Input decode", 1.2, 18, 12),
        LogicStage("Multiply A", 3.8, 20, 8, dsp_count=1),
        LogicStage("Multiply B", 3.6, 20, 8, dsp_count=1),
        LogicStage("Adder tree", 2.9, 42, 16),
        LogicStage("Saturation", 1.5, 24, 12),
        LogicStage("Output mux", 1.1, 14, 8),
    ]
    configs = {
        "Combinational": [],
        "One register": [3],
        "Two registers": [2, 4],
        "Three registers": [1, 3, 5],
    }
    rows = []
    for name, boundaries in configs.items():
        metrics = pipeline_metrics(
            stages,
            boundaries,
        )
        resources = aggregate_resources(
            stages,
            added_pipeline_registers=(
                len(boundaries) * 32
            ),
        )
        rows.append({
            "configuration": name,
            **metrics,
            **resources,
            "setup_slack_at_100MHz_ns": setup_slack(
                10.0,
                metrics["critical_path_ns"],
            ),
        })
    table = pd.DataFrame(rows)

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.3))
    axes[0].bar(
        table["configuration"],
        table["critical_path_ns"],
        label="critical path",
    )
    axes[0].axhline(
        10.0 - 0.35,
        linestyle="--",
        linewidth=1.4,
        label="100 MHz available path",
    )
    axes[0].set_ylabel("Delay [ns]")
    axes[0].set_title("Pipelining Reduces Critical Path")
    axes[0].tick_params(axis="x", rotation=20)
    axes[0].grid(True, axis="y", alpha=0.3)
    axes[0].legend()

    axes[1].plot(
        table["pipeline_stage_count"],
        table["fmax_mhz"],
        marker="o",
        label="Fmax",
    )
    axes[1].set_xlabel("Pipeline stage count")
    axes[1].set_ylabel("Estimated maximum frequency [MHz]")
    axes[1].set_title("Frequency–Latency Tradeoff")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(
        FIG / "03_timing_and_pipelining.png",
        dpi=190,
    )
    plt.close(fig)
    return table, stages


def resource_study(stages):
    available = {
        "lut_count": 53200,
        "register_count": 106400,
        "dsp_count": 220,
        "bram_count": 140,
    }
    designs = []
    for lanes in [1, 2, 4, 8, 16]:
        used = aggregate_resources(
            stages * lanes,
            added_pipeline_registers=96 * lanes,
        )
        utilization = resource_utilization(
            used,
            available,
        )
        designs.append({
            "parallel_lanes": lanes,
            **used,
            **{
                f"{key}_utilization": value
                for key, value in utilization.items()
            },
            "throughput_relative": lanes,
        })
    table = pd.DataFrame(designs)

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.3))
    for key, label in [
        ("lut_count_utilization", "LUT"),
        ("register_count_utilization", "Registers"),
        ("dsp_count_utilization", "DSP"),
        ("bram_count_utilization", "BRAM"),
    ]:
        axes[0].plot(
            table["parallel_lanes"],
            table[key],
            marker="o",
            label=label,
        )
    axes[0].set_xlabel("Parallel processing lanes")
    axes[0].set_ylabel("Device utilization")
    axes[0].set_title("FPGA Resource Scaling")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].bar(
        table["parallel_lanes"].astype(str),
        table["throughput_relative"],
    )
    axes[1].set_xlabel("Parallel lanes")
    axes[1].set_ylabel("Relative throughput")
    axes[1].set_title("Spatial Parallelism")
    axes[1].grid(True, axis="y", alpha=0.3)

    fig.tight_layout()
    fig.savefig(
        FIG / "04_resource_utilization.png",
        dpi=190,
    )
    plt.close(fig)
    return table


def fir_study():
    rng = np.random.default_rng(42)
    time = np.linspace(0, 1, 500, endpoint=False)
    signal = (
        0.75 * np.sin(2 * np.pi * 8 * time)
        + 0.25 * np.sin(2 * np.pi * 70 * time)
        + 0.04 * rng.normal(size=len(time))
    )
    coefficients = np.array(
        [0.05, 0.12, 0.20, 0.26, 0.20, 0.12, 0.05]
    )

    rows = []
    results = {}
    for bits in [8, 10, 12, 14, 16]:
        result = fir_fixed_point(
            signal,
            coefficients,
            data_bits=bits,
            coefficient_bits=bits,
            fractional_bits=max(bits - 4, 3),
        )
        rows.append({
            "total_bits": bits,
            "fractional_bits": max(bits - 4, 3),
            "rmse": result["rmse"],
            "maximum_absolute_error": (
                result["maximum_absolute_error"]
            ),
        })
        results[bits] = result
    table = pd.DataFrame(rows)

    selected = results[12]
    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.3))
    axes[0].plot(
        time[:180],
        selected["reference"][:180],
        label="floating reference",
    )
    axes[0].plot(
        time[:180],
        selected["output"][:180],
        linestyle="--",
        label="12-bit fixed point",
    )
    axes[0].set_xlabel("Time [s]")
    axes[0].set_ylabel("Amplitude")
    axes[0].set_title("Fixed-Point FIR Accelerator")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].semilogy(
        table["total_bits"],
        table["rmse"],
        marker="o",
        label="RMSE",
    )
    axes[1].semilogy(
        table["total_bits"],
        table["maximum_absolute_error"],
        marker="s",
        label="maximum error",
    )
    axes[1].set_xlabel("Fixed-point word length")
    axes[1].set_ylabel("Error")
    axes[1].set_title("Quantization Accuracy")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()

    fig.tight_layout()
    fig.savefig(
        FIG / "05_fixed_point_fir.png",
        dpi=190,
    )
    plt.close(fig)
    return table


def cdc_study():
    sample_count = 220
    async_signal = np.zeros(sample_count, dtype=np.uint8)
    transitions = [13, 29, 44, 73, 91, 122, 157, 181, 205]
    state = 0
    for index in range(sample_count):
        if index in transitions:
            state ^= 1
        async_signal[index] = state

    first, second = two_flip_flop_synchronizer(
        async_signal
    )

    rows = []
    for resolution_ns in [0.5, 1.0, 1.5, 2.0, 3.0]:
        rows.append({
            "resolution_time_ns": resolution_ns,
            "mtbf_seconds": synchronizer_mtbf_seconds(
                destination_clock_hz=100e6,
                asynchronous_toggle_hz=2e6,
                resolution_time_ns=resolution_ns,
            ),
        })
    table = pd.DataFrame(rows)

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.3))
    axes[0].step(
        np.arange(80),
        async_signal[:80],
        where="post",
        label="asynchronous input",
    )
    axes[0].step(
        np.arange(80),
        first[:80] + 1.2,
        where="post",
        label="first synchronizer FF + offset",
    )
    axes[0].step(
        np.arange(80),
        second[:80] + 2.4,
        where="post",
        label="second synchronizer FF + offset",
    )
    axes[0].set_xlabel("Destination clock sample")
    axes[0].set_ylabel("Logic level with offset")
    axes[0].set_title("Two-Flip-Flop CDC Synchronizer")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].semilogy(
        table["resolution_time_ns"],
        table["mtbf_seconds"],
        marker="o",
    )
    axes[1].set_xlabel("Metastability resolution time [ns]")
    axes[1].set_ylabel("Conceptual MTBF [s]")
    axes[1].set_title("Synchronizer Reliability Trend")
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(
        FIG / "06_clock_domain_crossing.png",
        dpi=190,
    )
    plt.close(fig)
    return table


def peripheral_waveforms():
    duties = [0.2, 0.5, 0.8]
    pwm_rows = []
    for duty in duties:
        waveform = pwm_waveform(
            duty,
            period_ticks=40,
            periods=3,
        )
        for index, value in enumerate(waveform):
            pwm_rows.append({
                "duty_cycle": duty,
                "tick": index,
                "output": int(value),
            })
    pwm_table = pd.DataFrame(pwm_rows)

    uart_bits = uart_tx_bits(0xA5)
    uart_table = pd.DataFrame({
        "bit_index": np.arange(len(uart_bits)),
        "level": uart_bits,
        "meaning": (
            ["start"]
            + [f"data_{index}" for index in range(8)]
            + ["stop"]
        ),
    })

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.3))
    for duty, group in pwm_table.groupby("duty_cycle"):
        axes[0].step(
            group["tick"],
            group["output"] + 1.3 * duties.index(duty),
            where="post",
            label=f"duty={duty:.0%}",
        )
    axes[0].set_xlabel("Clock tick")
    axes[0].set_ylabel("PWM level with offset")
    axes[0].set_title("PWM Hardware Waveforms")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    axes[1].step(
        uart_table["bit_index"],
        uart_table["level"],
        where="post",
        marker="o",
    )
    axes[1].set_xticks(
        uart_table["bit_index"]
    )
    axes[1].set_xticklabels(
        uart_table["meaning"],
        rotation=35,
    )
    axes[1].set_ylim(-0.2, 1.2)
    axes[1].set_ylabel("TX level")
    axes[1].set_title("UART Frame for 0xA5")
    axes[1].grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig(
        FIG / "07_pwm_uart_waveforms.png",
        dpi=190,
    )
    plt.close(fig)
    return pwm_table, uart_table


def throughput_study(timing_table):
    rows = []
    for _, row in timing_table.iterrows():
        for sample_count in [1, 16, 256, 4096]:
            metrics = throughput_latency_tradeoff(
                int(row["pipeline_stage_count"]),
                float(row["fmax_mhz"]),
                sample_count,
            )
            rows.append({
                "configuration": row["configuration"],
                "sample_count": sample_count,
                **metrics,
            })
    table = pd.DataFrame(rows)

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.3))
    for name, group in table.groupby("configuration"):
        axes[0].plot(
            group["sample_count"],
            group["effective_throughput_samples_per_s"],
            marker="o",
            label=name,
        )
    axes[0].set_xscale("log")
    axes[0].set_xlabel("Number of processed samples")
    axes[0].set_ylabel("Effective throughput [samples/s]")
    axes[0].set_title("Pipeline Fill and Sustained Throughput")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend(fontsize=8)

    selected = table[
        table["sample_count"] == 256
    ]
    axes[1].bar(
        selected["configuration"],
        selected["latency_ns"],
    )
    axes[1].set_ylabel("Pipeline latency [ns]")
    axes[1].set_title("Latency at Each Pipeline Depth")
    axes[1].tick_params(axis="x", rotation=20)
    axes[1].grid(True, axis="y", alpha=0.3)

    fig.tight_layout()
    fig.savefig(
        FIG / "08_throughput_latency_tradeoff.png",
        dpi=190,
    )
    plt.close(fig)
    return table


def synthesis_summary(timing_table, resource_table, fir_table):
    selected_timing = timing_table.sort_values(
        "fmax_mhz",
        ascending=False,
    ).iloc[0]
    selected_resource = resource_table[
        resource_table["parallel_lanes"] == 4
    ].iloc[0]
    selected_fir = fir_table[
        fir_table["total_bits"] == 12
    ].iloc[0]

    rows = [
        {
            "metric": "Estimated Fmax [MHz]",
            "value": float(selected_timing["fmax_mhz"]),
        },
        {
            "metric": "Pipeline latency [cycles]",
            "value": float(selected_timing["latency_cycles"]),
        },
        {
            "metric": "4-lane LUT utilization [%]",
            "value": 100.0 * float(
                selected_resource["lut_count_utilization"]
            ),
        },
        {
            "metric": "4-lane DSP utilization [%]",
            "value": 100.0 * float(
                selected_resource["dsp_count_utilization"]
            ),
        },
        {
            "metric": "12-bit FIR RMSE",
            "value": float(selected_fir["rmse"]),
        },
    ]
    table = pd.DataFrame(rows)

    fig, ax = plt.subplots(figsize=(11, 5.3))
    ax.bar(
        table["metric"],
        table["value"],
    )
    ax.set_ylabel("Value")
    ax.set_title("FPGA Design Summary")
    ax.tick_params(axis="x", rotation=25)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(
        FIG / "09_fpga_design_summary.png",
        dpi=190,
    )
    plt.close(fig)
    return table


def save_fsm_animation(fsm_table):
    fig, ax = plt.subplots(figsize=(8.5, 6.0))
    positions = {
        "RED": (0.5, 0.75),
        "GREEN": (0.2, 0.25),
        "YELLOW": (0.8, 0.25),
    }

    def update(frame_index):
        ax.clear()
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        current = fsm_table.iloc[frame_index]["state"]
        for state, (x, y) in positions.items():
            ax.scatter(
                [x],
                [y],
                s=1200,
                alpha=0.35 if state == current else 0.12,
            )
            ax.text(
                x,
                y,
                state,
                ha="center",
                va="center",
                fontsize=12,
            )
        arrows = [
            ("RED", "GREEN"),
            ("GREEN", "YELLOW"),
            ("YELLOW", "RED"),
        ]
        for source, destination in arrows:
            sx, sy = positions[source]
            dx, dy = positions[destination]
            ax.annotate(
                "",
                xy=(dx, dy),
                xytext=(sx, sy),
                arrowprops={
                    "arrowstyle": "->",
                    "linewidth": 1.4,
                    "connectionstyle": "arc3,rad=0.18",
                },
            )
        ax.set_title(
            f"Traffic-Light FSM | tick={frame_index} | state={current}"
        )
        fig.tight_layout()
        return []

    animation = FuncAnimation(
        fig,
        update,
        frames=len(fsm_table),
        interval=260,
        blit=False,
    )
    animation.save(
        ANI / "traffic_light_fsm.gif",
        writer=PillowWriter(fps=4),
        dpi=82,
    )
    plt.close(fig)


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    ANI.mkdir(parents=True, exist_ok=True)
    MET.mkdir(parents=True, exist_ok=True)

    save_fpga_architecture()
    truth_table, adder_trace, fsm_table = logic_and_state_study()
    timing_table, stages = timing_pipeline_study()
    resource_table = resource_study(stages)
    fir_table = fir_study()
    cdc_table = cdc_study()
    pwm_table, uart_table = peripheral_waveforms()
    throughput_table = throughput_study(timing_table)
    summary_table = synthesis_summary(
        timing_table,
        resource_table,
        fir_table,
    )
    save_fsm_animation(fsm_table)

    outputs = {
        "full_adder_truth_table.csv": truth_table,
        "ripple_adder_trace.csv": adder_trace,
        "fsm_trace.csv": fsm_table,
        "timing_pipeline_metrics.csv": timing_table,
        "resource_scaling.csv": resource_table,
        "fixed_point_fir_metrics.csv": fir_table,
        "cdc_mtbf_metrics.csv": cdc_table,
        "pwm_waveforms.csv": pwm_table,
        "uart_frame.csv": uart_table,
        "throughput_latency.csv": throughput_table,
        "fpga_design_summary.csv": summary_table,
    }
    for filename, table in outputs.items():
        table.to_csv(
            MET / filename,
            index=False,
        )

    best_timing = timing_table.sort_values(
        "fmax_mhz",
        ascending=False,
    ).iloc[0].to_dict()
    summary = {
        "series": (
            "Embedded Systems, FPGA, GPU, ASIC and PCB"
        ),
        "phase": 5,
        "topic": "FPGA systems and digital hardware design",
        "best_pipeline_configuration": best_timing,
        "fir_12_bit": (
            fir_table[
                fir_table["total_bits"] == 12
            ].iloc[0].to_dict()
        ),
        "important_notes": [
            "An FPGA implements spatial hardware structures rather than executing every operation sequentially like a CPU.",
            "LUTs implement combinational truth tables, while flip-flops store synchronous state.",
            "Block RAM stores larger on-chip memories and DSP slices accelerate multiply-accumulate operations.",
            "Simulation verifies functional behavior; synthesis maps RTL into hardware resources; implementation places and routes those resources.",
            "Nonblocking assignments are normally used for clocked sequential logic, while blocking assignments are commonly used for combinational procedural logic.",
            "Setup slack must remain nonnegative after accounting for path delay, clock uncertainty, and setup time.",
            "Pipelining raises maximum frequency and throughput but adds registers and latency cycles.",
            "Fixed-point arithmetic reduces resource cost but introduces quantization and overflow risk.",
            "Clock-domain crossings require synchronizers, handshakes, asynchronous FIFOs, or other protocol-specific structures.",
            "A two-flip-flop synchronizer is appropriate for a single slowly changing control bit, not for a multi-bit bus.",
            "Resource utilization, timing closure, power, and I/O constraints must be validated using the target FPGA toolchain.",
            "The included Verilog is educational and should be synthesized, constrained, simulated, and reviewed before hardware deployment.",
        ],
    }
    (
        MET / "experiment_summary.json"
    ).write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8",
    )

    if best_timing["fmax_mhz"] <= 100.0:
        raise RuntimeError("Pipelined design did not exceed 100 MHz")
    if float(
        fir_table[
            fir_table["total_bits"] == 16
        ]["rmse"].iloc[0]
    ) >= float(
        fir_table[
            fir_table["total_bits"] == 8
        ]["rmse"].iloc[0]
    ):
        raise RuntimeError("Fixed-point accuracy did not improve")
    if int(
        resource_table["dsp_count"].max()
    ) > 220:
        raise RuntimeError("Resource model exceeds target DSP capacity")

    print(
        "FPGA digital design and HDL project completed successfully."
    )


if __name__ == "__main__":
    main()

"""FPGA timing, pipelining, resource, and CDC analysis helpers."""

from __future__ import annotations

from dataclasses import dataclass
import math
import numpy as np


@dataclass(frozen=True)
class LogicStage:
    name: str
    delay_ns: float
    lut_count: int
    register_count: int
    dsp_count: int = 0
    bram_count: int = 0


def critical_path_delay(
    stages: list[LogicStage],
) -> float:
    return float(
        sum(stage.delay_ns for stage in stages)
    )


def setup_slack(
    clock_period_ns: float,
    path_delay_ns: float,
    clock_uncertainty_ns: float = 0.2,
    setup_time_ns: float = 0.15,
) -> float:
    return float(
        clock_period_ns
        - clock_uncertainty_ns
        - setup_time_ns
        - path_delay_ns
    )


def maximum_frequency_mhz(
    path_delay_ns: float,
    clock_uncertainty_ns: float = 0.2,
    setup_time_ns: float = 0.15,
) -> float:
    required_period = (
        path_delay_ns
        + clock_uncertainty_ns
        + setup_time_ns
    )
    return float(
        1000.0
        / max(
            required_period,
            1e-12,
        )
    )


def partition_pipeline(
    stages: list[LogicStage],
    register_boundaries: list[int],
) -> list[list[LogicStage]]:
    boundaries = sorted(
        set(
            int(value)
            for value in register_boundaries
            if 0 < int(value) < len(stages)
        )
    )
    groups = []
    start = 0
    for boundary in boundaries + [len(stages)]:
        groups.append(stages[start:boundary])
        start = boundary
    return groups


def pipeline_metrics(
    stages: list[LogicStage],
    register_boundaries: list[int],
    clock_uncertainty_ns: float = 0.2,
    setup_time_ns: float = 0.15,
) -> dict:
    groups = partition_pipeline(
        stages,
        register_boundaries,
    )
    group_delays = [
        critical_path_delay(group)
        for group in groups
    ]
    slowest = max(group_delays, default=0.0)
    fmax = maximum_frequency_mhz(
        slowest,
        clock_uncertainty_ns,
        setup_time_ns,
    )
    latency_cycles = len(groups)
    return {
        "pipeline_stage_count": len(groups),
        "group_delays_ns": group_delays,
        "critical_path_ns": slowest,
        "fmax_mhz": fmax,
        "latency_cycles": latency_cycles,
        "initiation_interval_cycles": 1,
        "throughput_samples_per_second": fmax * 1e6,
    }


def aggregate_resources(
    stages: list[LogicStage],
    added_pipeline_registers: int = 0,
) -> dict:
    return {
        "lut_count": int(
            sum(stage.lut_count for stage in stages)
        ),
        "register_count": int(
            sum(stage.register_count for stage in stages)
            + added_pipeline_registers
        ),
        "dsp_count": int(
            sum(stage.dsp_count for stage in stages)
        ),
        "bram_count": int(
            sum(stage.bram_count for stage in stages)
        ),
    }


def resource_utilization(
    used: dict[str, int],
    available: dict[str, int],
) -> dict[str, float]:
    result = {}
    for key, available_value in available.items():
        result[key] = float(
            used.get(key, 0)
            / max(
                available_value,
                1,
            )
        )
    return result


def synchronizer_mtbf_seconds(
    destination_clock_hz: float,
    asynchronous_toggle_hz: float,
    resolution_time_ns: float,
    technology_tau_ps: float = 35.0,
    constant: float = 1e-9,
) -> float:
    exponent = (
        float(resolution_time_ns) * 1e-9
        / (
            float(technology_tau_ps) * 1e-12
        )
    )
    return float(
        math.exp(
            min(
                exponent,
                700.0,
            )
        )
        / max(
            float(destination_clock_hz)
            * float(asynchronous_toggle_hz)
            * float(constant),
            1e-300,
        )
    )


def throughput_latency_tradeoff(
    stage_count: int,
    fmax_mhz: float,
    sample_count: int,
) -> dict:
    clock_period_s = 1.0 / (
        float(fmax_mhz) * 1e6
    )
    latency_s = stage_count * clock_period_s
    total_time_s = (
        stage_count
        + max(
            int(sample_count) - 1,
            0,
        )
    ) * clock_period_s
    return {
        "latency_ns": latency_s * 1e9,
        "total_time_us": total_time_s * 1e6,
        "effective_throughput_samples_per_s": (
            sample_count
            / max(
                total_time_s,
                1e-15,
            )
        ),
    }

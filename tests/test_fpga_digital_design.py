"""Tests for FPGA digital design and HDL systems."""

import numpy as np
import pytest

from src.digital.logic_models import (
    Counter,
    TrafficLightFSM,
    fir_fixed_point,
    full_adder,
    pwm_waveform,
    ripple_carry_add,
    two_flip_flop_synchronizer,
    uart_tx_bits,
)
from src.analysis.timing_analysis import (
    LogicStage,
    aggregate_resources,
    maximum_frequency_mhz,
    pipeline_metrics,
    setup_slack,
    synchronizer_mtbf_seconds,
)


def test_full_adder_truth_table() -> None:
    assert full_adder(0, 0, 0) == (0, 0)
    assert full_adder(1, 1, 0) == (0, 1)
    assert full_adder(1, 1, 1) == (1, 1)


def test_ripple_adder() -> None:
    result, carry, trace = ripple_carry_add(
        0xB5,
        0x6F,
        8,
    )
    assert result == ((0xB5 + 0x6F) & 0xFF)
    assert carry == 1
    assert len(trace) == 8


def test_counter_wrap_and_reset() -> None:
    counter = Counter(width=3)
    for _ in range(8):
        counter.tick()
    assert counter.value == 0
    counter.tick()
    assert counter.value == 1
    assert counter.tick(reset=True) == 0


def test_fsm_sequence() -> None:
    fsm = TrafficLightFSM()
    states = []
    for tick in range(16):
        states.append(
            fsm.tick(reset=(tick == 0))["state"]
        )
    assert "RED" in states
    assert "GREEN" in states
    assert "YELLOW" in states


def test_pwm_duty_cycle() -> None:
    waveform = pwm_waveform(
        0.25,
        period_ticks=100,
        periods=4,
    )
    assert np.mean(waveform) == pytest.approx(0.25)


def test_uart_frame() -> None:
    bits = uart_tx_bits(0xA5)
    assert bits[0] == 0
    assert bits[-1] == 1
    assert len(bits) == 10
    recovered = sum(
        bits[index + 1] << index
        for index in range(8)
    )
    assert recovered == 0xA5


def test_fixed_point_accuracy_improves() -> None:
    x = np.linspace(0, 1, 200)
    signal = np.sin(2 * np.pi * 5 * x)
    coeff = np.array([0.2, 0.6, 0.2])
    low = fir_fixed_point(
        signal,
        coeff,
        data_bits=8,
        coefficient_bits=8,
        fractional_bits=4,
    )
    high = fir_fixed_point(
        signal,
        coeff,
        data_bits=16,
        coefficient_bits=16,
        fractional_bits=12,
    )
    assert high["rmse"] < low["rmse"]


def test_pipeline_reduces_critical_path() -> None:
    stages = [
        LogicStage("A", 3.0, 10, 5),
        LogicStage("B", 4.0, 10, 5),
        LogicStage("C", 2.0, 10, 5),
    ]
    unpipelined = pipeline_metrics(stages, [])
    pipelined = pipeline_metrics(stages, [1, 2])
    assert pipelined["critical_path_ns"] < unpipelined[
        "critical_path_ns"
    ]
    assert pipelined["fmax_mhz"] > unpipelined["fmax_mhz"]


def test_timing_helpers() -> None:
    assert setup_slack(10.0, 8.0) > 0
    assert setup_slack(10.0, 10.0) < 0
    assert maximum_frequency_mhz(5.0) > 100.0


def test_resource_aggregation() -> None:
    stages = [
        LogicStage("A", 1.0, 10, 5, dsp_count=1),
        LogicStage("B", 1.0, 20, 8, bram_count=1),
    ]
    resources = aggregate_resources(
        stages,
        added_pipeline_registers=4,
    )
    assert resources["lut_count"] == 30
    assert resources["register_count"] == 17
    assert resources["dsp_count"] == 1
    assert resources["bram_count"] == 1


def test_cdc_synchronizer_delay() -> None:
    asynchronous = np.array(
        [0, 0, 1, 1, 0, 0],
        dtype=np.uint8,
    )
    first, second = two_flip_flop_synchronizer(
        asynchronous
    )
    assert np.array_equal(first, asynchronous)
    assert second[2] == asynchronous[1]
    assert second[3] == asynchronous[2]


def test_mtbf_increases_with_resolution_time() -> None:
    short = synchronizer_mtbf_seconds(
        100e6,
        1e6,
        0.5,
    )
    long = synchronizer_mtbf_seconds(
        100e6,
        1e6,
        2.0,
    )
    assert long > short

"""Educational FPGA logic, FSM, arithmetic, PWM, UART, and FIR models."""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np


def full_adder(a: int, b: int, carry_in: int) -> tuple[int, int]:
    a = int(bool(a))
    b = int(bool(b))
    carry_in = int(bool(carry_in))
    total = a ^ b ^ carry_in
    carry_out = (a & b) | (a & carry_in) | (b & carry_in)
    return int(total), int(carry_out)


def ripple_carry_add(
    first: int,
    second: int,
    width: int,
    carry_in: int = 0,
) -> tuple[int, int, list[dict]]:
    if width <= 0:
        raise ValueError("width must be positive")
    mask = (1 << width) - 1
    first &= mask
    second &= mask
    carry = int(bool(carry_in))
    result = 0
    trace = []

    for bit in range(width):
        a_bit = (first >> bit) & 1
        b_bit = (second >> bit) & 1
        sum_bit, next_carry = full_adder(
            a_bit,
            b_bit,
            carry,
        )
        result |= sum_bit << bit
        trace.append({
            "bit": bit,
            "a": a_bit,
            "b": b_bit,
            "carry_in": carry,
            "sum": sum_bit,
            "carry_out": next_carry,
        })
        carry = next_carry

    return result & mask, carry, trace


@dataclass
class Counter:
    width: int = 8
    value: int = 0

    def tick(
        self,
        enable: bool = True,
        reset: bool = False,
    ) -> int:
        if self.width <= 0:
            raise ValueError("width must be positive")
        if reset:
            self.value = 0
        elif enable:
            self.value = (
                self.value + 1
            ) & ((1 << self.width) - 1)
        return self.value


@dataclass
class TrafficLightFSM:
    state: str = "RED"
    timer: int = 0

    durations = {
        "RED": 5,
        "GREEN": 7,
        "YELLOW": 2,
    }

    def outputs(self) -> dict[str, int]:
        return {
            "red": int(self.state == "RED"),
            "green": int(self.state == "GREEN"),
            "yellow": int(self.state == "YELLOW"),
        }

    def tick(
        self,
        reset: bool = False,
    ) -> dict:
        if reset:
            self.state = "RED"
            self.timer = 0
        else:
            self.timer += 1
            if self.timer >= self.durations[self.state]:
                self.timer = 0
                self.state = {
                    "RED": "GREEN",
                    "GREEN": "YELLOW",
                    "YELLOW": "RED",
                }[self.state]
        return {
            "state": self.state,
            "timer": self.timer,
            **self.outputs(),
        }


def pwm_waveform(
    duty_cycle: float,
    period_ticks: int = 100,
    periods: int = 4,
) -> np.ndarray:
    if period_ticks <= 0:
        raise ValueError("period_ticks must be positive")
    duty = float(
        np.clip(
            duty_cycle,
            0.0,
            1.0,
        )
    )
    high_ticks = int(round(duty * period_ticks))
    one_period = np.zeros(period_ticks, dtype=np.uint8)
    one_period[:high_ticks] = 1
    return np.tile(one_period, int(periods))


def uart_tx_bits(
    byte_value: int,
    data_bits: int = 8,
    stop_bits: int = 1,
) -> list[int]:
    if not 0 <= int(byte_value) < (1 << data_bits):
        raise ValueError("byte value does not fit")
    bits = [0]
    bits.extend(
        (int(byte_value) >> index) & 1
        for index in range(data_bits)
    )
    bits.extend([1] * int(stop_bits))
    return bits


def quantize_signed(
    values: np.ndarray,
    total_bits: int,
    fractional_bits: int,
) -> tuple[np.ndarray, np.ndarray]:
    if total_bits <= 1:
        raise ValueError("total_bits must exceed one")
    if fractional_bits < 0 or fractional_bits >= total_bits:
        raise ValueError("invalid fractional_bits")

    values = np.asarray(values, dtype=float)
    scale = 2 ** fractional_bits
    minimum = -(2 ** (total_bits - 1))
    maximum = 2 ** (total_bits - 1) - 1
    integer = np.clip(
        np.round(values * scale),
        minimum,
        maximum,
    ).astype(np.int64)
    recovered = integer.astype(float) / scale
    return integer, recovered


def fir_float(
    signal: np.ndarray,
    coefficients: np.ndarray,
) -> np.ndarray:
    return np.convolve(
        np.asarray(signal, dtype=float),
        np.asarray(coefficients, dtype=float),
        mode="same",
    )


def fir_fixed_point(
    signal: np.ndarray,
    coefficients: np.ndarray,
    data_bits: int = 16,
    coefficient_bits: int = 16,
    fractional_bits: int = 12,
) -> dict:
    signal = np.asarray(signal, dtype=float)
    coefficients = np.asarray(coefficients, dtype=float)

    signal_i, signal_q = quantize_signed(
        signal,
        data_bits,
        fractional_bits,
    )
    coeff_i, coeff_q = quantize_signed(
        coefficients,
        coefficient_bits,
        fractional_bits,
    )

    accumulator = np.convolve(
        signal_i,
        coeff_i,
        mode="same",
    ).astype(np.int64)
    output = accumulator.astype(float) / (
        2 ** (2 * fractional_bits)
    )

    reference = fir_float(signal, coefficients)
    error = output - reference

    return {
        "signal_integer": signal_i,
        "coefficient_integer": coeff_i,
        "signal_quantized": signal_q,
        "coefficient_quantized": coeff_q,
        "output": output,
        "reference": reference,
        "error": error,
        "rmse": float(
            np.sqrt(
                np.mean(
                    error ** 2
                )
            )
        ),
        "maximum_absolute_error": float(
            np.max(
                np.abs(
                    error
                )
            )
        ),
    }


def two_flip_flop_synchronizer(
    asynchronous_values: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    asynchronous_values = np.asarray(
        asynchronous_values,
        dtype=np.uint8,
    )
    first = np.zeros_like(asynchronous_values)
    second = np.zeros_like(asynchronous_values)

    for index in range(len(asynchronous_values)):
        previous_first = first[index - 1] if index > 0 else 0
        first[index] = asynchronous_values[index]
        second[index] = previous_first

    return first, second


def toggle_rate(signal: np.ndarray) -> float:
    signal = np.asarray(signal)
    if len(signal) < 2:
        return 0.0
    return float(
        np.mean(
            signal[1:] != signal[:-1]
        )
    )

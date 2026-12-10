'''
EM_Emiiter_Receiver_Eval_boxPlot.py

This code is a combination of EM_Emitter_Receiver_Evaluation.py which I wrote and a ChatGPT addition for the boxplot.
'''

import tkinter as tk
from tkinter import filedialog

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from scipy.fft import rfft, rfftfreq
from scipy.signal import detrend
from nptdms import TdmsFile


def get_files(file_type="tdms"):
    root = tk.Tk()
    root.withdraw()

    files = filedialog.askopenfilenames(
        title=f"Select {file_type} files",
        filetypes=[(f"{file_type.upper()} files", f"*.{file_type}")]
    )

    root.destroy()
    return files


def select_fft_region(time, signal, file_name):
    """
    Display the signal and collect two mouse clicks:
    click 1 = FFT start time
    click 2 = FFT stop time
    """
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.plot(time, signal, color="black", linewidth=0.8)
    ax.set_title(
        f"{file_name}\n"
        "Click FFT START, then FFT STOP. Close window to cancel."
    )
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Voltage (V)")
    ax.grid(True)

    print(f"\n{file_name}: Click the start and stop points for the FFT.")
    selected_points = plt.ginput(2, timeout=-1)

    if len(selected_points) != 2:
        plt.close(fig)
        return None, None

    # Sort clicks so the earlier time is always the start.
    selected_times = sorted([selected_points[0][0], selected_points[1][0]])

    start_index = np.searchsorted(time, selected_times[0])
    stop_index = np.searchsorted(time, selected_times[1])

    # Keep indexes valid.
    start_index = max(0, start_index)
    stop_index = min(len(signal), stop_index)

    ax.axvline(time[start_index], color="red", linewidth=2, label="FFT region")
    ax.axvline(time[stop_index - 1], color="red", linewidth=2)
    ax.legend()
    plt.show(block=False)
    plt.pause(1)
    plt.close(fig)

    return start_index, stop_index


def find_peak_below_5hz(signal, dt):
    """
    Returns the strongest non-DC FFT frequency from 0 to 5 Hz.
    """
    # Remove DC offset and slow linear drift before the FFT.
    signal = detrend(signal)

    # Hann window reduces spectral leakage.
    window = np.hanning(len(signal))
    fft_signal = rfft(signal * window)
    frequencies = rfftfreq(len(signal), dt)
    magnitude = np.abs(fft_signal)

    # Keep frequencies above 0 Hz and at or below 5 Hz.
    valid = (frequencies > 0.055) & (frequencies <= 5.0)

    if not np.any(valid):
        return None, frequencies, magnitude

    valid_frequencies = frequencies[valid]
    valid_magnitudes = magnitude[valid]

    peak_frequency = valid_frequencies[np.argmax(valid_magnitudes)]

    return peak_frequency, frequencies, magnitude


def create_box_plot_tdms_only():
    files = get_files("tdms")
    peak_frequencies = []

    if not files:
        print("No files selected.")
        return

    for file_path in files:
        file_name = file_path.split("/")[-1]
        print(f"\nFILE: {file_name}")

        with TdmsFile.read(file_path) as tdms_file:
            group = tdms_file.groups()[0]
            channel = group.channels()[0]
            dt = channel.properties["wf_increment"]

            df = tdms_file.groups()[0].as_dataframe()

        # Replace this with TDMS timing metadata later if available.
        # dt = 0.001  # seconds
        print("dt = ", dt)
        vout = df.values.reshape(-1)
        time = np.arange(len(vout)) * dt

        # User selects the stationary / desired region.
        start_index, stop_index = select_fft_region(time, vout, file_name)

        if start_index is None or stop_index is None:
            print(f"Skipping {file_name}: selection was cancelled.")
            continue

        signal = vout[start_index:stop_index]

        if len(signal) < 10:
            print(f"Skipping {file_name}: selected region is too short.")
            continue

        peak_frequency, frequencies, magnitude = find_peak_below_5hz(signal, dt)

        if peak_frequency is None:
            print(f"No FFT frequencies below 5 Hz found for {file_name}.")
            continue

        peak_frequencies.append(peak_frequency)
        print(f"Strongest peak below 5 Hz: {peak_frequency:.4f} Hz")

        # Plot selected data.
        plt.figure(figsize=(14, 5))
        plt.plot(time, vout, "k", linewidth=0.8, label="Full signal")
        plt.plot(time[start_index:stop_index], signal, "r", linewidth=1,
                 label="Selected FFT region")
        plt.xlabel("Time (s)")
        plt.ylabel("Voltage (V)")
        plt.title(f"{file_name} — Selected FFT Region")
        plt.grid(True)
        plt.legend()

        # Plot FFT from 0 to 5 Hz.
        plt.figure(figsize=(10, 5))
        plt.plot(frequencies, magnitude, "b", linewidth=1)
        plt.axvline(peak_frequency, color="red", linestyle="--",
                    label=f"Peak = {peak_frequency:.4f} Hz")
        plt.xlim(0, 5)
        plt.xlabel("Frequency (Hz)")
        plt.ylabel("Magnitude")
        plt.title(f"{file_name} — FFT Spectrum")
        plt.grid(True)
        plt.legend()

    # Box plot after every file has been processed.
    if peak_frequencies:
        plt.figure(figsize=(7, 6))
        plt.boxplot(peak_frequencies, tick_labels=["FFT Peaks < 5 Hz"])
        plt.scatter(
            np.ones(len(peak_frequencies)),
            peak_frequencies,
            color="red",
            zorder=3,
            label="Individual files"
        )
        plt.ylabel("Peak Frequency (Hz)")
        plt.title("Distribution of Dominant FFT Frequencies")
        plt.grid(axis="y")
        plt.legend()

        print("\nPeak frequencies (Hz):")
        print(peak_frequencies)

    plt.show()


def create_box_plot_tdms_and_lvm():
    peak_frequencies = []

    files = get_files("tdms")

    if not files:
        print("No files selected.")
        return

    for file_path in files:
        file_name = file_path.split("/")[-1]
        print(f"\nFILE: {file_name}")

        with TdmsFile.read(file_path) as tdms_file:
            group = tdms_file.groups()[0]
            channel = group.channels()[0]
            dt = channel.properties["wf_increment"]

            df = tdms_file.groups()[0].as_dataframe()

        # Replace this with TDMS timing metadata later if available.
        # dt = 0.001  # seconds
        print("dt = ", dt)
        vout = df.values.reshape(-1)
        time = np.arange(len(vout)) * dt

        # User selects the stationary / desired region.
        start_index, stop_index = select_fft_region(time, vout, file_name)

        if start_index is None or stop_index is None:
            print(f"Skipping {file_name}: selection was cancelled.")
            continue

        signal = vout[start_index:stop_index]

        if len(signal) < 10:
            print(f"Skipping {file_name}: selected region is too short.")
            continue

        peak_frequency, frequencies, magnitude = find_peak_below_5hz(signal, dt)

        if peak_frequency is None:
            print(f"No FFT frequencies below 5 Hz found for {file_name}.")
            continue

        peak_frequencies.append(peak_frequency)
        print(f"Strongest peak below 5 Hz: {peak_frequency:.4f} Hz")

        # Plot selected data.
        plt.figure(figsize=(14, 5))
        plt.plot(time, vout, "k", linewidth=0.8, label="Full signal")
        plt.plot(time[start_index:stop_index], signal, "r", linewidth=1,
                 label="Selected FFT region")
        plt.xlabel("Time (s)")
        plt.ylabel("Voltage (V)")
        plt.title(f"{file_name} — Selected FFT Region")
        plt.grid(True)
        plt.legend()

        # Plot FFT from 0 to 5 Hz.
        plt.figure(figsize=(10, 5))
        plt.plot(frequencies, magnitude, "b", linewidth=1)
        plt.axvline(peak_frequency, color="red", linestyle="--",
                    label=f"Peak = {peak_frequency:.4f} Hz")
        plt.xlim(0, 5)
        plt.xlabel("Frequency (Hz)")
        plt.ylabel("Magnitude")
        plt.title(f"{file_name} — FFT Spectrum")
        plt.grid(True)
        plt.legend()


    files = get_files("lvm")

    if not files:
        print("No files selected.")
        return

    for file_path in files:
        file_name = file_path.split('/')[-1]
        print("FILE: ", file_name)
        df = pd.read_csv(file_path, sep="\t", skiprows=22)
        headers = df.columns
        time = df['Time'].to_numpy()
        vout = df['Vout'].to_numpy()

        valid = np.isfinite(time) & np.isfinite(vout)  # remove nans to avoid filter issues
        time = time[valid]
        vout = vout[valid]

        dt = time[1] - time[0]


        print("dt = ", dt)

        # User selects the stationary / desired region.
        start_index, stop_index = select_fft_region(time, vout, file_name)

        if start_index is None or stop_index is None:
            print(f"Skipping {file_name}: selection was cancelled.")
            continue

        signal = vout[start_index:stop_index]

        if len(signal) < 10:
            print(f"Skipping {file_name}: selected region is too short.")
            continue

        peak_frequency, frequencies, magnitude = find_peak_below_5hz(signal, dt)

        if peak_frequency is None:
            print(f"No FFT frequencies below 5 Hz found for {file_name}.")
            continue

        peak_frequencies.append(peak_frequency)
        print(f"Strongest peak below 5 Hz: {peak_frequency:.4f} Hz")

        # Plot selected data.
        plt.figure(figsize=(14, 5))
        plt.plot(time, vout, "k", linewidth=0.8, label="Full signal")
        plt.plot(time[start_index:stop_index], signal, "r", linewidth=1,
                 label="Selected FFT region")
        plt.xlabel("Time (s)")
        plt.ylabel("Voltage (V)")
        plt.title(f"{file_name} — Selected FFT Region")
        plt.grid(True)
        plt.legend()

        # Plot FFT from 0 to 5 Hz.
        plt.figure(figsize=(10, 5))
        plt.plot(frequencies, magnitude, "b", linewidth=1)
        plt.axvline(peak_frequency, color="red", linestyle="--",
                    label=f"Peak = {peak_frequency:.4f} Hz")
        plt.xlim(0, 5)
        plt.xlabel("Frequency (Hz)")
        plt.ylabel("Magnitude")
        plt.title(f"{file_name} — FFT Spectrum")
        plt.grid(True)
        plt.legend()

    # Box plot after every file has been processed.
    if peak_frequencies:
        plt.figure(figsize=(7, 6))
        plt.boxplot(peak_frequencies, tick_labels=["FFT Peaks < 5 Hz"])
        plt.scatter(
            np.ones(len(peak_frequencies)),
            peak_frequencies,
            color="red",
            zorder=3,
            label="Individual files"
        )
        plt.ylabel("Peak Frequency (Hz)")
        plt.title("Distribution of Dominant FFT Frequencies")
        plt.grid(axis="y")
        plt.legend()

        print("\nPeak frequencies (Hz):")
        print(peak_frequencies)

    plt.show()


if __name__ == "__main__":
    # create_box_plot_tdms_only()
    create_box_plot_tdms_and_lvm()

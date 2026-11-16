'''
EM_Emitter_Receiver_Evaluation.py
Maxwell Tree
Sep 25, 2026

This has functions used to plot data from the LabVIEW as well as evaluate the Electromagnetic wave emitter/receiver
(EMER) sensor for use in pressure ulcer prevention.
'''
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from scipy.fft import fft, fftfreq
from scipy.signal import butter, filtfilt

from GenericFunctions import *


def plot_EMER():
    files = get_files(type="lvm")
    for file in files:
        print("FILE: ", file.name.split('/')[-1])
        df = pd.read_csv(file, sep="\t", skiprows=22)
        headers = df.columns
        time = df['Time'].to_numpy()
        Vout = df['Vout'].to_numpy()

        time = time[1:]
        Vout = Vout[1:]

        valid = np.isfinite(time) & np.isfinite(Vout)  # remove nans to avoid filter issues
        time = time[valid]
        Vout = Vout[valid]

        if 'Vout2' in headers:
            Vout2 = df['Vout2'].to_numpy()

            valid = np.isfinite(Vout2)  # remove nans to avoid filter issues
            Vout2 = Vout2[valid]

            samplesPerAverage = 50.0
            dt = (time[1]-time[0])/samplesPerAverage
            print("dt = ", dt)
            time2 = np.linspace(time[0],time[-1], num=len(Vout2))
            create_x1x2y1y2_plot(time, time2, Vout, Vout2, "Time (s)", "EM Voltage (V)" , "Heart Beat Voltage (V)", file.name.split('/')[-1])

        else:
            # create_xy_scatter_plot(time, Vout, "Time (s)", "Voltage (V)" , file.name.split('/')[-1])
            create_xy_plot(time, Vout, "k", "Time (s)", "Voltage (V)", file.name.split('/')[-1])

    plt.show()
    return


def butter_lowpass_filter(data, cutoff, fs, order=1):
    nyq = 0.5 * fs
    normal_cutoff = cutoff / nyq
    b, a = butter(order, normal_cutoff, btype='low')
    return filtfilt(b, a, data)


def plot_EMER_breathing_filt():
    files = get_files(type="lvm")
    for file in files:
        print("FILE: ", file.name.split('/')[-1])
        df = pd.read_csv(file, sep="\t", skiprows=22)
        headers = df.columns
        time = df['Time'].to_numpy()
        Vout = df['Vout'].to_numpy()



        # Apply breathing filter
        # nanIndicies = np.isnan(Vout)  # the issue with this is I am deleteing the first nan but then shifting the indices
        # for i, nani in enumerate(nanIndicies):
        #     print(i)
        #     if nani:
        #         Vout = np.delete(Vout, i)
        #         time = np.delete(time, i)
        #         print("nan detected")
        valid = np.isfinite(time) & np.isfinite(Vout)  # remove nans to avoid filter issues
        time = time[valid]
        Vout = Vout[valid]


        fs = 1.0/(time[1]-time[0])
        print("fs = ", fs, "Hz")
        cutoff = 1.0
        filtered = butter_lowpass_filter(Vout, cutoff, fs)

        if 'Vout2' in headers:
            Vout2 = df['Vout2'].to_numpy()

            valid = np.isfinite(Vout2)  # remove nans to avoid filter issues
            Vout2 = Vout2[valid]

            samplesPerAverage = 50.0
            dt = (time[1]-time[0])/samplesPerAverage
            print("dt = ", dt)
            time2 = np.linspace(time[0],time[-1], num=len(Vout2))
            create_x1x2y1y2_plot(time, time2, filtered, Vout2, "Time (s)", "EM Voltage (V)" , "Heart Beat Voltage (V)", file.name.split('/')[-1])
        else:
            # create_xy_scatter_plot(time, Vout, "Time (s)", "Voltage (V)" , file.name.split('/')[-1])
            create_xy_plot(time, Vout, "cyan", "Time (s)", "Voltage (V)" , file.name.split('/')[-1])
            create_xy_plot(time, filtered, "k", "Time (s)", "Voltage (V)" , file.name.split('/')[-1])

    plt.show()
    return


def plot_EMER_FFT():
    files = get_files(type="lvm")
    for file in files:
        print("FILE: ", file.name.split('/')[-1])
        df = pd.read_csv(file, sep="\t", skiprows=22)
        headers = df.columns
        time = df['Time'].to_numpy()
        Vout = df['Vout'].to_numpy()

        valid = np.isfinite(time) & np.isfinite(Vout)  # remove nans to avoid filter issues
        time = time[valid]
        Vout = Vout[valid]

        # create_xy_scatter_plot(time, Vout, "Time (s)", "Voltage (V)" , file.name.split('/')[-1])
        create_xy_plot(time, Vout, "k", "Time (s)", "Voltage (V)" , file.name.split('/')[-1] + " Reduce Data to Red")  # plot all

        # Manually cut the data down to when I am laying still
        # startIndex = 900  # WeightPredictionLayingDown_x_68p8_3__10-23-2026_2-59-PM.lvm
        # endIndex = 1990
        # startIndex = 450  # WeightPredictionLayingDown_x_68p8_1__10-23-2026_2-49-PM.lvm
        # endIndex = 1500
        # startIndex = 400  # HeartBeat_againstChest_1__10-26-2026_3-49-PM.lvm, Breathing_x_subject05_02__11-14-2026_12-36-PM
        # endIndex = -150
        startIndex = 300  # Breathing_x_subject02_04__11-14-2026_12-28-PM
        endIndex = -300
        # startIndex = 0  # HeartBeat_againstChest_1__10-26-2026_3-49-PM.lvm
        # endIndex = -1
        create_xy_plot(time[startIndex:endIndex], Vout[startIndex:endIndex], "r", "Time (s)", "Voltage (V)" , file.name.split('/')[-1]+ " Reduce Data to Red")  # plot cuts

        signal = Vout[startIndex:endIndex]
        fft_signal = fft(signal)
        sampling_interval_in_sec = time[startIndex+1] - time[startIndex]
        freqs = fftfreq(len(signal), sampling_interval_in_sec)
        # Plot only the positive frequencies
        half_len = len(fft_signal) // 2
        plt.figure(figsize=(10, 4))
        plt.plot(freqs[:half_len], np.abs(fft_signal[:half_len]), 'b-', linewidth=1)
        plt.xlabel('Frequency (Hz)')
        plt.ylabel('Magnitude')
        plt.title('FFT Spectrum of Signal')
        plt.grid(True)

        if 'Vout2' in headers:
            Vout2 = df['Vout2'].to_numpy()

            valid = np.isfinite(Vout2)  # remove nans to avoid filter issues
            Vout2 = Vout2[valid]

            samplesPerAverage = 50
            dt = (time[1]-time[0])/samplesPerAverage
            print("dt = ", dt)
            time2 = np.linspace(time[0],time[-1], num=len(Vout2))

            signal = Vout2[startIndex*samplesPerAverage:endIndex*samplesPerAverage]
            fft_signal = fft(signal)
            sampling_interval_in_sec = time2[startIndex + 1] - time2[startIndex]
            freqs = fftfreq(len(signal), sampling_interval_in_sec)
            # Plot only the positive frequencies
            half_len = len(fft_signal) // 2
            plt.figure(figsize=(10, 4))
            plt.plot(freqs[:half_len], np.abs(fft_signal[:half_len]), 'b-', linewidth=1)
            plt.xlabel('Frequency (Hz)')
            plt.ylabel('Magnitude')
            plt.title('FFT Spectrum of Heart Beat Sensor Signal')
            plt.grid(True)

            create_xy_plot(time2, Vout2, "k", "Time (s)", "Voltage (V)",
                           file.name.split('/')[-1] + " Reduce Data to Red")  # plot all
            create_xy_plot(time2[startIndex*samplesPerAverage:endIndex*samplesPerAverage],
                           Vout2[startIndex*samplesPerAverage:endIndex*samplesPerAverage], "r", "Time (s)",
                           "Voltage (V)" , file.name.split('/')[-1]+ " Reduce Data to Red")  # plot cuts


    plt.show()


def plot_EMER_FFT_VoutDownsampled():
    files = get_files(type="lvm")
    for file in files:
        fileName = file.name.split('/')[-1]
        print("FILE: ", fileName)
        df = pd.read_csv(file, sep="\t", skiprows=22)
        headers = df.columns
        time = df['Time'].to_numpy()
        Vout = df['Vout'].to_numpy()

        valid = np.isfinite(time) & np.isfinite(Vout)  # remove nans to avoid filter issues
        time = time[valid]
        Vout = Vout[valid]

        # create_xy_scatter_plot(time, Vout, "Time (s)", "Voltage (V)" , file.name.split('/')[-1])
        create_xy_plot(time, Vout, "k", "Time (s)", "Voltage (V)" , fileName + " Reduce Data to Red")  # plot all

        # Manually cut the data down to when I am laying still
        # startIndex = 900  # WeightPredictionLayingDown_x_68p8_3__10-23-2026_2-59-PM.lvm
        # endIndex = 1990
        # startIndex = 450  # WeightPredictionLayingDown_x_68p8_1__10-23-2026_2-49-PM.lvm
        # endIndex = 1500
        if fileName == "Breathing_x_subject05_02__11-14-2026_12-36-PM.lvm" or "HeartBeat_againstChest_1__10-26-2026_3-49-PM.lvm":
            startIndex = 400
            endIndex = -150
        elif fileName == "Breathing_x_subject02_04__11-14-2026_12-28-PM.lvm":
            startIndex = 300
            endIndex = -300
        else:
            startIndex = 0  # HeartBeat_againstChest_1__10-26-2026_3-49-PM.lvm
            endIndex = -1
        create_xy_plot(time[startIndex:endIndex], Vout[startIndex:endIndex], "r", "Time (s)", "Voltage (V)" , fileName+ " Reduce Data to Red")  # plot cuts

        signal = Vout[startIndex:endIndex]
        fft_signal = fft(signal)
        sampling_interval_in_sec = time[startIndex+1] - time[startIndex]
        freqs = fftfreq(len(signal), sampling_interval_in_sec)
        # Plot only the positive frequencies
        half_len = len(fft_signal) // 2
        plt.figure(figsize=(10, 4))
        plt.plot(freqs[:half_len], np.abs(fft_signal[:half_len]), 'b-', linewidth=1)
        plt.xlabel('Frequency (Hz)')
        plt.ylabel('Magnitude')
        plt.title('FFT Spectrum of Signal')
        plt.grid(True)

        if 'Vout2' in headers:
            Vout2 = df['Vout2'].to_numpy()

            valid = np.isfinite(Vout2)  # remove nans to avoid filter issues
            Vout2 = Vout2[valid]

            samplesPerAverage = 50
            dt = (time[1]-time[0])/samplesPerAverage
            print("dt = ", dt)
            time2 = np.linspace(time[0],time[-1], num=len(Vout2))

            print("ratio of len is ", len(Vout2)/len(Vout))

            Vout2Trimmed = np.array([])
            t = 0
            for i in range(len(time)):
                for j in range(t, len(time2)):
                    if time2[j] >= time[i]:
                        t = j
                        Vout2Trimmed = np.append(Vout2Trimmed, Vout2[j])
                        break
            Vout2 = Vout2Trimmed


            signal = Vout2[startIndex:endIndex]
            fft_signal = fft(signal)
            sampling_interval_in_sec = time[startIndex + 1] - time[startIndex]
            freqs = fftfreq(len(signal), sampling_interval_in_sec)
            # Plot only the positive frequencies
            half_len = len(fft_signal) // 2
            plt.figure(figsize=(10, 4))
            plt.plot(freqs[:half_len], np.abs(fft_signal[:half_len]), 'b-', linewidth=1)
            plt.xlabel('Frequency (Hz)')
            plt.ylabel('Magnitude')
            plt.title('FFT Spectrum of Heart Beat Sensor Signal')
            plt.grid(True)

            create_xy_plot(time, Vout2, "k", "Time (s)", "Voltage (V)",
                           file.name.split('/')[-1] + " Reduce Data to Red")  # plot all
            create_xy_plot(time[startIndex:endIndex],
                           signal, "r", "Time (s)",
                           "Voltage (V)" , file.name.split('/')[-1]+ " Reduce Data to Red")  # plot cuts


    plt.show()


def main():
    print("Hello EM World")
    # plot_EMER()
    # plot_EMER_breathing_filt()
    plot_EMER_FFT()  # meant for laying down data or at least involves a body of some kind.
    # plot_EMER_FFT_VoutDownsampled()  # meant for laying down data or at least involves a body of some kind.

if __name__ == "__main__":
    main()

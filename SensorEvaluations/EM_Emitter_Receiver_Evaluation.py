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
from nptdms import TdmsFile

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
        # cutoff = 5.0
        cutoff = 1.0
        # cutoff = 10.0
        # cutoff = 40.0
        filtered = butter_lowpass_filter(Vout, cutoff, fs)

        # if 'Vout2' in headers:
        #     Vout2 = df['Vout2'].to_numpy()
        #
        #     valid = np.isfinite(Vout2)  # remove nans to avoid filter issues
        #     Vout2 = Vout2[valid]
        #
        #     samplesPerAverage = 50.0
        #     dt = (time[1]-time[0])/samplesPerAverage
        #     print("dt = ", dt)
        #     time2 = np.linspace(time[0],time[-1], num=len(Vout2))
        #     create_x1x2y1y2_plot(time, time2, filtered, Vout2, "Time (s)", "EM Voltage (V)" , "Heart Beat Voltage (V)", file.name.split('/')[-1])
        #     # create_x1x2y1y2_plot(time, time2, Vout, Vout2, "Time (s)", "EM Voltage (V)" , "Heart Beat Voltage (V)", file.name.split('/')[-1])
        # else:
        #     # create_xy_scatter_plot(time, Vout, "Time (s)", "Voltage (V)" , file.name.split('/')[-1])
        #     # create_xy_plot(time, Vout, "cyan", "Time (s)", "Voltage (V)" , file.name.split('/')[-1])
        create_xy_plot(time, filtered, "k", "Time (s)", "Voltage (V)" , file.name.split('/')[-1])

    plt.show()
    return


def plot_EMER_FFT():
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
        create_xy_plot(time, Vout, "k", "Time (s)", "Voltage (V)" , file.name.split('/')[-1] + " Reduce Data to Red")  # plot all

        # Manually cut the data down to when I am laying still
        # startIndex = 900  # WeightPredictionLayingDown_x_68p8_3__10-23-2026_2-59-PM.lvm
        # endIndex = 1990
        # startIndex = 450  # WeightPredictionLayingDown_x_68p8_1__10-23-2026_2-49-PM.lvm
        # endIndex = 1500
        if fileName == "Breathing_x_subject05_02__11-14-2026_12-36-PM.lvm" or fileName == "HeartBeat_againstChest_1__10-26-2026_3-49-PM.lvm":
            startIndex = 400
            endIndex = -150
            # print("NOT HERE")
        elif fileName == "Breathing_x_subject02_04__11-14-2026_12-28-PM.lvm":
            startIndex = 300
            endIndex = -300
            # print("HERE")
        elif fileName == "Breathing_x_subject02_05__11-18-2026_1-59-PM.lvm" or fileName == "Breathing_x_subject02_06__11-18-2026_2-09-PM.lvm":
            startIndex = 5000
            endIndex = -4000
        elif fileName == "Breathing_x_subject02_07__11-18-2026_2-25-PM.lvm":
            startIndex = 4000
            endIndex = -3000
        else:
            startIndex = 0  # HeartBeat_againstChest_1__10-26-2026_3-49-PM.lvm
            endIndex = -1
        create_xy_plot(time[startIndex:endIndex], Vout[startIndex:endIndex], "r", "Time (s)", "Voltage (V)" , file.name.split('/')[-1]+ " Reduce Data to Red")  # plot cuts

        signal = Vout[startIndex:endIndex]
        fft_signal = fft(signal)
        sampling_interval_in_sec = time[startIndex+1] - time[startIndex]
        freqs = fftfreq(len(signal), sampling_interval_in_sec)
        # Plot only the positive frequencies
        half_len = len(fft_signal) // 2
        plt.figure("Bed FFT", figsize=(10, 4))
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
            plt.figure("Heart Beat Sensor FFT", figsize=(10, 4))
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
        if fileName == "Breathing_x_subject05_02__11-14-2026_12-36-PM.lvm" or fileName == "HeartBeat_againstChest_1__10-26-2026_3-49-PM.lvm":
            startIndex = 400
            endIndex = -150
            print("NOT HERE")
        elif fileName == "Breathing_x_subject02_04__11-14-2026_12-28-PM.lvm":
            startIndex = 300
            endIndex = -300
            # print("HERE")
        elif fileName == "Breathing_x_subject02_05__11-18-2026_1-59-PM.lvm" or fileName == "Breathing_x_subject02_06__11-18-2026_2-09-PM.lvm":
            startIndex = 5000
            endIndex = -4000
        elif fileName == "Breathing_x_subject02_07__11-18-2026_2-25-PM.lvm":
            startIndex = 4000
            endIndex = -3000
        elif fileName == "HeartBeat_xz_Me_01__11-25-2026_3-58-PM.lvm":
            startIndex = 14000
            endIndex = -3000
        elif fileName == "Breathing_x_subject02_08__11-18-2026_2-38-PM.lvm":
            # startIndex = 5000
            # endIndex = -27000

            # startIndex = 15000
            # endIndex = -17000

            startIndex = 27000
            endIndex = -3500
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
        plt.figure("Bed FFT", figsize=(10, 4))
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
            plt.figure("Heart Beat Sensor FFT", figsize=(10, 4))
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


def paste_event_labels(red_lines, y):
    ax = plt.gca()

    ax.vlines(
        red_lines,
        np.min(y),
        np.max(y),
        color="red"
    )

    # Label each interval at 94% of the axes height.
    for event_number, (left, right) in enumerate(zip(red_lines[:-1], red_lines[1:]), start=1):
        midpoint = (left + right) / 2

        ax.text(
            midpoint,
            0.94,  # height as a fraction of the plot
            str(event_number),
            color="red",
            fontsize=14,
            ha="center",  # center number horizontally
            va="top",
            transform=ax.get_xaxis_transform()
        )
    return


def plot_TDMS():
    files = get_files(type="tdms")
    # files = get_files(type="xlsx")
    for file in files:
        fileName = file.name.split('/')[-1]
        print("FILE: ", fileName)

        # Open and read the TDMS file
        with TdmsFile.read(file.name) as tdms_file:
            # Convert the first group to a DataFrame
            if fileName == "AL_subject05_01.tdms":
                df = tdms_file.groups()[1].as_dataframe()
            else:
                df = tdms_file.groups()[0].as_dataframe()
            dt = 0.001  # s. Temporary fix till I figure out how to get it from the tdms file.
            # dt = 0.0001  # s. Temporary fix till I figure out how to get it from the tdms file.
            Vout = df.values
            Vout = Vout.reshape(-1,)
            time = np.arange(0.0, dt*len(Vout), dt)

            # valid = np.isfinite(time) & np.isfinite(Vout)  # remove nans to avoid filter issues
            # time = time[valid]
            # Vout = Vout[valid]
            # if len(valid>0):
            #     print("NaNs detected and removed")


            # fs = 1000.0
            # cutoff = 50.0
            # filtered = butter_lowpass_filter(Vout, cutoff, fs)
            # # create_xy_plot(time, Vout, "k", "Time (s)", "Voltage (V)", file.name.split('/')[-1])
            # create_xy_plot(time, filtered, "r", "Time (s)", "Voltage (V)", file.name.split('/')[-1])
            fs = 1000.0
            cutoff = 5.0
            filtered = butter_lowpass_filter(Vout, cutoff, fs)
            filtered = filtered*10**3  # to mV
            create_xy_plot(time, filtered, "k", "Time (s)", "Voltage (V)", file.name.split('/')[-1])

            redLinesX = [0, 20.6, 31.8, 89.2, 102.0, 117.1, 126.7, 156.9 ,163.6, np.max(time)]
            plt.vlines(redLinesX, np.min(filtered), np.max(filtered), "red")  # AL_subject01_03.tdms
            paste_event_labels(redLinesX, filtered)

    #
    #     if 'Vout2' in headers:
    #         Vout2 = df['Vout2'].to_numpy()
    #
    #         valid = np.isfinite(Vout2)  # remove nans to avoid filter issues
    #         Vout2 = Vout2[valid]
    #
    #         samplesPerAverage = 50.0
    #         dt = (time[1]-time[0])/samplesPerAverage
    #         print("dt = ", dt)
    #         time2 = np.linspace(time[0],time[-1], num=len(Vout2))
    #         create_x1x2y1y2_plot(time, time2, Vout, Vout2, "Time (s)", "EM Voltage (V)" , "Heart Beat Voltage (V)", file.name.split('/')[-1])
    #
    #     else:
    #         # create_xy_scatter_plot(time, Vout, "Time (s)", "Voltage (V)" , file.name.split('/')[-1])
    #         create_xy_plot(time, Vout, "k", "Time (s)", "Voltage (V)", file.name.split('/')[-1])
    #
    plt.show()
    return


def plot_tdms_FFT():
    files = get_files(type="tdms")
    for file in files:
        fileName = file.name.split('/')[-1]
        print("FILE: ", fileName)

        # Open and read the TDMS file
        with TdmsFile.read(file.name) as tdms_file:
            group = tdms_file.groups()[0]
            channel = group.channels()[0]
            dt = channel.properties["wf_increment"]
            # Convert the first group to a DataFrame
            df = tdms_file.groups()[0].as_dataframe()
            print("dt = ", dt)
            # dt = 0.001  # s. Temporary fix till I figure out how to get it from the tdms file.
            # dt = 0.0001  # s. Temporary fix till I figure out how to get it from the tdms file.
            # dt = 0.00001  # s. Temporary fix till I figure out how to get it from the tdms file.
            Vout = df.values
            Vout = Vout.reshape(-1,)
            time = np.arange(0.0, dt*len(Vout), dt)

            if len(time) > len(Vout):
                time = time[:-1]

        # create_xy_scatter_plot(time, Vout, "Time (s)", "Voltage (V)" , file.name.split('/')[-1])
        create_xy_plot(time, Vout, "k", "Time (s)", "Voltage (V)" , file.name.split('/')[-1] + " Reduce Data to Red")  # plot all

        # Manually cut the data down to when I am laying still
        # startIndex = 900  # WeightPredictionLayingDown_x_68p8_3__10-23-2026_2-59-PM.lvm
        # endIndex = 1990
        # startIndex = 450  # WeightPredictionLayingDown_x_68p8_1__10-23-2026_2-49-PM.lvm
        # endIndex = 1500
        if fileName == "AL_subject01_02.tdms" or fileName == "AL_subject02_01.tdms":  # I used these two files as well
            # as 2_2 below to validate the Eval_boxplot code. The numbers ar eslightly different because the boxplot
            # code cleans up the FFT some.
            startIndex = 30000
            endIndex = 70000
            # print("NOT HERE")
        elif fileName == "AL_subject02_02.tdms":
            startIndex = 20000
            endIndex = 50000
            # print("HERE")

        else:
            startIndex = 0  # HeartBeat_againstChest_1__10-26-2026_3-49-PM.lvm
            endIndex = -1
        create_xy_plot(time[startIndex:endIndex], Vout[startIndex:endIndex], "r", "Time (s)", "Voltage (V)" , file.name.split('/')[-1]+ " Reduce Data to Red")  # plot cuts

        # fs = 100000.0
        # cutoff = 20000.0
        # filtered = butter_lowpass_filter(Vout, cutoff, fs)
        # create_xy_plot(time, filtered, "k", "Time (s)", "Voltage (V)", file.name.split('/')[-1])
        # # Vout = filtered

        signal = Vout[startIndex:endIndex]
        fft_signal = fft(signal)
        sampling_interval_in_sec = time[startIndex+1] - time[startIndex]
        freqs = fftfreq(len(signal), sampling_interval_in_sec)
        # Plot only the positive frequencies
        half_len = len(fft_signal) // 2
        plt.figure("Bed FFT", figsize=(10, 4))
        plt.plot(freqs[:half_len], np.abs(fft_signal[:half_len]), 'b-', linewidth=1)
        plt.xlabel('Frequency (Hz)')
        plt.ylabel('Magnitude')
        plt.title('FFT Spectrum of Signal')
        plt.grid(True)

    plt.show()


def breathing_box_plot():
    breathingRates = np.array([])
    # bring in .lvm files
    # pick section of data to perform FFT on
    # Perform FFT on each file
    # Pick out the breathing peak of the FFT data.
    # Save breathing frequency
    # Do it again for .tdms files.
    return


def main():
    print("Hello EM World")
    # plot_EMER()
    # plot_EMER_breathing_filt()
    # plot_EMER_FFT()  # meant for laying down data or at least involves a body of some kind.
    # plot_EMER_FFT_VoutDownsampled()
    plot_TDMS()
    # plot_tdms_FFT()

if __name__ == "__main__":
    main()

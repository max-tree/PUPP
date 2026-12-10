'''
General Functions
Maxwell Tree
Creation date: Sep 30, 2026

This file is for generic functions that will be used throughout PUPP
'''

import tkinter as tk
from tkinter import filedialog, messagebox
import matplotlib.pyplot as plt


def get_files(type="TXT"):
    # Hide the root Tkinter window
    root = tk.Tk()
    root.withdraw()

    # Ask user to select multiple files
    files = filedialog.askopenfiles(
        title="Select " + type + " files",
        filetypes=[(type + " files", "*." + type)])

    return files


def create_xy_scatter_plot(x, y, xLabel, yLabel, figTitle):
    plt.figure(figTitle)
    plt.title(figTitle)
    plt.scatter(x, y, c='k', marker='o')
    plt.xlabel(xLabel)
    plt.ylabel(yLabel)
    return


def create_xy_plot(x, y, color, xLabel, yLabel, figTitle):
    plt.figure(figTitle)
    plt.rcParams.update({'font.size': 24})
    plt.title(figTitle)
    plt.title(figTitle)
    plt.plot(x, y, color=color)
    # plt.xlabel(xLabel, fontsize=24)
    # plt.ylabel(yLabel, fontsize=24)
    plt.xlabel(xLabel)
    plt.ylabel(yLabel)
    return

def create_x1x2y1y2_plot(x1, x2, y1, y2, xLabel, y1Label, y2Label, fileName):  # x1 and x2 are the same time scale but different dt.
    fig, ax1 = plt.subplots()

    ax1.plot(x1, y1, color='k')
    ax1.set_xlabel(xLabel)
    ax1.set_ylabel(y1Label, color='k')
    ax1.tick_params(axis='y', labelcolor='k')

    # Create a second y-axis for rainfall
    ax2 = ax1.twinx()
    ax2.plot(x2, y2)
    ax2.set_ylabel(y2Label, color='b')
    ax2.tick_params(axis='y', labelcolor='b')

    plt.title(fileName)
    plt.tight_layout()
    plt.show()
    return

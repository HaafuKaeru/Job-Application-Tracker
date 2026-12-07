import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np
from sql import dataset


PLOTS_FOLDER = "static/assets/plots/"


def config_rc_params(rcparams=None) -> None:
    """
    Set global rcParams
    """
    rcps = {
        'xaxis.labellocation': 'right',  # location of x label w.r.t. x axis
        'yaxis.labellocation': 'top',  # location of y label w.r.t. y axis
        'axes.labelpad': 1,  # distance of axis label from axis tick labels
        'axes.titlesize': 20,  # master title font size
        'axes.grid': True,
        'grid.linestyle': '--',
        'grid.alpha': 0.3,
        'font.size': 10,  # x, y label AND ticks label AND legend font size
        'lines.linewidth': 1,
        'lines.markersize': 8,
        'xtick.direction': 'in',
        'ytick.direction': 'in',
    }
    if rcparams:
        rcps.update({k: v for k, v in rcparams.items() if k in mpl.rcParams})

    for key, value in rcps.items():
        mpl.rcParams[key] = value

config_rc_params()


def applications_per_month():
    fig, ax = plt.subplots(figsize=(7,5))
    data = dataset.count_applications_per("month")
    months = [x[0] for x in data]
    counts = [x[1] for x in data]
    ax.set_ylabel("Number of applications")
    ax.set_xlabel("Month of the Year")
    ax.set_xticks(months)
    ax.bar(months, counts)
    fig.suptitle("Applications Submitted per Month")
    fig.savefig(PLOTS_FOLDER + "a_over_time.png", dpi=1000)
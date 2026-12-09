import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np
from sql import dataset


PLOTS_FOLDER = "static/assets/plots/"
STATUS_AND_COLOURS = {
    "Waiting": "grey",
    "Ghosted": "mediumslateblue",
    "CV Rejected": "tomato",
    "Interviews": "limegreen",
}


def config_rc_params(rcparams=None) -> None:
    """
    Set global rcParams
    """
    rcps = {
        'xaxis.labellocation': 'right',  # location of x label w.r.t. x axis
        'yaxis.labellocation': 'top',  # location of y label w.r.t. y axis
        'axes.labelpad': 1,  # distance of axis label from axis tick labels
        'axes.titlesize': 12,  # master title font size
        'axes.grid': True,
        'grid.linestyle': '--',
        'grid.alpha': 0.3,
        'font.size': 8,  # x, y label AND ticks label AND legend font size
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


def applications_per_month() -> None:
    fig, ax = plt.subplots(figsize=(7,4))

    data = dataset.count_applications_per("month")
    bars = {
        '2026': ([], "coral"),
        '2027': ([], "seagreen"),
    }
    for values in data:
        year = values[0].split(" ")[1]
        bars[year][0].append(values)

    for key, val in bars.items():
        months = [x[0].split(" ")[0] for x in val[0]]
        counts = [x[1] for x in val[0]]
        ax.bar(months, counts, color=val[1], label=key)
        # ax.legend()

    ax.set_ylabel("Number of Applications")
    ax.set_xlabel("Month of the Year")
    ax.tick_params("x", rotation=45)
    ax.set_title("Applications Submitted per Month")
    fig.savefig(PLOTS_FOLDER + "a_over_time.png", dpi=800, bbox_inches='tight')


def applications_status() -> None:
    _all = dataset.count_all()
    waiting = dataset.count_waiting()
    ghosted = dataset.count_ghosted()
    cv_rejected = dataset.count_cv_rejected()
    interviews = dataset.count_interviews()

    fig, ax = plt.subplots(figsize=(6, 3), subplot_kw=dict(aspect="equal"))

    data = [waiting, ghosted, cv_rejected, interviews]
    labels = [
        f"Waiting\n{waiting} ({waiting/_all*100:.0f}%)",
        f"Ghosted\n{ghosted} ({ghosted/_all*100:.0f}%)",
        f"CV Rejected\n{cv_rejected} ({cv_rejected/_all*100:.0f}%)",
        f"Interviews\n{interviews} ({interviews/_all*100:.0f}%)",
    ]
    colors = STATUS_AND_COLOURS.values()

    wedges, texts = ax.pie(data, wedgeprops=dict(width=0.5), startangle=-40, colors=list(colors))
    kw = dict(arrowprops=dict(arrowstyle="-"), zorder=0, va="center")

    for i, p in enumerate(wedges):
        ang = (p.theta2 - p.theta1) / 2. + p.theta1
        y = np.sin(np.deg2rad(ang))
        x = np.cos(np.deg2rad(ang))
        horizontalalignment = {-1: "right", 1: "left"}[int(np.sign(x))]
        connectionstyle = f"angle,angleA=0,angleB={ang}"
        kw["arrowprops"].update({"connectionstyle": connectionstyle})
        ax.annotate(labels[i], xy=(x, y), xytext=(1.35 * np.sign(x), 1.4 * y),
                    horizontalalignment=horizontalalignment, **kw)

    ax.set_title(f"Total Applications: {_all}")
    fig.savefig(PLOTS_FOLDER + "a_status.png", dpi=800)


def applications_per_site() -> None:
    #TODO: this is broken
    data = dataset.count_applications_per_site()
    from pprint import pprint
    pprint(data)

    fig, ax = plt.subplots(figsize=(7, 4))

    for status in list(STATUS_AND_COLOURS.keys()):
        bar_labels = list(data.keys())
        counts = [_dict[status] for _dict in data.values()]
        ax.bar(bar_labels, counts, color=STATUS_AND_COLOURS[status], label=status)
        ax.legend()

    ax.set_ylabel("Number of Applications")
    ax.set_xlabel("Job Posting Website")
    ax.tick_params("x", rotation=45)
    ax.set_title("Applications Per Website")
    fig.savefig(PLOTS_FOLDER + "a_per_site.png", dpi=800, bbox_inches='tight')
import matplotlib.pyplot as plt
import numpy as np
from sql import dataset


def applications_per_month():
    fig, ax = plt.subplots()
    data = dataset.count_applications_per("month")
    months = [x[0] for x in data]
    counts = [x[1] for x in data]
    ax.bar(months, counts)
    plt.show()
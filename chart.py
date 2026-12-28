"""Draw hourly temperature, known failure windows and flagged hours."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

LINE, FLAG, WINDOW = "#2a78d6", "#d03b3b", "#e1e0d9"
TEXT, MUTED, SURFACE = "#0b0b0b", "#52514e", "#fcfcfb"


def draw(hourly, flagged, failures, path):
    figure, axis = plt.subplots(figsize=(12, 5), facecolor=SURFACE)
    axis.set_facecolor(SURFACE)

    for number, row in enumerate(failures.itertuples()):
        axis.axvspan(
            pd.Timestamp(row.window_start), pd.Timestamp(row.window_end),
            color=WINDOW, linewidth=0,
            label="Known failure window" if number == 0 else None,
        )
    axis.plot(pd.to_datetime(hourly["hour_start"]), hourly["avg_temp"],
              color=LINE, linewidth=1.5, label="Hourly average")
    axis.scatter(pd.to_datetime(flagged["hour_start"]), flagged["avg_temp"],
                 color=FLAG, edgecolor=SURFACE, linewidth=0.8, s=45, zorder=3,
                 label="Flagged hour")

    axis.set_title("Machine temperature and flagged hours", loc="left",
                   color=TEXT, fontsize=14, pad=34)
    axis.set_ylabel("Temperature (unit not given in the data)", color=MUTED)
    axis.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO, interval=2))
    axis.xaxis.set_major_formatter(mdates.DateFormatter("%d %b %Y"))
    axis.grid(axis="y", color=WINDOW, linewidth=0.8)
    axis.set_axisbelow(True)
    axis.tick_params(colors=MUTED, length=0)
    axis.spines[:].set_visible(False)
    axis.margins(x=0.01)
    axis.legend(loc="lower left", bbox_to_anchor=(0, 1), ncols=3,
                frameon=False, labelcolor=MUTED, borderaxespad=0.2)
    figure.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(figure)

import matplotlib.pyplot as plt
import seaborn as sns

def plot_driver_pace(driver_pace):
    plt.figure(figsize=(12,8))
    sns.barplot(
        data=driver_pace,
        x="average_lap_time",
        y="Driver",
        hue="Team",
        dodge=False
    )
    plt.title("2021 Bahrain GP - Driver Pace Comparison",
              fontsize=16
                )
    plt.xlabel ("Average lap time(seconds)")
    plt.ylabel ("Driver")
    plt.legend(
        title="constructor",
        bbox_to_anchor=(1.02,1),
        loc="upper left"
    )
    plt.tight_layout()
    plt.show()
def plot_driver_pace_gap(driver_pace):

    plot_data=driver_pace.copy()
    fastest_average=plot_data["average_lap_time"].min()
    plot_data["pace_gap"]=(
        plot_data["average_lap_time"]-fastest_average
    )
    plot_data=plot_data.sort_values("pace_gap")
    plt.figure(figsize=(12,8))
    ax=sns.barplot(
        data=plot_data,
        x="pace_gap",
        y="Driver",
        hue="Team",
        dodge=False
    )
    plt.title(
        "2021 Bahrain GP - Average Pace gap",
        fontsize=16
    )
    plt.xlabel("Gap to the fastest average lap (seconds)")
    plt.ylabel ("Driver")
    plt.legend(
        title="constructor",
        bbox_to_anchor=(1.02,1),
        loc="upper left"
    )
    plt.tight_layout()
    plt.show()

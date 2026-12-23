import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import linregress

def calculate_tyre_compound_pace(laps):
    clean_laps=laps[
        (laps["IsAccurate"])
        &(laps["LapTime"].notna())
        & (~laps["Deleted"])
    ].copy()
    clean_laps["LapTimeSeconds"]=(
        clean_laps["LapTime"].dt.total_seconds()
    )
    clean_laps=clean_laps[clean_laps["LapTimeSeconds"].between(90,110)]
    clean_laps=clean_laps[clean_laps["Compound"].str.upper().isin(
        ["SOFT","MEDIUM","HARD"]
    )].copy()
    compound_pace=(
        clean_laps.groupby(["Driver","Compound"])
        .agg(
            laps_completed=("LapNumber","count"),
            average_lap_time=("LapTimeSeconds","mean"),
            fastest_lap=("LapTimeSeconds","min"),
            average_tyre_age=("TyreLife","mean")
        ).reset_index()
        .sort_values(["Compound","average_lap_time"])
    )
    return compound_pace
def plot_tyre_compound_pace(compound_pace):

    plt.figure(figsize=(12, 8))

    sns.pointplot(
        data=compound_pace,
        x="average_lap_time",
        y="Driver",
        hue="Compound",
        dodge=0.5,
        errorbar=None,
        markers="o",
        linestyles=""
    )

    plt.title("Average Lap Time by Driver and Tyre Compound")
    plt.xlabel("Average Lap Time (seconds)")
    plt.ylabel("Driver")

    plt.xlim(90, 100)

    plt.grid(axis="x", linestyle="--", alpha=0.4)

    plt.tight_layout()
    plt.show()
def calculate_tyre_degradation(laps):

    clean_laps = laps[
        (laps["IsAccurate"])
        & (laps["LapTime"].notna())
        & (~laps["Deleted"])
        & (laps["TyreLife"].notna())
    ].copy()

    clean_laps["LapTimeSeconds"] = (
        clean_laps["LapTime"].dt.total_seconds()
    )

    clean_laps = clean_laps[
        clean_laps["LapTimeSeconds"].between(90, 110)
    ]

    clean_laps = clean_laps[
        clean_laps["Compound"].str.upper().isin(
            ["SOFT", "MEDIUM", "HARD"]
        )
    ]

    degradation = (
        clean_laps
        .groupby(["Driver", "Compound", "Stint", "TyreLife"])
        .agg(
            average_lap_time=("LapTimeSeconds", "mean"),
            laps_completed=("LapNumber", "count")
        )
        .reset_index()
    )

    return degradation
def plot_tyre_degradation(degradation):

    selected_drivers = ["HAM", "VER", "BOT"]

    fig, axes = plt.subplots(
        3, 1,
        figsize=(12, 12),
        sharex=True
    )

    for ax, driver in zip(axes, selected_drivers):

        driver_data = degradation[
            degradation["Driver"] == driver
        ]

        sns.lineplot(
            data=driver_data,
            x="TyreLife",
            y="average_lap_time",
            hue="Compound",
            style="Stint",
            markers=True,
            dashes=False,
            errorbar=None,
            ax=ax
        )

        ax.set_title(f"{driver} - Tyre Degradation")
        ax.set_ylabel("Lap Time (seconds)")
        ax.grid(alpha=0.3)

    axes[-1].set_xlabel("Tyre Age (Laps)")

    plt.tight_layout()
    plt.show()
def calculate_degradation_rate(degradation):

    degradation_rates = []

    grouped = degradation.groupby(
        ["Driver", "Compound", "Stint"]
    )

    for (driver, compound, stint), group in grouped:

        if len(group) < 8:
            continue

        result = linregress(
            group["TyreLife"],
            group["average_lap_time"]
        )

        r_squared = result.rvalue ** 2

        if r_squared < 0.30:
            continue

        degradation_rates.append({
            "Driver": driver,
            "Compound": compound,
            "Stint": stint,
            "laps_analysed": len(group),
            "degradation_rate": result.slope,
            "r_squared": r_squared
        })

    return pd.DataFrame(degradation_rates)
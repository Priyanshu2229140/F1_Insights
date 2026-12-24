import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import linregress

def calculate_tyre_compound_pace(laps):
    clean_laps=laps[
        (laps["IsAccurate"])
        &(laps["LapTime"].notna())
        & (~laps["Deleted"])
        & (laps["PitInTime"].isna())
        & (laps["PitOutTime"].isna())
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

def remove_lap_time_outliers(group):


    if len(group) < 8:
        return group


    q1 = group["LapTimeSeconds"].quantile(0.25)
    q3 = group["LapTimeSeconds"].quantile(0.75)


    iqr = q3 - q1


    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    filtered_group = group[
        group["LapTimeSeconds"].between(
            lower_bound,
            upper_bound
        )
    ]

    return filtered_group



def calculate_tyre_degradation(laps, apply_iqr=True):
    clean_laps = laps[
        (laps["IsAccurate"])
        & (laps["LapTime"].notna())
        & (~laps["Deleted"])
        & (laps["TyreLife"].notna())
        & (laps["PitInTime"].isna())
        & (laps["PitOutTime"].isna())
    ].copy()

    clean_laps["LapTimeSeconds"] = (
        clean_laps["LapTime"].dt.total_seconds()
    )

    clean_laps = clean_laps[
        clean_laps["Compound"].str.upper().isin(
            ["SOFT", "MEDIUM", "HARD"]
        )
    ].copy()

    # Apply IQR filtering only when requested
    if apply_iqr:
        filtered_groups = []

        grouped = clean_laps.groupby(
            ["Driver", "Compound", "Stint"],
            sort=False
        )

        for _, group in grouped:
            filtered_groups.append(
                remove_lap_time_outliers(group)
            )

        if filtered_groups:
            clean_laps = pd.concat(
                filtered_groups,
                ignore_index=True
            )
        else:
            clean_laps = clean_laps.iloc[0:0].copy()

    # Aggregate lap times by tyre age
    degradation = (
        clean_laps
        .groupby(
            ["Driver", "Compound", "Stint", "TyreLife"]
        )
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

        if len(group) < 5:
            continue

        result = linregress(
            group["TyreLife"],
            group["average_lap_time"]
        )

        r_squared = result.rvalue ** 2

        if r_squared >= 0.70:
            trend_strength = "Strong"
        elif r_squared >= 0.40:
            trend_strength = "Moderate"
        else:
            trend_strength = "Weak"

        degradation_rates.append({
            "Driver": driver,
            "Compound": compound,
            "Stint": stint,
            "tyre_age_observations": len(group),
            "degradation_rate": result.slope,
            "r_squared": r_squared,
            "p_value": result.pvalue,
            "trend_strength": trend_strength
        })

    return pd.DataFrame(degradation_rates)
def plot_degradation_rates(degradation_rates):

    if degradation_rates.empty:
        print("No degradation rates available to plot.")
        return

    plot_data = degradation_rates.copy()
    plot_data["StintLabel"] = (
        plot_data["Driver"].astype(str)
        + " - "
        + plot_data["Compound"].astype(str)
        + " - Stint "
        + plot_data["Stint"].astype(int).astype(str)
    )


    plot_data = plot_data.sort_values(
        by="degradation_rate"
    )


    print("\nDegradation plot columns:")
    print(plot_data.columns.tolist())

    plt.figure(
        figsize=(12, max(6, len(plot_data) * 0.4))
    )

    sns.barplot(
        data=plot_data,
        x="degradation_rate",
        y="StintLabel",
        hue="Compound",
        dodge=False
    )

    plt.axvline(
        x=0,
        color="black",
        linestyle="--",
        linewidth=1
    )

    plt.title(
        "Estimated Tyre Degradation Rate by Driver and Stint"
    )

    plt.xlabel(
        "Lap-time change per additional tyre-age lap (seconds)"
    )

    plt.ylabel("Driver / Compound / Stint")
    for index, (_, row) in enumerate(plot_data.iterrows()):
        rate = row["degradation_rate"]
        r_squared = row["r_squared"]

        plt.text(
            rate + 0.005,
            index,
            f"{rate:.3f} | R²={r_squared:.2f}",
            va="center",
            fontsize=8
        )
    plt.tight_layout()
    plt.show()

def plot_reliable_degradation_rates(degradation_rates):
    reliable = degradation_rates[
        degradation_rates["trend_strength"].isin(
            ["Strong", "Moderate"]
        )
    ].copy()

    if reliable.empty:
        print("No reliable degradation trends available.")
        return

    reliable["StintLabel"] = (
        reliable["Driver"]
        + " - "
        + reliable["Compound"]
        + " - Stint "
        + reliable["Stint"].astype(int).astype(str)
    )

    reliable = reliable.sort_values("degradation_rate")

    plt.figure(figsize=(12, 9))

    sns.barplot(
        data=reliable,
        x="degradation_rate",
        y="StintLabel",
        hue="Compound"
    )
    for index, (_, row) in enumerate(reliable.iterrows()):
        rate = row["degradation_rate"]
        r_squared = row["r_squared"]

        plt.text(
            rate + 0.003,
            index,
            f"{rate:.3f} | R²={r_squared:.2f}",
            va="center",
            fontsize=8
        )

    plt.axvline(0, color="black", linestyle="--")
    plt.title("Moderate and Strong Tyre Degradation Trends")
    plt.xlabel("Estimated degradation rate (seconds per tyre-age lap)")
    plt.ylabel("Driver / Compound / Stint")
    plt.tight_layout()
    plt.show()


def compare_degradation_results(baseline, filtered):
    comparison = baseline.merge(
        filtered,
        on=["Driver", "Compound", "Stint"],
        suffixes=("_baseline", "_iqr"),
        how="outer"
    )

    comparison["rate_difference"] = (
        comparison["degradation_rate_iqr"]
        - comparison["degradation_rate_baseline"]
    )

    comparison["r_squared_difference"] = (
        comparison["r_squared_iqr"]
        - comparison["r_squared_baseline"]
    )

    comparison["observations_removed"] = (
        comparison["tyre_age_observations_baseline"]
        - comparison["tyre_age_observations_iqr"]
    )

    comparison = comparison.sort_values(
        by="rate_difference",
        key=lambda values: values.abs(),
        ascending=False
    )

    return comparison

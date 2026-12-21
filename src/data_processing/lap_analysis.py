import pandas as pd


def extract_lap_data(session):

    laps = session.laps.copy()

    return laps


def calculate_driver_pace(laps):

    # Keep laps with valid and accurate timing
    clean_laps = laps[
        (laps["IsAccurate"])
        & (laps["LapTime"].notna())
        & (~laps["Deleted"])
    ].copy()

    # Convert lap time into seconds
    clean_laps["LapTimeSeconds"] = (
        clean_laps["LapTime"].dt.total_seconds()
    )

    # Calculate driver-level statistics
    driver_pace = (
        clean_laps
        .groupby(["Driver", "Team"])
        .agg(
            laps_completed=("LapNumber", "count"),
            average_lap_time=("LapTimeSeconds", "mean"),
            fastest_lap=("LapTimeSeconds", "min"),
            slowest_lap=("LapTimeSeconds", "max")
        )
        .reset_index()
    )

    # Sort by average lap time
    driver_pace = driver_pace.sort_values(
        by="average_lap_time"
    )

    return driver_pace
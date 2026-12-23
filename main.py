#
# from pathlib import Path
#
# from src.data_collection.jolpica_api import fetch_race_results, fetch_season_results
# from src.data_processing.transformation import transform_race_results
#
# # results = fetch_race_results(2021, 1)
# races=fetch_season_results(2021)
# print (f"total races in 2021: {len(races)}")
#
# df = transform_race_results(races)
# print("\nDataset preview:")
# print(df.head())
#
# print("\nDataset shape:", df.shape)
#
# print("\nDataset information:")
# df.info()
# # Step 4: Validate the dataset
# print("\nData validation:")
#
# print("Unique races:", df["round"].nunique())
# print("Unique drivers:", df["driver"].nunique())
# print("Unique constructors:", df["constructor"].nunique())
#
# print(
#     "Duplicate records:",
#     df.duplicated(
#         subset=["season", "round", "driver"]
#     ).sum()
# )
#
# print("\nPoints summary:")
# print(df["points"].describe())
# project_root = Path(__file__).resolve().parent
#
# output_path = (
#     project_root
#     / "data"
#     / "raw"
#     / "race_results_2021.csv"
# )
# output_path.parent.mkdir(parents=True, exist_ok=True)
#
# df.to_csv(output_path, index=False)
#
# print(f"\nDataset saved successfully: {output_path}")
# from src.data_collection.fastf1_loader import load_race_session
# session=load_race_session(
#     year=2021,
#     grand_prix="Bahrain",
#     session_type="R"
# )
# print("Session loaded successfully")
# print("\nEvent info:")
# print(session.event)
# print("\nSession info:")
# print(session.name)
# print("\nAvailable info:")
# print(session.drivers)

from pathlib import Path

from src.data_collection.fastf1_loader import load_race_session

from src.data_processing.lap_analysis import (
    extract_lap_data,
    calculate_driver_pace
)

from src.analytics.pace_analysis import (
    plot_driver_pace,
    plot_driver_pace_gap,
    plot_lap_time_progression
)

from src.analytics.tyre_analysis import (
    calculate_tyre_compound_pace,
    plot_tyre_compound_pace,
    calculate_tyre_degradation,
    plot_tyre_degradation,
    calculate_degradation_rate
)


# ==========================================
# 1. LOAD F1 SESSION
# ==========================================

session = load_race_session(
    year=2021,
    grand_prix="Bahrain",
    session_type="R"
)

laps = extract_lap_data(session)


# ==========================================
# 2. PREPARE LAP TIME DATA
# ==========================================

laps["LapTimeSeconds"] = (
    laps["LapTime"].dt.total_seconds()
)


# ==========================================
# 3. INVESTIGATE BOT​​TAS SUSPICIOUS LAP
# ==========================================

bot_check = laps[
    (laps["Driver"] == "BOT")
    & (laps["Compound"] == "MEDIUM")
    & (laps["TyreLife"] == 5)
]

print("\nBottas suspicious lap:")

print(
    bot_check[
        [
            "LapNumber",
            "LapTimeSeconds",
            "PitInTime",
            "PitOutTime",
            "TrackStatus",
            "IsAccurate",
            "Deleted"
        ]
    ].to_string(index=False)
)

bot_final_stint = laps[
    (laps["Driver"] == "BOT")
    & (laps["LapNumber"].between(48, 57))
]

print("\nBottas final stint inspection:")

print(
    bot_final_stint[
        [
            "LapNumber",
            "LapTimeSeconds",
            "Compound",
            "Stint",
            "TyreLife",
            "FreshTyre",
            "PitInTime",
            "PitOutTime",
            "TrackStatus",
            "IsAccurate"
        ]
    ].to_string(index=False)
)
# ==========================================
# 4. DRIVER PACE ANALYSIS
# ==========================================

driver_pace = calculate_driver_pace(laps)

print("\nDriver pace comparison:")

print(
    driver_pace.to_string(index=False)
)


# ==========================================
# 5. TYRE COMPOUND ANALYSIS
# ==========================================

compound_pace = calculate_tyre_compound_pace(laps)

print("\nRaw lap data sample:")

print(
    laps[
        ["Driver", "LapNumber", "LapTime", "Compound", "TyreLife"]
    ].head(15).to_string(index=False)
)

print("\nTyre compound pace analysis:")

print(
    compound_pace.to_string(index=False)
)


# ==========================================
# 6. TYRE DEGRADATION ANALYSIS
# ==========================================

degradation = calculate_tyre_degradation(laps)

print("\nTyre degradation data:")

print(
    degradation.head(20).to_string(index=False)
)
degradation_rates = calculate_degradation_rate(degradation)

print("\nTyre degradation rates:")
print(degradation_rates.to_string(index=False))

# ==========================================
# 7. SAVE PROCESSED LAP DATA
# ==========================================

project_root = Path(__file__).resolve().parent

output_path = (
    project_root
    / "data"
    / "processed"
    / "bahrain_2021_race_laps.csv"
)

output_path.parent.mkdir(
    parents=True,
    exist_ok=True
)

laps.to_csv(output_path, index=False)

print(f"\nLap data saved successfully: {output_path}")


# ==========================================
# 8. DATA VALIDATION
# ==========================================

print("\nLap data validation:")

print("Total lap records:", len(laps))

print("Unique drivers:", laps["Driver"].nunique())

print("Missing lap times:", laps["LapTime"].isna().sum())


# ==========================================
# 9. GENERATE VISUALISATIONS
# ==========================================

plot_driver_pace(driver_pace)

plot_driver_pace_gap(driver_pace)

plot_lap_time_progression(laps)

plot_tyre_compound_pace(compound_pace)

plot_tyre_degradation(degradation)
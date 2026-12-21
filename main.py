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
from src.data_processing.lap_analysis import (
    extract_lap_data,
    calculate_driver_pace
)
from src.data_collection.fastf1_loader import load_race_session
from src.data_processing.lap_analysis import extract_lap_data


# Step 1: Load the race session
session = load_race_session(
    year=2021,
    grand_prix="Bahrain",
    session_type="R"
)


# Step 2: Extract lap data
laps = extract_lap_data(session)

# Calculate driver pace
driver_pace = calculate_driver_pace(laps)

print("\nDriver pace comparison:")
print(driver_pace.to_string(index=False))
# Step 3: Inspect lap data
print("\nLap dataset preview:")
print(laps.head())

print("\nDataset shape:")
print(laps.shape)


# Step 4: Save lap data
project_root = Path(__file__).resolve().parent

output_path = (
    project_root
    / "data"
    / "processed"
    / "bahrain_2021_race_laps.csv"
)

output_path.parent.mkdir(parents=True, exist_ok=True)

laps.to_csv(output_path, index=False)

print(f"\nLap data saved successfully: {output_path}")


# Step 5: Validate lap data
print("\nLap data validation:")

print("Total lap records:", len(laps))
print("Unique drivers:", laps["Driver"].nunique())

print("\nLap records per driver:")
print(
    laps.groupby("Driver")["LapNumber"]
    .count()
    .sort_values(ascending=False)
)

print("\nMissing lap times:", laps["LapTime"].isna().sum())
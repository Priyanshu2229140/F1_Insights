
from pathlib import Path

from src.data_collection.jolpica_api import fetch_race_results, fetch_season_results
from src.data_processing.transformation import transform_race_results

# results = fetch_race_results(2021, 1)
races=fetch_season_results(2021)
print (f"total races in 2021: {len(races)}")

df = transform_race_results(races)
print("\nDataset preview:")
print(df.head())

print("\nDataset shape:", df.shape)

print("\nDataset information:")
df.info()
# Step 4: Validate the dataset
print("\nData validation:")

print("Unique races:", df["round"].nunique())
print("Unique drivers:", df["driver"].nunique())
print("Unique constructors:", df["constructor"].nunique())

print(
    "Duplicate records:",
    df.duplicated(
        subset=["season", "round", "driver"]
    ).sum()
)

print("\nPoints summary:")
print(df["points"].describe())
project_root = Path(__file__).resolve().parent

output_path = (
    project_root
    / "data"
    / "raw"
    / "race_results_2021.csv"
)
output_path.parent.mkdir(parents=True, exist_ok=True)

df.to_csv(output_path, index=False)

print(f"\nDataset saved successfully: {output_path}")

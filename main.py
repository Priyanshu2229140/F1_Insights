
from pathlib import Path

from src.data_collection.jolpica_api import fetch_race_results
from src.data_processing.transformation import transform_race_results

results = fetch_race_results(2021, 1)

df = transform_race_results(results)

print(df)

print("\nDataset shape:", df.shape)

print("\nDataset information:")
df.info()

project_root = Path(__file__).resolve().parent

output_path = (
    project_root
    / "data"
    / "raw"
    / "race_results_2021_round_1.csv"
)

df.to_csv(output_path, index=False)

print(f"\nDataset saved successfully: {output_path}")

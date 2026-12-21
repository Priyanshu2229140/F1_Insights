
import pandas as pd


def transform_race_results(races):

    records = []

    # Extract information from nested JSON
    for race in races:

        for result in race["Results"]:

            record = {
                "season": race["season"],
                "round": race["round"],
                "race_name": race["raceName"],
                "circuit_name": race["Circuit"]["circuitName"],
                "driver": (
                    result["Driver"]["givenName"]
                    + " "
                    + result["Driver"]["familyName"]
                ),
                "driver_code": result["Driver"].get("code"),
                "constructor": result["Constructor"]["name"],
                "grid": result["grid"],
                "position": result["position"],
                "points": result["points"],
                "laps": result["laps"],
                "status": result["status"],
            }

            records.append(record)

    # Convert records into a DataFrame
    df = pd.DataFrame(records)

    # Convert numerical columns
    numeric_columns = [
        "season",
        "round",
        "grid",
        "position",
        "points",
        "laps"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    return df

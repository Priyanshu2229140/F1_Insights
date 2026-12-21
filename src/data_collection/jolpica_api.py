from urllib import response

import requests
from urllib3.util import url


def fetch_race_results(year, round_number):
    url= (f"https://api.jolpi.ca/ergast/f1/"
          f"{year}/{round_number}/results.json?limit=1000")
    response=requests.get(url, timeout=30)
    response.raise_for_status()

    data=response.json()
    races=data["MRData"]["RaceTable"]["Races"]

def fetch_season_results(year):

    url = f"https://api.jolpi.ca/ergast/f1/{year}/results.json"

    limit = 100
    offset = 0

    all_races = {}

    while True:

        params = {
            "limit": limit,
            "offset": offset
        }

        headers = {
            "User-Agent": "F1Insights/1.0"
        }

        response = requests.get(
            url,
            params=params,
            headers=headers,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()
        mr_data = data["MRData"]

        races = mr_data["RaceTable"]["Races"]

        for race in races:

            round_number = race["round"]

            if round_number not in all_races:
                all_races[round_number] = {
                    **race,
                    "Results": []
                }

            all_races[round_number]["Results"].extend(
                race["Results"]
            )

        total = int(mr_data["total"])
        offset += int(mr_data["limit"])

        if offset >= total:
            break

    return list(all_races.values())
    return races
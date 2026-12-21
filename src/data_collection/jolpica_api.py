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
    return races
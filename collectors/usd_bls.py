import requests
import pandas as pd

from datetime import datetime, timezone
from pathlib import Path


BLS_API_URL = "https://api.bls.gov/publicAPI/v1/timeseries/data/"

SERIES = {
    "CPI": "CUSR0000SA0",
    "UNEMPLOYMENT_RATE": "LNS14000000",
    "NONFARM_PAYROLL": "CES0000000001",
}


def fetch_bls_data():
    current_year = datetime.now(timezone.utc).year

    payload = {
        "seriesid": list(SERIES.values()),
        "startyear": str(current_year - 9),
        "endyear": str(current_year),
    }

    response = requests.post(
        BLS_API_URL,
        json=payload,
        timeout=30
    )

    response.raise_for_status()
    result = response.json()

    if result.get("status") != "REQUEST_SUCCEEDED":
        raise RuntimeError(
            f"BLS request failed: {result.get('message')}"
        )

    records = []

    for group in result.get("Results", []):
        for series in group.get("series", []):
            series_id = series.get("seriesID")

            series_name = next(
                (
                    name for name, code in SERIES.items()
                    if code == series_id
                ),
                series_id
            )

            for observation in series.get("data", []):
                period = observation.get("period", "")

                # Exclude annual averages.
                if not period.startswith("M") or period == "M13":
                    continue

                records.append({
                    "currency": "USD",
                    "series_name": series_name,
                    "series_id": series_id,
                    "year": observation["year"],
                    "period": period,
                    "value": float(observation["value"]),
                    "footnotes": "; ".join(
                        note.get("text", "")
                        for note in observation.get("footnotes", [])
                        if note.get("text")
                    ),
                    "retrieved_at_utc": datetime.now(
                        timezone.utc
                    ).isoformat()
                })

    if not records:
        raise RuntimeError("BLS returned no observations.")

    return pd.DataFrame(records)


def main():
    data = fetch_bls_data()

    project_root = Path(__file__).resolve().parents[1]
    output_dir = project_root / "data" / "raw"

    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "usd_bls_monthly.csv"

    data.to_csv(output_file, index=False)

    print("USD BLS data collection successful.")
    print(f"Observations collected: {len(data)}")
    print(f"Saved to: {output_file}")


if __name__ == "__main__":
    main()

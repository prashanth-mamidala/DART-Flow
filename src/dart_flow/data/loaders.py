"""Dataset loaders for the four datasets named in the paper.

Public access status at run time:
- NAB: public CSV files from the numenta/NAB GitHub repository.
- Yahoo Webscope S5: gated. Yahoo requires a signed Data Sharing Agreement
  and the Hugging Face mirror requires accepting conditions after login.
  This loader therefore reports not_run instead of downloading a mirror.
- UCI Electricity Load Diagrams: original UCI zip is about 249 MB. This
  run uses the documented LSTNet/GluonTS hourly aggregated subset derived
  from the same UCI source, 321 series, and samples clients and hours.
- NYC Taxi: public NYC TLC yellow taxi January 2024 Parquet file,
  aggregated to hourly pickup counts.
"""
import gzip
import io
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

CACHE = Path(__file__).resolve().parents[3] / "data" / "cache"

NAB_FILES = {
    "machine_temperature_system_failure": "https://raw.githubusercontent.com/numenta/NAB/master/data/realKnownCause/machine_temperature_system_failure.csv",
    "exchange_2_cpc_results": "https://raw.githubusercontent.com/numenta/NAB/master/data/realAdExchange/exchange-2_cpc_results.csv",
    "ec2_cpu_utilization_825cc2": "https://raw.githubusercontent.com/numenta/NAB/master/data/realAWSCloudwatch/ec2_cpu_utilization_825cc2.csv",
}

ELECTRICITY_URL = "https://raw.githubusercontent.com/laiguokun/multivariate-time-series-data/master/electricity/electricity.txt.gz"
TAXI_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet"


def _download(url: str, filename: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / filename
    if not path.exists() or path.stat().st_size == 0:
        urllib.request.urlretrieve(url, path)
    return path


def load_nab(max_records: int) -> tuple[np.ndarray, dict]:
    series = []
    counts = {}
    for name, url in NAB_FILES.items():
        path = _download(url, f"nab_{name}.csv")
        frame = pd.read_csv(path)
        values = frame["value"].astype(float).to_numpy()
        counts[name] = int(len(values))
        # Normalize each series by its own median and IQR before pooling,
        # because the three metrics have different units and scales.
        median = np.median(values)
        iqr = max(np.quantile(values, 0.75) - np.quantile(values, 0.25), 1e-9)
        series.append((values - median) / iqr)
    values = np.concatenate(series)[:max_records]
    return values, {
        "source": "numenta/NAB GitHub public CSV files",
        "files": counts,
        "sample": "Three named series, each normalized by its own median and IQR, concatenated in file order and capped by config",
        "decision_task": "Alert when normalized metric score reaches the 90th percentile threshold",
    }


def load_yahoo_s5(max_records: int) -> tuple[None, dict]:
    return None, {
        "status": "not_run",
        "reason": "Yahoo Webscope S5 requires a signed Yahoo Data Sharing Agreement for academic non-commercial research, and the YahooResearch Hugging Face mirror requires login and accepting conditions. No credentials or agreement were used, and no unauthorized mirror was downloaded.",
        "decision_task": "Planned: anomaly alert on A1Benchmark real traffic series",
    }


def load_electricity(max_records: int) -> tuple[np.ndarray, dict]:
    path = _download(ELECTRICITY_URL, "electricity.txt.gz")
    with gzip.open(path, "rt") as handle:
        matrix = np.loadtxt(handle, delimiter=",")
    # matrix shape is time steps by clients in the LSTNet layout.
    clients = 10
    hours = min(matrix.shape[0], max_records // clients)
    block = matrix[:hours, :clients]
    # Normalize each client by its own median and IQR before pooling.
    medians = np.median(block, axis=0)
    iqrs = np.maximum(np.quantile(block, 0.75, axis=0) - np.quantile(block, 0.25, axis=0), 1e-9)
    values = ((block - medians) / iqrs).T.reshape(-1)
    return values, {
        "source": "LSTNet/GluonTS hourly aggregated subset derived from UCI ElectricityLoadDiagrams20112014",
        "original_uci": "370 clients, 15 minute readings, zip about 249 MB, not downloaded in full for this bounded run",
        "sample": f"First {clients} clients and first {hours} hourly steps, each client normalized by its own median and IQR, client-major order",
        "matrix_shape": list(matrix.shape),
        "decision_task": "High demand alert when normalized hourly consumption reaches the 90th percentile threshold",
    }


def load_nyc_taxi(max_records: int) -> tuple[np.ndarray, dict]:
    path = _download(TAXI_URL, "yellow_tripdata_2024-01.parquet")
    frame = pd.read_parquet(path, columns=["tpep_pickup_datetime"])
    total_trips = int(len(frame))
    pickups = pd.to_datetime(frame["tpep_pickup_datetime"])
    # The monthly file contains a small number of out-of-month timestamps.
    pickups = pickups[(pickups >= "2024-01-01") & (pickups < "2024-02-01")]
    hourly = pickups.dt.floor("h").value_counts().sort_index().astype(float)
    hourly = hourly.reindex(
        pd.date_range("2024-01-01", "2024-01-31 23:00", freq="h"), fill_value=0.0
    )
    values = hourly.to_numpy()[:max_records]
    return values, {
        "source": "NYC TLC yellow taxi trip records, January 2024 Parquet",
        "total_trips_in_file": total_trips,
        "sample": "All January 2024 pickups aggregated to hourly pickup counts",
        "decision_task": "High demand hour alert when normalized hourly pickup count reaches the 90th percentile threshold",
    }


LOADERS = {
    "nab": load_nab,
    "yahoo_webscope_s5": load_yahoo_s5,
    "uci_electricity": load_electricity,
    "nyc_taxi": load_nyc_taxi,
}

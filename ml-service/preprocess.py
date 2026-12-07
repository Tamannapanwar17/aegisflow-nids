import os
import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

FEATURE_COLUMNS = [
    "Flow Duration",
    "Total Fwd Packets",
    "SYN Flag Count",
    "Packet Length Mean",
    "Flow Bytes/s",
    "Fwd IAT Mean",
]

FEATURE_NAMES = [
    "flow_duration",
    "total_fwd_packets",
    "syn_flag_count",
    "packet_length_mean",
    "flow_bytes_per_sec",
    "fwd_iat_mean",
]

CLASSES = ["BENIGN", "DDoS", "PortScan", "BruteForce"]

def load_and_preprocess(csv_path: str = "cicids_sample.csv"):
    scaler = StandardScaler()

    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        df.columns = df.columns.str.strip()
        df = df.replace([np.inf, -np.inf], np.nan).dropna()
        df = df[df["Label"].isin(CLASSES)]

        X = df[FEATURE_COLUMNS].values.astype("float32")
        y = df["Label"].apply(lambda lbl: CLASSES.index(lbl)).values
        X_scaled = scaler.fit_transform(X)
    else:
        rng = np.random.default_rng(42)
        X = rng.normal(loc=0.5, scale=0.2, size=(4000, 6)).astype("float32")
        y = rng.integers(0, 4, size=(4000,))

        X[y == 1, 2] += 4.5  # DDoS -> elevated SYN Flag Count
        X[y == 2, 5] -= 0.45 # PortScan -> ultra-short Fwd IAT Mean
        X[y == 3, 1] += 3.8  # BruteForce -> burst in Total Fwd Packets
        X_scaled = scaler.fit_transform(X)

    joblib.dump(scaler, "scaler.pkl")
    return X_scaled, y

if __name__ == "__main__":
    X_data, y_data = load_and_preprocess()
    print(f"Preprocessed {X_data.shape[0]} flows and saved scaler.pkl")

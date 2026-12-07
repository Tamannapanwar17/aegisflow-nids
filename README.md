# AegisFlow: Explainable Real-Time Network Intrusion Detection System (NIDS)

Cloud-native intrusion detection pipeline pairing a **Core Java (Javalin + HikariCP)** packet-flow gateway and **MySQL** threat database with an asynchronous **FastAPI** inference engine powered by a custom **Keras `MultiHeadAttention` Transformer**.

## Architecture
- **Tier-1 Fast Filtering (Java + MySQL):** Sub-millisecond IP reputation lookup against `ip_watchlist` via HikariCP connection pooling.
- **Tier-2 Deep Learning Inference (Keras + FastAPI):** Feature-tokenizer Transformer with `MultiHeadAttention` classifying `BENIGN`, `DDoS`, `PortScan`, and `BruteForce` flows while exposing live token-level attention scores.
- **SOC Analyst Dashboard (HTML/CSS/JS):** Displays live alerts and renders feature-attribution bars explaining *which* packet metrics triggered each alert.

## Quick Start
```bash
docker compose up --build

```

## Live SOC Dashboard Preview
![AegisFlow SOC Dashboard](dashboard.png)

## Live SOC Dashboard Preview
![AegisFlow SOC Dashboard](dashboard.png)

CREATE DATABASE IF NOT EXISTS aegisflow_db;
USE aegisflow_db;

CREATE TABLE ip_watchlist (
    ip_address VARCHAR(45) PRIMARY KEY,
    threat_category VARCHAR(50) NOT NULL,
    confidence_score DECIMAL(5, 2) NOT NULL,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO ip_watchlist (ip_address, threat_category, confidence_score)
VALUES ('192.168.1.250', 'Known Botnet C2', 99.50);

CREATE TABLE threat_alerts (
    alert_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    src_ip VARCHAR(45) NOT NULL,
    dst_ip VARCHAR(45) NOT NULL,
    dst_port INT NOT NULL,
    attack_type VARCHAR(50) NOT NULL,
    confidence DECIMAL(5, 4) NOT NULL,
    attention_weights JSON NOT NULL,
    detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_detected_at (detected_at),
    INDEX idx_src_ip (src_ip)
);

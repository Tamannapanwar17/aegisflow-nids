package com.aegisflow;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.zaxxer.hikari.HikariConfig;
import com.zaxxer.hikari.HikariDataSource;
import io.javalin.Javalin;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.sql.*;
import java.util.*;

public class App {
    private static HikariDataSource dataSource;
    private static final ObjectMapper mapper = new ObjectMapper();
    private static final HttpClient httpClient = HttpClient.newHttpClient();
    private static final String ML_SERVICE_URL = System.getenv().getOrDefault("ML_URL", "http://ml-service:8000/predict");

    public static void main(String[] args) {
        initDatabase();

        Javalin app = Javalin.create(config -> {
            config.bundledPlugins.enableCors(cors -> cors.addRule(it -> it.anyHost()));
        }).start(8080);

        app.post("/api/ingest", ctx -> {
            JsonNode payload = mapper.readTree(ctx.body());
            String srcIp = payload.get("src_ip").asText();
            String dstIp = payload.get("dst_ip").asText();
            int dstPort = payload.get("dst_port").asInt();

            String blacklistedCategory = checkWatchlist(srcIp);
            if (blacklistedCategory != null) {
                ctx.json(Map.of("status", "BLOCKED_BY_RULE", "reason", blacklistedCategory));
                return;
            }

            String mlPayload = mapper.writeValueAsString(Map.of("features", payload.get("features")));
            HttpRequest request = HttpRequest.newBuilder()
                    .uri(URI.create(ML_SERVICE_URL))
                    .header("Content-Type", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(mlPayload))
                    .build();

            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            JsonNode mlResult = mapper.readTree(response.body());

            String attackType = mlResult.get("attack_type").asText();
            double confidence = mlResult.get("confidence").asDouble();
            String attentionJson = mlResult.get("attention_weights").toString();

            if (!"BENIGN".equals(attackType)) {
                saveAlert(srcIp, dstIp, dstPort, attackType, confidence, attentionJson);
            }

            ctx.json(Map.of(
                "status", "BENIGN".equals(attackType) ? "ALLOWED" : "ALERT_TRIGGERED",
                "attack_type", attackType,
                "confidence", confidence,
                "attention_weights", mlResult.get("attention_weights")
            ));
        });

        app.get("/api/alerts", ctx -> {
            List<Map<String, Object>> alerts = new ArrayList<>();
            String sql = "SELECT * FROM threat_alerts ORDER BY detected_at DESC LIMIT 15";
            try (Connection conn = dataSource.getConnection();
                 PreparedStatement stmt = conn.prepareStatement(sql);
                 ResultSet rs = stmt.executeQuery()) {
                while (rs.next()) {
                    alerts.add(Map.of(
                        "alert_id", rs.getLong("alert_id"),
                        "src_ip", rs.getString("src_ip"),
                        "dst_port", rs.getInt("dst_port"),
                        "attack_type", rs.getString("attack_type"),
                        "confidence", rs.getDouble("confidence"),
                        "attention_weights", mapper.readTree(rs.getString("attention_weights")),
                        "detected_at", rs.getString("detected_at")
                    ));
                }
            }
            ctx.json(alerts);
        });
    }

    private static void initDatabase() {
        HikariConfig config = new HikariConfig();
        config.setJdbcUrl(System.getenv().getOrDefault("DB_URL", "jdbc:mysql://mysql-db:3306/aegisflow_db"));
        config.setUsername(System.getenv().getOrDefault("DB_USER", "root"));
        config.setPassword(System.getenv().getOrDefault("DB_PASS", "rootpassword"));
        config.setMaximumPoolSize(10);
        dataSource = new HikariDataSource(config);
    }

    private static String checkWatchlist(String ip) throws SQLException {
        String sql = "SELECT threat_category FROM ip_watchlist WHERE ip_address = ?";
        try (Connection conn = dataSource.getConnection();
             PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setString(1, ip);
            ResultSet rs = stmt.executeQuery();
            return rs.next() ? rs.getString("threat_category") : null;
        }
    }

    private static void saveAlert(String src, String dst, int port, String type, double conf, String attnJson) throws SQLException {
        String sql = "INSERT INTO threat_alerts (src_ip, dst_ip, dst_port, attack_type, confidence, attention_weights) VALUES (?, ?, ?, ?, ?, ?)";
        try (Connection conn = dataSource.getConnection();
             PreparedStatement stmt = conn.prepareStatement(sql)) {
            stmt.setString(1, src);
            stmt.setString(2, dst);
            stmt.setInt(3, port);
            stmt.setString(4, type);
            stmt.setDouble(5, conf);
            stmt.setString(6, attnJson);
            stmt.executeUpdate();
        }
    }
}

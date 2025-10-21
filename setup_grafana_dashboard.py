#!/usr/bin/env python
import requests
import json
import time

def setup_grafana_dashboard():
    """Настройка дашборда Grafana для системы обнаружения мошенничества"""
    
    # Ждем, пока Grafana запустится
    print("Ожидание запуска Grafana...")
    time.sleep(10)
    
    grafana_url = "http://localhost:3000"
    username = "admin"
    password = "admin"
    
    # Создаем дашборд
    dashboard_config = {
        "dashboard": {
            "id": None,
            "title": "Fraud Detection System",
            "tags": ["fraud", "detection", "transactions"],
            "timezone": "browser",
            "panels": [
                {
                    "id": 1,
                    "title": "Total Transactions",
                    "type": "stat",
                    "targets": [
                        {
                            "expr": "fraud_detection_transactions_total",
                            "refId": "A"
                        }
                    ],
                    "gridPos": {"h": 8, "w": 6, "x": 0, "y": 0},
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "palette-classic"},
                            "unit": "short"
                        }
                    }
                },
                {
                    "id": 2,
                    "title": "Fraud Transactions",
                    "type": "stat",
                    "targets": [
                        {
                            "expr": "fraud_detection_fraud_transactions_total",
                            "refId": "A"
                        }
                    ],
                    "gridPos": {"h": 8, "w": 6, "x": 6, "y": 0},
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "thresholds"},
                            "thresholds": {
                                "steps": [
                                    {"color": "green", "value": 0},
                                    {"color": "yellow", "value": 1},
                                    {"color": "red", "value": 2}
                                ]
                            },
                            "unit": "short"
                        }
                    }
                },
                {
                    "id": 3,
                    "title": "Processed Transactions",
                    "type": "stat",
                    "targets": [
                        {
                            "expr": "fraud_detection_processed_transactions_total",
                            "refId": "A"
                        }
                    ],
                    "gridPos": {"h": 8, "w": 6, "x": 12, "y": 0},
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "palette-classic"},
                            "unit": "short"
                        }
                    }
                },
                {
                    "id": 4,
                    "title": "Blocked Transactions",
                    "type": "stat",
                    "targets": [
                        {
                            "expr": "fraud_detection_blocked_transactions_total",
                            "refId": "A"
                        }
                    ],
                    "gridPos": {"h": 8, "w": 6, "x": 18, "y": 0},
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "thresholds"},
                            "thresholds": {
                                "steps": [
                                    {"color": "green", "value": 0},
                                    {"color": "yellow", "value": 1},
                                    {"color": "red", "value": 2}
                                ]
                            },
                            "unit": "short"
                        }
                    }
                },
                {
                    "id": 5,
                    "title": "Total Amount",
                    "type": "stat",
                    "targets": [
                        {
                            "expr": "fraud_detection_total_amount",
                            "refId": "A"
                        }
                    ],
                    "gridPos": {"h": 8, "w": 12, "x": 0, "y": 8},
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "palette-classic"},
                            "unit": "currencyRUB"
                        }
                    }
                },
                {
                    "id": 6,
                    "title": "Fraud Amount",
                    "type": "stat",
                    "targets": [
                        {
                            "expr": "fraud_detection_fraud_amount",
                            "refId": "A"
                        }
                    ],
                    "gridPos": {"h": 8, "w": 12, "x": 12, "y": 8},
                    "fieldConfig": {
                        "defaults": {
                            "color": {"mode": "thresholds"},
                            "thresholds": {
                                "steps": [
                                    {"color": "green", "value": 0},
                                    {"color": "yellow", "value": 100000},
                                    {"color": "red", "value": 200000}
                                ]
                            },
                            "unit": "currencyRUB"
                        }
                    }
                }
            ],
            "time": {
                "from": "now-1h",
                "to": "now"
            },
            "refresh": "5s"
        }
    }
    
    try:
        # Создаем дашборд
        response = requests.post(
            f"{grafana_url}/api/dashboards/db",
            json=dashboard_config,
            auth=(username, password),
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print("✅ Дашборд Grafana создан успешно!")
            print(f"URL: {grafana_url}/d/fraud-detection/fraud-detection-system")
        else:
            print(f"❌ Ошибка создания дашборда: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"❌ Ошибка подключения к Grafana: {e}")

if __name__ == "__main__":
    setup_grafana_dashboard()


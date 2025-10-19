class MLModel:
    def __init__(self, version: str = 'v1.0'):
        self.version = version
        # Заглушка: модель может быть загружена из файла/сервиса

    def predict(self, features: dict) -> float:
        # Простейшая эвристика как заглушка для вероятности
        amount = features.get('amount', 0.0)
        base = 0.1 if amount < 1000 else 0.7 if amount > 50000 else 0.3
        # Пример: ночные операции немного повышают риск
        if features.get('hour', 12) in [0,1,2,3,4,5]:
            base += 0.1
        return max(0.0, min(1.0, base))


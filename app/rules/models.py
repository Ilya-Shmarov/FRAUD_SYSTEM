from django.db import models
from django.utils import timezone

class Rule(models.Model):
    """Модель правила обнаружения мошенничества"""
    
    RULE_TYPES = [
        ('threshold', 'Порог суммы'),
        ('pattern', 'Паттерн-анализ'),
        ('composite', 'Составное правило'),
        ('ml', 'Машинное обучение'),
        ('account_blacklist', 'Черный список аккаунтов'),
        ('time_based', 'Временные ограничения'),
        ('location_based', 'Географические ограничения'),
        ('frequency_based', 'Частота операций'),
    ]
    
    name = models.CharField(max_length=200, verbose_name="Название правила")
    rule_type = models.CharField(max_length=50, choices=RULE_TYPES, verbose_name="Тип правила")
    description = models.TextField(verbose_name="Описание")
    condition = models.JSONField(verbose_name="Условие правила")
    is_active = models.BooleanField(default=True, verbose_name="Активно")
    priority = models.IntegerField(default=1, verbose_name="Приоритет")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создано")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Обновлено")
    
    class Meta:
        verbose_name = "Правило"
        verbose_name_plural = "Правила"
        ordering = ['priority', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.get_rule_type_display()})"

class RuleExecutionLog(models.Model):
    """Лог выполнения правил"""
    
    transaction = models.ForeignKey(
        'transactions.Transaction', 
        on_delete=models.CASCADE,
        verbose_name="Транзакция"
    )
    rule = models.ForeignKey(
        Rule, 
        on_delete=models.CASCADE,
        verbose_name="Правило"
    )
    triggered = models.BooleanField(verbose_name="Сработало")
    details = models.JSONField(blank=True, null=True, verbose_name="Детали")
    executed_at = models.DateTimeField(auto_now_add=True, verbose_name="Выполнено")
    
    class Meta:
        verbose_name = "Лог выполнения правила"
        verbose_name_plural = "Логи выполнения правил"
        ordering = ['-executed_at']
    
    def __str__(self):
        status = "Сработало" if self.triggered else "Не сработало"
        return f"{self.rule.name} - {status}"





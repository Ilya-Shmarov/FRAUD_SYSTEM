from django.db import models
from django.utils import timezone

class Notification(models.Model):
    """Модель уведомления"""
    
    CHANNEL_CHOICES = [
        ('telegram', 'Telegram'),
        ('email', 'Email'),
        ('webhook', 'Webhook'),
        ('sms', 'SMS'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Ожидает отправки'),
        ('sent', 'Отправлено'),
        ('failed', 'Ошибка отправки'),
        ('delivered', 'Доставлено'),
    ]
    
    transaction = models.ForeignKey(
        'transactions.Transaction',
        on_delete=models.CASCADE,
        verbose_name="Транзакция"
    )
    channel = models.CharField(
        max_length=20,
        choices=CHANNEL_CHOICES,
        verbose_name="Канал"
    )
    recipient = models.CharField(max_length=200, verbose_name="Получатель")
    message = models.TextField(verbose_name="Сообщение")
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="Статус"
    )
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name="Отправлено")
    error_message = models.TextField(blank=True, null=True, verbose_name="Сообщение об ошибке")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Создано")
    
    class Meta:
        verbose_name = "Уведомление"
        verbose_name_plural = "Уведомления"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_channel_display()} - {self.transaction.correlation_id}"
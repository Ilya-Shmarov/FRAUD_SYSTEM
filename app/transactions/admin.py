# app/transactions/admin.py
from django.contrib import admin
from django.http import HttpResponse
import csv
from datetime import datetime
from .models import Transaction
from app.rules.models import Rule, RuleExecutionLog
from app.notifications.models import Notification

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['id', 'amount', 'from_account', 'to_account', 'status', 'is_fraud', 'timestamp']
    list_filter = ['status', 'is_fraud', 'transaction_type', 'timestamp']
    search_fields = ['from_account', 'to_account', 'correlation_id']
    readonly_fields = ['id', 'correlation_id', 'created_at']
    actions = ['export_as_csv', 'export_fraud_only', 'send_notifications']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('id', 'correlation_id', 'amount', 'from_account', 'to_account')
        }),
        ('Детали', {
            'fields': ('transaction_type', 'timestamp', 'status', 'is_fraud', 'fraud_score')
        }),
        ('Метаданные', {
            'fields': ('metadata', 'created_at')
        }),
    )
    
    def export_as_csv(self, request, queryset):
        """Экспорт транзакций в CSV"""
        meta = self.model._meta
        field_names = [field.name for field in meta.fields]
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename={meta}.csv'
        
        writer = csv.writer(response)
        writer.writerow(field_names)
        for obj in queryset:
            writer.writerow([getattr(obj, field) for field in field_names])
        
        return response
    
    export_as_csv.short_description = "Экспорт выбранных транзакций в CSV"
    
    def export_fraud_only(self, request, queryset):
        """Экспорт только мошеннических транзакций в CSV"""
        fraud_transactions = queryset.filter(is_fraud=True)
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename=fraud_transactions_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        
        writer = csv.writer(response)
        writer.writerow([
            'Transaction ID', 'Correlation ID', 'Amount', 'From Account', 'To Account',
            'Transaction Type', 'Timestamp', 'Status', 'Fraud Score', 'Created At'
        ])
        
        for transaction in fraud_transactions:
            writer.writerow([
                str(transaction.id),
                transaction.correlation_id,
                float(transaction.amount),
                transaction.from_account,
                transaction.to_account,
                transaction.transaction_type,
                transaction.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                transaction.status,
                round(transaction.fraud_score, 2),
                transaction.created_at.strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        return response
    
    export_fraud_only.short_description = "Экспорт только мошеннических транзакций в CSV"
    
    def send_notifications(self, request, queryset):
        """Отправка уведомлений для выбранных транзакций"""
        from app.notifications.notification_sender import UniversalNotificationSender
        
        sender = UniversalNotificationSender()
        notifications_sent = 0
        
        for transaction in queryset.filter(is_fraud=True):
            try:
                sender.send_fraud_notification(transaction)
                notifications_sent += 1
            except Exception as e:
                self.message_user(request, f"Ошибка отправки уведомления для транзакции {transaction.correlation_id}: {e}", level='ERROR')
        
        if notifications_sent > 0:
            self.message_user(request, f"Уведомления отправлены для {notifications_sent} мошеннических транзакций", level='SUCCESS')
        else:
            self.message_user(request, "Нет мошеннических транзакций для отправки уведомлений", level='WARNING')
    
    send_notifications.short_description = "Отправить уведомления для мошеннических транзакций"

@admin.register(Rule)
class RuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'rule_type', 'is_active', 'priority', 'created_at']
    list_filter = ['rule_type', 'is_active']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['activate_rules', 'deactivate_rules']
    
    fieldsets = (
        ('Основная информация', {
            'fields': ('name', 'rule_type', 'description', 'is_active', 'priority')
        }),
        ('Условия правила', {
            'fields': ('condition',)
        }),
        ('Временные метки', {
            'fields': ('created_at', 'updated_at')
        }),
    )
    
    def activate_rules(self, request, queryset):
        queryset.update(is_active=True)
    activate_rules.short_description = "Активировать выбранные правила"
    
    def deactivate_rules(self, request, queryset):
        queryset.update(is_active=False)
    deactivate_rules.short_description = "Деактивировать выбранные правила"

@admin.register(RuleExecutionLog)
class RuleExecutionLogAdmin(admin.ModelAdmin):
    list_display = ['transaction', 'rule', 'triggered', 'executed_at']
    list_filter = ['triggered', 'rule', 'executed_at']
    readonly_fields = ['transaction', 'rule', 'triggered', 'details', 'executed_at']

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['transaction', 'channel', 'status', 'sent_at']
    list_filter = ['channel', 'status', 'sent_at']
    readonly_fields = ['transaction', 'channel', 'recipient', 'message', 'sent_at']
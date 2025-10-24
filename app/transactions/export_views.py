#!/usr/bin/env python3
"""
CSV export views for transactions and notifications
"""
import csv
import io
from datetime import datetime, timedelta
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views import View
from django.shortcuts import render
from django.db import models
from .models import Transaction
from app.notifications.models import Notification
from app.rules.models import Rule
import json

class CSVExportView(View):
    """CSV export functionality"""
    
    def get(self, request):
        """Display export options page"""
        return render(request, 'transactions/export.html')
    
    def post(self, request):
        """Handle CSV export requests"""
        export_type = request.POST.get('export_type')
        date_from = request.POST.get('date_from')
        date_to = request.POST.get('date_to')
        fraud_only = request.POST.get('fraud_only') == 'on'
        
        if export_type == 'transactions':
            return self._export_transactions(date_from, date_to, fraud_only)
        elif export_type == 'notifications':
            return self._export_notifications(date_from, date_to)
        elif export_type == 'rules':
            return self._export_rules()
        elif export_type == 'summary':
            return self._export_summary(date_from, date_to)
        else:
            return JsonResponse({'error': 'Invalid export type'}, status=400)
    
    def _export_transactions(self, date_from, date_to, fraud_only):
        """Export transactions to CSV"""
        # Create CSV response
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="transactions_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        
        writer = csv.writer(response)
        
        # Write header
        writer.writerow([
            'Transaction ID', 'Correlation ID', 'Amount', 'From Account', 'To Account',
            'Transaction Type', 'Timestamp', 'Status', 'Is Fraud', 'Fraud Score',
            'Created At', 'Metadata'
        ])
        
        # Build query
        queryset = Transaction.objects.all()
        
        if date_from:
            queryset = queryset.filter(timestamp__date__gte=date_from)
        if date_to:
            queryset = queryset.filter(timestamp__date__lte=date_to)
        if fraud_only:
            queryset = queryset.filter(is_fraud=True)
        
        # Write data
        for transaction in queryset.order_by('-timestamp'):
            writer.writerow([
                str(transaction.id),
                transaction.correlation_id,
                float(transaction.amount),
                transaction.from_account,
                transaction.to_account,
                transaction.transaction_type,
                transaction.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                transaction.status,
                'Yes' if transaction.is_fraud else 'No',
                round(transaction.fraud_score, 2),
                transaction.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                json.dumps(transaction.metadata) if transaction.metadata else ''
            ])
        
        return response
    
    def _export_notifications(self, date_from, date_to):
        """Export notifications to CSV"""
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="notifications_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        
        writer = csv.writer(response)
        
        # Write header
        writer.writerow([
            'Notification ID', 'Transaction ID', 'Channel', 'Recipient', 'Message',
            'Status', 'Sent At'
        ])
        
        # Build query
        queryset = Notification.objects.all()
        
        if date_from:
            queryset = queryset.filter(sent_at__date__gte=date_from)
        if date_to:
            queryset = queryset.filter(sent_at__date__lte=date_to)
        
        # Write data
        for notification in queryset.order_by('-sent_at'):
            writer.writerow([
                notification.id,
                notification.transaction.correlation_id,
                notification.channel,
                notification.recipient,
                notification.message,
                notification.status,
                notification.sent_at.strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        return response
    
    def _export_rules(self):
        """Export rules to CSV"""
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="rules_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        
        writer = csv.writer(response)
        
        # Write header
        writer.writerow([
            'Rule ID', 'Name', 'Rule Type', 'Description', 'Is Active', 'Priority',
            'Created At', 'Updated At', 'Condition'
        ])
        
        # Write data
        for rule in Rule.objects.all().order_by('priority'):
            writer.writerow([
                rule.id,
                rule.name,
                rule.rule_type,
                rule.description,
                'Yes' if rule.is_active else 'No',
                rule.priority,
                rule.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                rule.updated_at.strftime('%Y-%m-%d %H:%M:%S'),
                json.dumps(rule.condition) if rule.condition else ''
            ])
        
        return response
    
    def _export_summary(self, date_from, date_to):
        """Export summary statistics to CSV"""
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = f'attachment; filename="summary_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
        
        writer = csv.writer(response)
        
        # Build query
        queryset = Transaction.objects.all()
        
        if date_from:
            queryset = queryset.filter(timestamp__date__gte=date_from)
        if date_to:
            queryset = queryset.filter(timestamp__date__lte=date_to)
        
        # Calculate statistics
        total_transactions = queryset.count()
        fraud_transactions = queryset.filter(is_fraud=True).count()
        normal_transactions = total_transactions - fraud_transactions
        fraud_rate = (fraud_transactions / total_transactions * 100) if total_transactions > 0 else 0
        
        total_amount = queryset.aggregate(total=models.Sum('amount'))['total'] or 0
        fraud_amount = queryset.filter(is_fraud=True).aggregate(total=models.Sum('amount'))['total'] or 0
        
        # Write header
        writer.writerow(['Metric', 'Value'])
        
        # Write data
        writer.writerow(['Total Transactions', total_transactions])
        writer.writerow(['Fraud Transactions', fraud_transactions])
        writer.writerow(['Normal Transactions', normal_transactions])
        writer.writerow(['Fraud Rate (%)', round(fraud_rate, 2)])
        writer.writerow(['Total Amount', float(total_amount)])
        writer.writerow(['Fraud Amount', float(fraud_amount)])
        writer.writerow(['Export Date', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
        
        return response

@require_http_methods(["GET"])
def export_transactions_api(request):
    """API endpoint for exporting transactions"""
    try:
        # Get parameters
        date_from = request.GET.get('date_from')
        date_to = request.GET.get('date_to')
        fraud_only = request.GET.get('fraud_only', 'false').lower() == 'true'
        format_type = request.GET.get('format', 'csv')
        
        # Build query
        queryset = Transaction.objects.all()
        
        if date_from:
            queryset = queryset.filter(timestamp__date__gte=date_from)
        if date_to:
            queryset = queryset.filter(timestamp__date__lte=date_to)
        if fraud_only:
            queryset = queryset.filter(is_fraud=True)
        
        if format_type == 'json':
            # Return JSON response
            data = []
            for transaction in queryset.order_by('-timestamp'):
                data.append({
                    'id': str(transaction.id),
                    'correlation_id': transaction.correlation_id,
                    'amount': float(transaction.amount),
                    'from_account': transaction.from_account,
                    'to_account': transaction.to_account,
                    'transaction_type': transaction.transaction_type,
                    'timestamp': transaction.timestamp.isoformat(),
                    'status': transaction.status,
                    'is_fraud': transaction.is_fraud,
                    'fraud_score': transaction.fraud_score,
                    'created_at': transaction.created_at.isoformat(),
                    'metadata': transaction.metadata
                })
            
            return JsonResponse({
                'status': 'success',
                'count': len(data),
                'data': data
            })
        
        else:
            # Return CSV response
            response = HttpResponse(content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename="transactions_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv"'
            
            writer = csv.writer(response)
            
            # Write header
            writer.writerow([
                'Transaction ID', 'Correlation ID', 'Amount', 'From Account', 'To Account',
                'Transaction Type', 'Timestamp', 'Status', 'Is Fraud', 'Fraud Score',
                'Created At', 'Metadata'
            ])
            
            # Write data
            for transaction in queryset.order_by('-timestamp'):
                writer.writerow([
                    str(transaction.id),
                    transaction.correlation_id,
                    float(transaction.amount),
                    transaction.from_account,
                    transaction.to_account,
                    transaction.transaction_type,
                    transaction.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                    transaction.status,
                    'Yes' if transaction.is_fraud else 'No',
                    round(transaction.fraud_score, 2),
                    transaction.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                    json.dumps(transaction.metadata) if transaction.metadata else ''
                ])
            
            return response
            
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)




from django.contrib import admin
from django.urls import path, include
from app.api.views import receive_transaction
from app.monitoring.metrics import metrics_view
from app.transactions.export_views import CSVExportView, export_transactions_api

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/transactions', receive_transaction, name='receive_transaction'),
    path('metrics', metrics_view, name='metrics'),
    path('export/', CSVExportView.as_view(), name='export_data'),
    path('api/export/transactions', export_transactions_api, name='export_transactions_api'),
]


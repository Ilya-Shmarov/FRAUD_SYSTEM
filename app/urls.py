from django.contrib import admin
from django.urls import path
from app.api.views import receive_transaction
from app.monitoring.metrics import metrics_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/transactions', receive_transaction, name='receive_transaction'),
    path('metrics', metrics_view, name='metrics'),
]


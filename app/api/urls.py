from django.urls import path
from .views_simple import receive_transaction_simple

urlpatterns = [
    path('transactions', receive_transaction_simple, name='receive_transaction'),
]


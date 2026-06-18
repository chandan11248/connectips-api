from django.urls import path
from . import views

urlpatterns = [
    # Root API endpoint
    path('', views.api_root, name='api-root'),
    
    # Process payment
    path('pay/', views.process_payment, name='connectips-pay'),
    
    # Transaction status
    path('status/<uuid:transaction_uuid>/', views.transaction_status, name='connectips-status'),
    
    # List transactions
    path('transactions/', views.transaction_list, name='connectips-transactions'),
    
    # Retry failed payment
    path('retry/<uuid:transaction_uuid>/', views.retry_payment, name='connectips-retry'),
    
    # Transaction summary
    path('summary/', views.transaction_summary, name='connectips-summary'),
]

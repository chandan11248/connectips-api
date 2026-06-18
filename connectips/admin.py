from django.contrib import admin
from .models import ConnectIPSTransaction, ConnectIPSConfig


@admin.register(ConnectIPSTransaction)
class ConnectIPSTransactionAdmin(admin.ModelAdmin):
    list_display = [
        'uuid', 'claim_code', 'insuree_chf_id', 'health_facility_code',
        'amount', 'currency', 'status', 'connectips_status', 'request_timestamp',
    ]
    list_filter = ['status', 'connectips_status', 'currency', 'request_timestamp']
    search_fields = ['uuid', 'claim_code', 'insuree_chf_id', 'health_facility_code']
    readonly_fields = [
        'uuid', 'claim_uuid', 'claim_code', 'health_facility_code', 'health_facility_name',
        'insuree_chf_id', 'insuree_name', 'amount', 'currency', 'connectips_transaction_id',
        'connectips_status', 'connectips_response_code', 'connectips_response_message',
        'connectips_response_raw', 'status', 'error_message', 'retry_count', 'max_retries',
        'request_timestamp', 'response_timestamp', 'last_retry_timestamp', 'audit_user_id',
    ]
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ConnectIPSConfig)
class ConnectIPSConfigAdmin(admin.ModelAdmin):
    list_display = ['api_url', 'merchant_id', 'is_active', 'timeout_seconds']
    list_filter = ['is_active']
    search_fields = ['api_url', 'merchant_id']

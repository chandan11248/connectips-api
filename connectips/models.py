import uuid
from django.db import models


class ConnectIPSTransaction(models.Model):
    """Tracks each payment request to ConnectIPS."""
    
    STATUS_PENDING = 'PENDING'
    STATUS_PROCESSING = 'PROCESSING'
    STATUS_SUCCESS = 'SUCCESS'
    STATUS_FAILED = 'FAILED'
    STATUS_TIMEOUT = 'TIMEOUT'
    STATUS_CANCELLED = 'CANCELLED'
    
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Pending'),
        (STATUS_PROCESSING, 'Processing'),
        (STATUS_SUCCESS, 'Success'),
        (STATUS_FAILED, 'Failed'),
        (STATUS_TIMEOUT, 'Timeout'),
        (STATUS_CANCELLED, 'Cancelled'),
    ]
    
    id = models.AutoField(primary_key=True)
    uuid = models.CharField(max_length=36, default=uuid.uuid4, unique=True, db_index=True)
    
    # Claim reference (stored as UUID since we don't have the Claim model)
    claim_uuid = models.CharField(max_length=36, db_index=True)
    claim_code = models.CharField(max_length=50, db_index=True)
    
    # Health facility
    health_facility_id = models.IntegerField(null=True, blank=True)
    health_facility_code = models.CharField(max_length=50)
    health_facility_name = models.CharField(max_length=255)
    
    # Insuree information
    insuree_id = models.IntegerField(null=True, blank=True)
    insuree_chf_id = models.CharField(max_length=50)
    insuree_name = models.CharField(max_length=255)
    
    # Payment details
    amount = models.DecimalField(max_digits=18, decimal_places=2)
    currency = models.CharField(max_length=3, default='NPR')
    
    # ConnectIPS response
    connectips_transaction_id = models.CharField(max_length=100, null=True, blank=True)
    connectips_status = models.CharField(max_length=50, null=True, blank=True)
    connectips_response_code = models.CharField(max_length=20, null=True, blank=True)
    connectips_response_message = models.TextField(null=True, blank=True)
    connectips_response_raw = models.JSONField(null=True, blank=True)
    
    # Status tracking
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True)
    
    # Error handling
    error_message = models.TextField(null=True, blank=True)
    retry_count = models.IntegerField(default=0)
    max_retries = models.IntegerField(default=3)
    
    # Timestamps
    request_timestamp = models.DateTimeField(auto_now_add=True)
    response_timestamp = models.DateTimeField(null=True, blank=True)
    last_retry_timestamp = models.DateTimeField(null=True, blank=True)
    
    # Audit
    audit_user_id = models.IntegerField(default=0)
    
    class Meta:
        managed = True
        db_table = 'connectips_transaction'
        ordering = ['-request_timestamp']
    
    def __str__(self):
        return f"{self.uuid} - {self.claim_code} - {self.status}"
    
    @property
    def can_retry(self):
        """Check if transaction can be retried."""
        return (
            self.status in [self.STATUS_FAILED, self.STATUS_TIMEOUT] and
            self.retry_count < self.max_retries
        )


class ConnectIPSConfig(models.Model):
    """Stores API configuration for ConnectIPS."""
    
    api_url = models.URLField(max_length=255)
    merchant_id = models.CharField(max_length=100)
    merchant_secret = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    timeout_seconds = models.IntegerField(default=30)
    
    class Meta:
        managed = True
        db_table = 'connectips_config'
    
    def __str__(self):
        return f"{self.merchant_id} - {self.api_url}"
    
    @classmethod
    def get_active_config(cls):
        """Get the active configuration."""
        config = cls.objects.filter(is_active=True).first()
        if not config:
            # Return default configuration
            return cls(
                api_url='https://dummy-connectips.example.com/api/v1',
                merchant_id='DUMMY_MERCHANT_001',
                merchant_secret='dummy_secret_key',
                timeout_seconds=30,
            )
        return config

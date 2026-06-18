import logging
from django.utils import timezone
from .models import ConnectIPSTransaction, ConnectIPSConfig
from .client import ConnectIPSClient

logger = logging.getLogger(__name__)


class ConnectIPSService:
    """
    Service for processing ConnectIPS payments.
    
    Handles the complete lifecycle of payment processing:
    - Creating transaction records
    - Calling ConnectIPS API
    - Processing responses
    - Error handling and retries
    """
    
    def __init__(self, config=None):
        """
        Initialize the ConnectIPS service.
        
        Args:
            config: ConnectIPSConfig instance (optional, uses active config if not provided)
        """
        self.config = config or ConnectIPSConfig.get_active_config()
        self.client = ConnectIPSClient(
            api_url=self.config.api_url,
            merchant_id=self.config.merchant_id,
            merchant_secret=self.config.merchant_secret,
            timeout=self.config.timeout_seconds,
        )
    
    def process_payment(self, payment_data):
        """
        Process payment through ConnectIPS.
        
        Args:
            payment_data (dict): Payment request data with required fields:
                - claim_uuid (str): UUID of the claim
                - claim_code (str): Code of the claim
                - amount (float): Payment amount
                - currency (str): Currency code (default: NPR)
                - insuree_chf_id (str): Insuree CHF ID
                - insuree_name (str): Insuree name
                - health_facility_code (str): Health facility code
                - health_facility_name (str): Health facility name
                - audit_user_id (int): User ID for audit trail (optional)
        
        Returns:
            ConnectIPSTransaction: Transaction record
        """
        # Create transaction record
        transaction_record = self._create_transaction(payment_data)
        
        try:
            # Update status to processing
            transaction_record.status = ConnectIPSTransaction.STATUS_PROCESSING
            transaction_record.save()
            
            # Call ConnectIPS API
            response = self.client.initiate_payment(payment_data)
            
            # Process response
            self._process_response(transaction_record, response)
            
            return transaction_record
            
        except Exception as e:
            logger.error(
                f"ConnectIPS payment failed for claim {payment_data.get('claim_code')}: {str(e)}",
                exc_info=True
            )
            transaction_record.status = ConnectIPSTransaction.STATUS_FAILED
            transaction_record.error_message = str(e)
            transaction_record.save()
            raise
    
    def _create_transaction(self, payment_data):
        """Create initial transaction record."""
        return ConnectIPSTransaction.objects.create(
            claim_uuid=payment_data.get('claim_uuid', ''),
            claim_code=payment_data.get('claim_code', ''),
            health_facility_id=payment_data.get('health_facility_id'),
            health_facility_code=payment_data.get('health_facility_code', ''),
            health_facility_name=payment_data.get('health_facility_name', ''),
            insuree_id=payment_data.get('insuree_id'),
            insuree_chf_id=payment_data.get('insuree_chf_id', ''),
            insuree_name=payment_data.get('insuree_name', ''),
            amount=payment_data.get('amount', 0),
            currency=payment_data.get('currency', 'NPR'),
            status=ConnectIPSTransaction.STATUS_PENDING,
            audit_user_id=payment_data.get('audit_user_id', 0),
        )
    
    def _process_response(self, transaction_record, response):
        """Process ConnectIPS API response."""
        transaction_record.connectips_transaction_id = response.get('transaction_id')
        transaction_record.connectips_status = response.get('status')
        transaction_record.connectips_response_code = response.get('response_code')
        transaction_record.connectips_response_message = response.get('response_message')
        transaction_record.connectips_response_raw = response
        transaction_record.response_timestamp = timezone.now()
        
        if response.get('success'):
            transaction_record.status = ConnectIPSTransaction.STATUS_SUCCESS
        else:
            status = response.get('status', 'FAILED')
            if status == 'TIMEOUT':
                transaction_record.status = ConnectIPSTransaction.STATUS_TIMEOUT
            else:
                transaction_record.status = ConnectIPSTransaction.STATUS_FAILED
            transaction_record.error_message = response.get('response_message')
        
        transaction_record.save()
    
    def retry_payment(self, transaction_record):
        """
        Retry a failed payment.
        
        Args:
            transaction_record: Failed ConnectIPSTransaction record
            
        Returns:
            ConnectIPSTransaction: Updated transaction record
        """
        if not transaction_record.can_retry:
            raise ValueError(
                f"Transaction {transaction_record.uuid} cannot be retried. "
                f"Status: {transaction_record.status}, "
                f"Retry count: {transaction_record.retry_count}/{transaction_record.max_retries}"
            )
        
        # Update retry information
        transaction_record.retry_count += 1
        transaction_record.last_retry_timestamp = timezone.now()
        transaction_record.status = ConnectIPSTransaction.STATUS_PROCESSING
        transaction_record.save()
        
        try:
            # Prepare payment data for retry
            payment_data = {
                'claim_uuid': transaction_record.claim_uuid,
                'claim_code': transaction_record.claim_code,
                'amount': float(transaction_record.amount),
                'currency': transaction_record.currency,
                'insuree_chf_id': transaction_record.insuree_chf_id,
                'insuree_name': transaction_record.insuree_name,
                'health_facility_code': transaction_record.health_facility_code,
                'health_facility_name': transaction_record.health_facility_name,
            }
            
            # Call ConnectIPS API
            response = self.client.initiate_payment(payment_data)
            
            # Process response
            self._process_response(transaction_record, response)
            
            return transaction_record
            
        except Exception as e:
            logger.error(
                f"ConnectIPS payment retry failed for transaction {transaction_record.uuid}: {str(e)}",
                exc_info=True
            )
            transaction_record.status = ConnectIPSTransaction.STATUS_FAILED
            transaction_record.error_message = str(e)
            transaction_record.save()
            raise
    
    def get_transaction_summary(self, start_date=None, end_date=None):
        """
        Get summary of transactions for a date range.
        
        Args:
            start_date: Start date filter
            end_date: End date filter
            
        Returns:
            dict: Transaction summary
        """
        from django.db.models import Sum
        
        queryset = ConnectIPSTransaction.objects.all()
        
        if start_date:
            queryset = queryset.filter(request_timestamp__gte=start_date)
        if end_date:
            queryset = queryset.filter(request_timestamp__lte=end_date)
        
        total = queryset.count()
        successful = queryset.filter(status=ConnectIPSTransaction.STATUS_SUCCESS).count()
        failed = queryset.filter(
            status__in=[
                ConnectIPSTransaction.STATUS_FAILED,
                ConnectIPSTransaction.STATUS_TIMEOUT,
            ]
        ).count()
        pending = queryset.filter(
            status__in=[
                ConnectIPSTransaction.STATUS_PENDING,
                ConnectIPSTransaction.STATUS_PROCESSING,
            ]
        ).count()
        
        total_amount = queryset.filter(
            status=ConnectIPSTransaction.STATUS_SUCCESS
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0
        
        return {
            'total_transactions': total,
            'successful': successful,
            'failed': failed,
            'pending': pending,
            'success_rate': (successful / total * 100) if total > 0 else 0,
            'total_amount': float(total_amount),
        }

import json
import uuid
import random
import time
from datetime import datetime
from decimal import Decimal


class ConnectIPSClient:
    """
    Dummy ConnectIPS API client for testing.
    
    This is a simulated client that mimics the ConnectIPS payment gateway.
    In production, you would replace this with actual API calls to ConnectIPS.
    """
    
    # Dummy API response codes
    RESPONSE_CODES = {
        '00': 'Success',
        '01': 'Insufficient funds',
        '02': 'Invalid account',
        '03': 'Transaction limit exceeded',
        '04': 'Network error',
        '05': 'Timeout',
        '99': 'Unknown error',
    }
    
    def __init__(self, api_url=None, merchant_id=None, merchant_secret=None, timeout=30):
        self.api_url = api_url or 'https://dummy-connectips.example.com/api/v1'
        self.merchant_id = merchant_id or 'DUMMY_MERCHANT_001'
        self.merchant_secret = merchant_secret or 'dummy_secret_key'
        self.timeout = timeout
    
    def initiate_payment(self, transaction_data):
        """
        Initiate payment with ConnectIPS.
        
        Args:
            transaction_data (dict): Payment request data
            
        Returns:
            dict: Response from ConnectIPS API
        """
        # Simulate API call delay
        time.sleep(0.5)  # Simulate network delay
        
        # Generate dummy response
        return self._generate_dummy_response(transaction_data)
    
    def _generate_dummy_response(self, transaction_data):
        """
        Generate dummy response for testing.
        
        Simulates various response scenarios based on amount and claim code.
        """
        transaction_id = f"CIPS-{uuid.uuid4().hex[:12].upper()}"
        amount = float(transaction_data.get('amount', 0))
        claim_code = transaction_data.get('claim_code', '')
        
        # Simulate different response scenarios based on amount
        if amount <= 0:
            response_code = '01'
            status = 'FAILED'
            success = False
        elif amount > 1000000:
            response_code = '03'
            status = 'FAILED'
            success = False
        elif claim_code.startswith('FAIL'):
            # Allow testing specific failure scenarios
            response_code = random.choice(['01', '02', '04', '99'])
            status = 'FAILED'
            success = False
        elif claim_code.startswith('TIMEOUT'):
            response_code = '05'
            status = 'TIMEOUT'
            success = False
        elif random.random() < 0.1:  # 10% failure rate for testing
            response_code = random.choice(['01', '02', '04', '99'])
            status = 'FAILED'
            success = False
        else:
            response_code = '00'
            status = 'SUCCESS'
            success = True
        
        return {
            'success': success,
            'transaction_id': transaction_id,
            'status': status,
            'response_code': response_code,
            'response_message': self.RESPONSE_CODES.get(response_code, 'Unknown'),
            'amount': amount,
            'currency': transaction_data.get('currency', 'NPR'),
            'timestamp': datetime.now().isoformat(),
            'merchant_id': self.merchant_id,
            'claim_code': transaction_data.get('claim_code'),
            'insuree_chf_id': transaction_data.get('insuree_chf_id'),
            'health_facility_code': transaction_data.get('health_facility_code'),
            'metadata': {
                'claim_uuid': transaction_data.get('claim_uuid'),
                'insuree_name': transaction_data.get('insuree_name'),
                'health_facility_name': transaction_data.get('health_facility_name'),
            }
        }
    
    def check_transaction_status(self, transaction_id):
        """
        Check status of a previous transaction.
        
        Args:
            transaction_id (str): ConnectIPS transaction ID
            
        Returns:
            dict: Transaction status
        """
        # Simulate API call
        time.sleep(0.2)
        
        # Dummy implementation - always returns success
        return {
            'transaction_id': transaction_id,
            'status': 'SUCCESS',
            'response_code': '00',
            'response_message': 'Transaction completed successfully',
            'timestamp': datetime.now().isoformat(),
        }
    
    def refund_transaction(self, transaction_id, amount, reason=None):
        """
        Initiate a refund for a previous transaction.
        
        Args:
            transaction_id (str): Original ConnectIPS transaction ID
            amount (float): Amount to refund
            reason (str): Reason for refund
            
        Returns:
            dict: Refund response
        """
        # Simulate API call
        time.sleep(0.3)
        
        refund_id = f"REF-{uuid.uuid4().hex[:12].upper()}"
        
        return {
            'success': True,
            'refund_id': refund_id,
            'original_transaction_id': transaction_id,
            'amount': amount,
            'status': 'REFUNDED',
            'response_code': '00',
            'response_message': 'Refund processed successfully',
            'timestamp': datetime.now().isoformat(),
            'reason': reason,
        }
    
    def validate_merchant(self):
        """
        Validate merchant credentials with ConnectIPS.
        
        Returns:
            dict: Validation result
        """
        # Simulate API call
        time.sleep(0.2)
        
        return {
            'valid': True,
            'merchant_id': self.merchant_id,
            'merchant_name': 'Dummy Merchant',
            'status': 'ACTIVE',
            'timestamp': datetime.now().isoformat(),
        }

import logging
from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import ConnectIPSTransaction
from .services import ConnectIPSService

logger = logging.getLogger(__name__)


def api_root(request):
    """API root endpoint with available endpoints."""
    return JsonResponse({
        'name': 'ConnectIPS Payment Gateway API',
        'version': '1.0.0',
        'status': 'running',
        'endpoints': {
            'process_payment': 'POST /api/connectips/pay/',
            'transaction_status': 'GET /api/connectips/status/<uuid>/',
            'transaction_list': 'GET /api/connectips/transactions/',
            'retry_payment': 'POST /api/connectips/retry/<uuid>/',
            'transaction_summary': 'GET /api/connectips/summary/',
        },
    })


@api_view(['POST'])
def process_payment(request):
    """
    Process a payment through ConnectIPS.
    
    Required fields in request body:
        - claim_uuid (str): UUID of the claim
        - claim_code (str): Code of the claim
        - amount (float): Payment amount
        - insuree_chf_id (str): Insuree CHF ID
        - insuree_name (str): Insuree name
        - health_facility_code (str): Health facility code
        - health_facility_name (str): Health facility name
    
    Optional fields:
        - currency (str): Currency code (default: NPR)
        - health_facility_id (int): Health facility ID
        - insuree_id (int): Insuree ID
        - audit_user_id (int): User ID for audit trail
    """
    data = request.data
    
    # Validate required fields
    required_fields = [
        'claim_uuid', 'claim_code', 'amount',
        'insuree_chf_id', 'insuree_name',
        'health_facility_code', 'health_facility_name'
    ]
    
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return Response(
            {
                'error': 'Missing required fields',
                'missing_fields': missing_fields,
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Validate amount
    try:
        amount = float(data['amount'])
        if amount <= 0:
            return Response(
                {'error': 'Amount must be greater than 0'},
                status=status.HTTP_400_BAD_REQUEST
            )
    except (ValueError, TypeError):
        return Response(
            {'error': 'Invalid amount value'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        service = ConnectIPSService()
        transaction_record = service.process_payment(data)
        
        return Response({
            'success': True,
            'transaction_id': str(transaction_record.uuid),
            'claim_code': transaction_record.claim_code,
            'status': transaction_record.status,
            'connectips_transaction_id': transaction_record.connectips_transaction_id,
            'amount': str(transaction_record.amount),
            'currency': transaction_record.currency,
            'response_message': transaction_record.connectips_response_message,
            'message': 'Payment processed successfully',
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Payment processing failed: {str(e)}", exc_info=True)
        return Response(
            {
                'error': 'Payment processing failed',
                'details': str(e),
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def transaction_status(request, transaction_uuid):
    """
    Get status of a ConnectIPS transaction.
    
    Returns detailed information about a specific transaction.
    """
    try:
        transaction_record = ConnectIPSTransaction.objects.get(uuid=transaction_uuid)
        
        return Response({
            'transaction_id': str(transaction_record.uuid),
            'claim_code': transaction_record.claim_code,
            'claim_uuid': str(transaction_record.claim_uuid),
            'insuree_chf_id': transaction_record.insuree_chf_id,
            'insuree_name': transaction_record.insuree_name,
            'health_facility_code': transaction_record.health_facility_code,
            'health_facility_name': transaction_record.health_facility_name,
            'amount': str(transaction_record.amount),
            'currency': transaction_record.currency,
            'status': transaction_record.status,
            'connectips_transaction_id': transaction_record.connectips_transaction_id,
            'connectips_status': transaction_record.connectips_status,
            'connectips_response_code': transaction_record.connectips_response_code,
            'connectips_response_message': transaction_record.connectips_response_message,
            'error_message': transaction_record.error_message,
            'retry_count': transaction_record.retry_count,
            'max_retries': transaction_record.max_retries,
            'can_retry': transaction_record.can_retry,
            'request_timestamp': transaction_record.request_timestamp,
            'response_timestamp': transaction_record.response_timestamp,
            'last_retry_timestamp': transaction_record.last_retry_timestamp,
        })
        
    except ConnectIPSTransaction.DoesNotExist:
        return Response(
            {'error': 'Transaction not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
def transaction_list(request):
    """
    List all ConnectIPS transactions.
    
    Query parameters:
        - status (str): Filter by status (PENDING, PROCESSING, SUCCESS, FAILED, TIMEOUT)
        - claim_code (str): Filter by claim code (partial match)
        - limit (int): Maximum number of results (default: 100)
    """
    status_filter = request.GET.get('status', None)
    claim_code = request.GET.get('claim_code', None)
    limit = int(request.GET.get('limit', 100))
    
    queryset = ConnectIPSTransaction.objects.all().order_by('-request_timestamp')
    
    if status_filter:
        queryset = queryset.filter(status=status_filter.upper())
    if claim_code:
        queryset = queryset.filter(claim_code__icontains=claim_code)
    
    transactions = queryset[:limit]
    
    return Response([{
        'transaction_id': str(t.uuid),
        'claim_code': t.claim_code,
        'claim_uuid': str(t.claim_uuid),
        'insuree_chf_id': t.insuree_chf_id,
        'health_facility_code': t.health_facility_code,
        'amount': str(t.amount),
        'currency': t.currency,
        'status': t.status,
        'connectips_status': t.connectips_status,
        'connectips_response_code': t.connectips_response_code,
        'request_timestamp': t.request_timestamp,
        'response_timestamp': t.response_timestamp,
    } for t in transactions])


@api_view(['POST'])
def retry_payment(request, transaction_uuid):
    """
    Retry a failed ConnectIPS payment.
    
    Only failed or timed out transactions can be retried.
    """
    try:
        transaction_record = ConnectIPSTransaction.objects.get(uuid=transaction_uuid)
    except ConnectIPSTransaction.DoesNotExist:
        return Response(
            {'error': 'Transaction not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    if not transaction_record.can_retry:
        return Response(
            {
                'error': 'Transaction cannot be retried',
                'status': transaction_record.status,
                'retry_count': transaction_record.retry_count,
                'max_retries': transaction_record.max_retries,
            },
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        service = ConnectIPSService()
        transaction_record = service.retry_payment(transaction_record)
        
        return Response({
            'success': True,
            'transaction_id': str(transaction_record.uuid),
            'claim_code': transaction_record.claim_code,
            'status': transaction_record.status,
            'retry_count': transaction_record.retry_count,
            'connectips_transaction_id': transaction_record.connectips_transaction_id,
            'message': 'Payment retry processed successfully',
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(
            f"Failed to retry payment for transaction {transaction_record.uuid}: {str(e)}",
            exc_info=True
        )
        return Response(
            {
                'error': 'Payment retry failed',
                'transaction_id': str(transaction_record.uuid),
                'details': str(e),
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def transaction_summary(request):
    """
    Get summary of ConnectIPS transactions.
    
    Query parameters:
        - start_date (str): Start date filter (YYYY-MM-DD)
        - end_date (str): End date filter (YYYY-MM-DD)
    """
    from datetime import datetime
    
    start_date = request.GET.get('start_date', None)
    end_date = request.GET.get('end_date', None)
    
    try:
        if start_date:
            start_date = datetime.strptime(start_date, '%Y-%m-%d')
        if end_date:
            end_date = datetime.strptime(end_date, '%Y-%m-%d')
    except ValueError:
        return Response(
            {'error': 'Invalid date format. Use YYYY-MM-DD'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        service = ConnectIPSService()
        summary = service.get_transaction_summary(start_date, end_date)
        
        return Response({
            'success': True,
            'summary': summary,
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Failed to get transaction summary: {str(e)}", exc_info=True)
        return Response(
            {
                'error': 'Failed to get transaction summary',
                'details': str(e),
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

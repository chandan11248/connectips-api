from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse


def api_root(request):
    """API root endpoint with available endpoints."""
    return JsonResponse({
        'name': 'ConnectIPS Payment Gateway API',
        'version': '1.0.0',
        'endpoints': {
            'trigger_payment': '/api/connectips/trigger/<claim_uuid>/',
            'transaction_status': '/api/connectips/status/<transaction_uuid>/',
            'transaction_list': '/api/connectips/transactions/',
            'retry_payment': '/api/connectips/retry/<transaction_uuid>/',
            'transaction_summary': '/api/connectips/summary/',
        },
        'documentation': 'https://github.com/openimis/openimis-be-connectips_py',
    })


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('connectips.urls')),
    path('', api_root, name='api-root'),
]

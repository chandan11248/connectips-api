# ConnectIPS Payment Gateway API

A standalone Django REST API for processing payments through the ConnectIPS payment gateway.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/connectips/pay/` | Process a payment |
| `GET` | `/api/connectips/status/<uuid>/` | Get transaction status |
| `GET` | `/api/connectips/transactions/` | List all transactions |
| `POST` | `/api/connectips/retry/<uuid>/` | Retry a failed payment |
| `GET` | `/api/connectips/summary/` | Get transaction summary |

## Quick Start (Local Development)

### Option 1: Using pip

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Run migrations
python manage.py migrate

# Create superuser (optional)
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

### Option 2: Using Docker

```bash
# Copy environment file
cp .env.example .env

# Build and run
docker-compose up --build
```

## Deployment to Railway

### Step 1: Create a Railway Account
1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub

### Step 2: Create a New Project
1. Click "New Project"
2. Select "Deploy from GitHub repo"
3. Connect your GitHub account
4. Select this repository

### Step 3: Add PostgreSQL Database
1. Click "New" → "Database" → "PostgreSQL"
2. Railway will automatically set the `DATABASE_URL` environment variable

### Step 4: Set Environment Variables
Go to your service's "Variables" tab and add:

```
SECRET_KEY=your-random-secret-key-here
DEBUG=False
ALLOWED_HOSTS=*.railway.app
CORS_ALLOW_ALL_ORIGINS=True
```

### Step 5: Deploy
Railway will automatically deploy your app. You'll get a URL like:
`https://your-app-name.up.railway.app`

---

## Deployment to Render

### Step 1: Create a Render Account
1. Go to [render.com](https://render.com)
2. Sign up with GitHub

### Step 2: Create a New Web Service
1. Click "New" → "Web Service"
2. Connect your GitHub repository
3. Configure:
   - **Name**: `connectips-api`
   - **Runtime**: `Python`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn connectips_api.wsgi:application`

### Step 3: Add PostgreSQL Database
1. Click "New" → "PostgreSQL"
2. Create a database
3. Copy the "Internal Database URL"

### Step 4: Set Environment Variables
In your web service's "Environment" tab, add:

```
SECRET_KEY=your-random-secret-key-here
DEBUG=False
ALLOWED_HOSTS=*.onrender.com
DATABASE_URL=<your-postgresql-internal-url>
CORS_ALLOW_ALL_ORIGINS=True
```

### Step 5: Deploy
Click "Manual Deploy" → "Deploy latest commit"

Your API will be available at:
`https://connectips-api.onrender.com`

---

## API Usage Examples

### Process a Payment

```bash
curl -X POST https://your-api-url.com/api/connectips/pay/ \
  -H "Content-Type: application/json" \
  -d '{
    "claim_uuid": "123e4567-e89b-12d3-a456-426614174000",
    "claim_code": "CLM-2024-001",
    "amount": 15000.00,
    "currency": "NPR",
    "insuree_chf_id": "CHFID001",
    "insuree_name": "John Doe",
    "health_facility_code": "HF001",
    "health_facility_name": "City Hospital"
  }'
```

**Response:**
```json
{
  "success": true,
  "transaction_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "claim_code": "CLM-2024-001",
  "status": "SUCCESS",
  "connectips_transaction_id": "CIPS-A1B2C3D4E5F6",
  "amount": "15000.00",
  "currency": "NPR",
  "response_message": "Success",
  "message": "Payment processed successfully"
}
```

### Check Transaction Status

```bash
curl https://your-api-url.com/api/connectips/status/<transaction-uuid>/
```

### List Transactions

```bash
curl https://your-api-url.com/api/connectips/transactions/
curl https://your-api-url.com/api/connectips/transactions/?status=SUCCESS&limit=10
```

### Retry Failed Payment

```bash
curl -X POST https://your-api-url.com/api/connectips/retry/<transaction-uuid>/
```

### Get Summary

```bash
curl https://your-api-url.com/api/connectips/summary/
curl https://your-api-url.com/api/connectips/summary/?start_date=2024-01-01&end_date=2024-12-31
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | Required |
| `DEBUG` | Enable debug mode | `False` |
| `ALLOWED_HOSTS` | Comma-separated allowed hosts | `*` |
| `DATABASE_URL` | Database connection string | `sqlite:///db.sqlite3` |
| `CORS_ALLOW_ALL_ORIGINS` | Allow all CORS origins | `True` |
| `CONNECTIPS_API_URL` | ConnectIPS API endpoint | `https://dummy-connectips.example.com/api/v1` |
| `CONNECTIPS_MERCHANT_ID` | Merchant ID | `DUMMY_MERCHANT_001` |
| `CONNECTIPS_MERCHANT_SECRET` | Merchant secret | `dummy_secret_key` |
| `CONNECTIPS_TIMEOUT` | API timeout in seconds | `30` |
| `CONNECTIPS_MAX_RETRIES` | Max retry attempts | `3` |

## Testing the Dummy API

The dummy API simulates various scenarios:

- **Success**: Normal payment amounts (90% success rate)
- **Failure**: Claims starting with "FAIL" will always fail
- **Timeout**: Claims starting with "TIMEOUT" will timeout
- **Insufficient funds**: Amounts <= 0
- **Limit exceeded**: Amounts > 1,000,000

## Admin Panel

Access the Django admin at `https://your-api-url.com/admin/`

Create a superuser:
```bash
python manage.py createsuperuser
```

## License

GNU AGPL v3

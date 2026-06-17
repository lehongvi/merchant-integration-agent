# Merchant Integration API Documentation

## Base URL

- **Sandbox**: `https://api-sandbox.merchant.com/v1`
- **Production**: `https://api.merchant.com/v1`

## Authentication

Include your API key in the request header:

```http
Authorization: Bearer YOUR_API_KEY
Content-Type: application/json
```

## Endpoints

### Payments

#### Create Payment
```
POST /payments
```

Request:
```json
{
  "amount": 100.00,
  "currency": "USD",
  "customerId": "cust_123",
  "paymentMethod": "card",
  "metadata": {
    "orderId": "ORD456"
  }
}
```

#### Get Payment Status
```
GET /payments/{transactionId}
```

#### Refund
```
POST /refunds
```

### Customers

#### Create Customer
```
POST /customers
```

#### Get Customer
```
GET /customers/{customerId}
```

### Webhooks

#### Webhook Events
- `payment.created` - Payment initiated
- `payment.completed` - Payment successful
- `payment.failed` - Payment failed
- `payment.refunded` - Refund processed
- `customer.created` - New customer added

## Error Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Invalid request |
| 401 | Authentication failed |
| 403 | Forbidden |
| 404 | Resource not found |
| 429 | Rate limited |
| 500 | Server error |

## Rate Limits

- **Standard**: 1000 requests/minute
- **High volume**: 10000 requests/minute

Contact support for higher limits.

# Merchant Onboarding Guide

## Overview

This guide walks you through the complete merchant onboarding process to start accepting payments.

## Prerequisites

Before starting, ensure you have:
- [ ] Business registration (LLC, Corporation, etc.)
- [ ] Tax ID (EIN for US businesses)
- [ ] Bank account in business name
- [ ] Government-issued ID for principals
- [ ] Website with privacy policy and terms

## Step 1: Create Account

1. Visit the merchant portal
2. Click "Sign Up" 
3. Enter business email and create password
4. Verify email address

## Step 2: Complete Business Information

Fill in your business details:
- Business legal name
- Business type (LLC, Corporation, Sole Prop, etc.)
- Business address
- Phone number
- Website URL
- Industry category

## Step 3: Submit Verification Documents

Required documents:
- Business registration certificate
- Tax ID letter
- Bank statement or voided check
- ID for all beneficial owners (>25% ownership)

**Processing time**: 2-5 business days

## Step 4: Configure Account Settings

1. Set up your payout schedule (daily/weekly)
2. Configure timezone for reporting
3. Add team members with roles
4. Enable two-factor authentication

## Step 5: Get API Credentials

1. Navigate to Settings → API Keys
2. Generate sandbox credentials (for testing)
3. Generate production credentials (after approval)
4. Securely store your secrets

## Step 6: Set Up Webhooks

1. Go to Settings → Webhooks
2. Add your endpoint URL
3. Subscribe to relevant events:
   - `payment.completed`
   - `payment.failed`
   - `refund.processed`
4. Test webhook delivery

## Step 7: Test Integration

Use sandbox environment:
```javascript
const client = new MerchantClient({
  clientId: 'sandbox_xxx',
  clientSecret: 'sandbox_xxx',
  environment: 'sandbox'
});
```

Test with card: `4111111111111111`

## Step 8: Go Live

Once testing is complete:
1. Request production access
2. Update credentials to production keys
3. Monitor transactions in dashboard
4. Set up alerts for failed payments

## Support

- Email: support@merchant.com
- Phone: 1-800-MERCHANT
- Docs: docs.merchant.com

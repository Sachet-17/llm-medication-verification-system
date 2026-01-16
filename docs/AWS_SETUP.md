# AWS Setup Guide

This guide will help you set up AWS services (Textract and Transcribe) for the medication verification system.

## Prerequisites

- AWS Account (free tier available)
- Credit card (won't be charged unless you exceed free tier limits)

## Step 1: Create AWS Account

1. Go to https://aws.amazon.com
2. Click "Create an AWS Account"
3. Follow the sign-up process
4. Verify your email and phone number

## Step 2: Create IAM User

1. Log in to AWS Console
2. Navigate to **IAM** (Identity and Access Management)
3. Click **Users** → **Create user**
4. Enter username: `medication-verification-user`
5. Click **Next**

## Step 3: Attach Policies

1. Select **Attach policies directly**
2. Search and attach:
   - `AmazonTextractFullAccess`
   - `AmazonTranscribeFullAccess`
3. Click **Next** → **Create user**

## Step 4: Create Access Keys

1. Click on the created user
2. Go to **Security credentials** tab
3. Click **Create access key**
4. Select **Application running outside AWS**
5. Click **Next** → **Create access key**
6. **IMPORTANT**: Copy and save:
   - Access Key ID
   - Secret Access Key
   - (You won't be able to see the secret key again!)

## Step 5: Configure in Project

Add the credentials to your `.env` file:

```env
AWS_ACCESS_KEY_ID=your_access_key_id_here
AWS_SECRET_ACCESS_KEY=your_secret_access_key_here
AWS_REGION=us-east-1
```

## Free Tier Limits

### AWS Textract
- **First 3 months**: 1,000 pages/month free
- **After**: ~$1.50 per 1,000 pages

### AWS Transcribe
- **Ongoing**: 60 minutes/month free
- **After**: ~$0.024 per minute

## Cost Estimation for Demo

For a typical demo with:
- 10-20 document uploads
- 5-10 audio transcriptions

**Estimated cost: $0** (well within free tier)

## Security Best Practices

1. **Never commit credentials** to git
2. Use IAM roles when deploying to AWS
3. Rotate access keys regularly
4. Use least privilege principle (only grant necessary permissions)

## Troubleshooting

### "Access Denied" Error
- Check that policies are attached correctly
- Verify access key ID and secret key
- Ensure region matches your configuration

### "Invalid Credentials" Error
- Verify credentials are copied correctly (no extra spaces)
- Check that access key is active
- Ensure user has required permissions

## Additional Resources

- [AWS Textract Documentation](https://docs.aws.amazon.com/textract/)
- [AWS Transcribe Documentation](https://docs.aws.amazon.com/transcribe/)
- [AWS Free Tier](https://aws.amazon.com/free/)


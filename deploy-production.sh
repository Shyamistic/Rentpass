#!/bin/bash

# RentPass Production Deployment Script

echo "🚀 RentPass Production Deployment"
echo "=================================="

# Step 1: Backend Deployment to Render
echo "📦 Deploying Backend to Render..."
echo "1. Go to render.com"
echo "2. Connect GitHub repository"
echo "3. Create Web Service from 'backend' folder"
echo "4. Set environment variables from .env.production"
echo "5. Deploy"

# Step 2: Frontend Deployment to Vercel
echo "🌐 Deploying Frontend to Vercel..."
echo "1. Go to vercel.com"
echo "2. Connect GitHub repository"
echo "3. Deploy from 'frontend' folder"
echo "4. Set custom domain: rentpass.ae"

# Step 3: Database Setup
echo "🗄️  Setting up Production Database..."
echo "1. Create PostgreSQL database on Render"
echo "2. Run migrations"
echo "3. Set DATABASE_URL in environment"

# Step 4: AWS S3 Setup
echo "☁️  Configuring AWS S3..."
echo "1. Create S3 bucket: rentpass-documents-prod"
echo "2. Set CORS policy"
echo "3. Create IAM user with S3 permissions"
echo "4. Set AWS credentials in environment"

# Step 5: Domain Configuration
echo "🌍 Configuring Domain..."
echo "1. Point rentpass.ae to Vercel"
echo "2. Point api.rentpass.ae to Render"
echo "3. Configure SSL certificates"

# Step 6: Monitoring Setup
echo "📊 Setting up Monitoring..."
echo "1. Create Sentry account"
echo "2. Set SENTRY_DSN in environment"
echo "3. Configure error tracking"

echo ""
echo "✅ Deployment checklist complete!"
echo "🔗 Frontend: https://rentpass.ae"
echo "🔗 Backend: https://api.rentpass.ae"
echo "📚 API Docs: https://api.rentpass.ae/docs"

# Production URLs
echo ""
echo "📋 Production URLs:"
echo "Frontend: https://rentpass.ae"
echo "Backend API: https://api.rentpass.ae"
echo "Health Check: https://api.rentpass.ae/api/health"
echo "Analytics: https://rentpass.ae/analytics"

echo ""
echo "💰 Estimated Monthly Costs:"
echo "- Render (Backend): $7/month"
echo "- Render (Database): $7/month"
echo "- AWS S3: $5/month"
echo "- Vercel (Frontend): Free"
echo "- Domain: $10/year"
echo "- Total: ~$20/month"

echo ""
echo "🎯 Next Steps:"
echo "1. Test all functionality in production"
echo "2. Set up payment processing (Stripe)"
echo "3. Configure email service (SendGrid)"
echo "4. Add monitoring and analytics"
echo "5. Launch marketing campaign"
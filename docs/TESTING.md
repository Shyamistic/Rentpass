# RENTAL PASSPORT - Testing Guide

## 🧪 Testing Checklist for Create Apps Championship 2025

### Pre-Testing Setup

1. **Environment Variables**
   ```bash
   # Copy and configure environment
   cp backend/.env.example backend/.env
   
   # Update with your values:
   DATABASE_URL=postgresql://user:pass@localhost/rental_passport
   JWT_SECRET_KEY=your-super-secret-key-min-32-chars
   AWS_ACCESS_KEY_ID=your-aws-key
   AWS_SECRET_ACCESS_KEY=your-aws-secret
   ```

2. **Database Setup**
   ```bash
   # Install PostgreSQL locally or use cloud service
   createdb rental_passport
   ```

3. **Install Dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

### 🚀 Local Testing

#### 1. Start Backend Server
```bash
cd backend
python main.py
```
✅ **Expected**: Server starts on http://localhost:8000
✅ **Check**: Visit http://localhost:8000/api/docs for API documentation

#### 2. Test Health Endpoint
```bash
curl http://localhost:8000/api/health
```
✅ **Expected**: JSON response with status "healthy"

#### 3. Test Frontend
```bash
# Serve frontend (use any static server)
cd frontend
python -m http.server 3000
```
✅ **Expected**: Frontend loads on http://localhost:3000

### 📱 User Journey Testing

#### Tenant Registration Flow
1. **Open Frontend** → Click "I'm a Tenant"
2. **Fill Registration Form**:
   - Name: John Doe
   - Email: john@example.com
   - Phone: +971501234567
   - Income: 15000
   - ID Type: Emirates ID
   - ID Number: 784-1234-1234567-1

3. **Submit Form**
   ✅ **Expected**: Success message + redirect to dashboard
   ✅ **Check**: Token stored in localStorage

#### Document Upload Flow
1. **Access Tenant Dashboard**
2. **Upload Documents**:
   - Employment Letter (PDF/Image)
   - Bank Statement (PDF/Image)
   - ID Document (PDF/Image)

3. **Verify Documents**
   ✅ **Expected**: Each document shows "Verified" status
   ✅ **Check**: Verification score increases

#### Landlord Search Flow
1. **Open Frontend** → Click "I'm a Landlord"
2. **Search Tenant**: Enter john@example.com
3. **View Risk Assessment**
   ✅ **Expected**: Risk score 0-10 displayed
   ✅ **Check**: Employment, Income, Document scores shown

### 🔧 API Testing

#### Test Tenant Registration
```bash
curl -X POST http://localhost:8000/api/tenants/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "phone": "+971501234567",
    "name": "Test User",
    "nationality": "UAE",
    "monthly_income": 12000,
    "id_number": "784-1234-1234567-1",
    "id_type": "emirates_id"
  }'
```

#### Test Landlord Search
```bash
curl -X POST http://localhost:8000/api/landlords/search \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_email": "test@example.com"
  }'
```

### 🌐 Production Testing

#### 1. Deploy Backend to Render
1. **Connect GitHub** to Render
2. **Create Web Service** from backend folder
3. **Set Environment Variables**
4. **Deploy**

✅ **Check**: https://your-app.onrender.com/api/health

#### 2. Deploy Frontend to Vercel
1. **Connect GitHub** to Vercel
2. **Deploy** from frontend folder
3. **Configure** custom domain (optional)

✅ **Check**: Frontend loads and connects to API

### 📊 Performance Testing

#### Load Testing
```bash
# Install Apache Bench
apt-get install apache2-utils

# Test API endpoints
ab -n 100 -c 10 http://localhost:8000/api/health
ab -n 50 -c 5 -p tenant.json -T application/json http://localhost:8000/api/tenants/register
```

#### Expected Performance
- ✅ Health endpoint: < 50ms response time
- ✅ Registration: < 500ms response time
- ✅ Document upload: < 2s response time
- ✅ Risk assessment: < 200ms response time

### 🔒 Security Testing

#### 1. JWT Token Validation
```bash
# Test with invalid token
curl -H "Authorization: Bearer invalid-token" \
  http://localhost:8000/api/tenants/profile
```
✅ **Expected**: 401 Unauthorized

#### 2. Input Validation
```bash
# Test with invalid email
curl -X POST http://localhost:8000/api/tenants/register \
  -H "Content-Type: application/json" \
  -d '{"email": "invalid-email"}'
```
✅ **Expected**: 422 Validation Error

#### 3. File Upload Security
- ✅ Test file size limits (>10MB should fail)
- ✅ Test invalid file types (should fail)
- ✅ Test malicious files (should be blocked)

### 📱 Mobile Testing

#### Responsive Design
1. **Test on Mobile Browsers**
   - Chrome Mobile
   - Safari Mobile
   - Samsung Internet

2. **Check Functionality**
   - ✅ Forms work on mobile
   - ✅ File upload works
   - ✅ Modals display correctly

### 🎯 Championship Demo Scenarios

#### Scenario 1: New Tenant Onboarding
1. **Tenant registers** with complete profile
2. **Uploads all documents** (employment, bank, ID)
3. **Gets verification score** of 8.5/10
4. **Generates share link** for landlords

#### Scenario 2: Landlord Verification
1. **Landlord searches** for tenant by email
2. **Views risk assessment** with detailed breakdown
3. **Pays AED 10** for full verification report
4. **Downloads PDF report** (future feature)

#### Scenario 3: High-Volume Testing
1. **Register 100 tenants** via API
2. **Process 500 verifications** simultaneously
3. **Monitor performance** and error rates

### 🐛 Common Issues & Solutions

#### Database Connection Issues
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Reset database
dropdb rental_passport
createdb rental_passport
```

#### CORS Issues
- ✅ Verify CORS origins in config.py
- ✅ Check frontend API URL matches backend

#### File Upload Issues
- ✅ Verify AWS S3 credentials
- ✅ Check bucket permissions
- ✅ Test with smaller files first

### 📈 Success Metrics

#### Technical Metrics
- ✅ 99.9% API uptime
- ✅ < 500ms average response time
- ✅ Zero security vulnerabilities
- ✅ 100% test coverage for critical paths

#### Business Metrics
- ✅ Tenant registration completion rate > 80%
- ✅ Document verification accuracy > 95%
- ✅ Landlord satisfaction score > 4.5/5
- ✅ Payment success rate > 99%

### 🏆 Championship Readiness

#### Final Checklist
- [ ] All APIs working in production
- [ ] Frontend deployed and accessible
- [ ] Database properly configured
- [ ] File uploads working
- [ ] Payment flow implemented
- [ ] Mobile responsive
- [ ] Security measures in place
- [ ] Performance optimized
- [ ] Error handling robust
- [ ] Documentation complete

#### Demo Preparation
1. **Prepare sample data** (5-10 test tenants)
2. **Practice user flows** (2-3 complete scenarios)
3. **Test on different devices** (laptop, mobile, tablet)
4. **Prepare backup plans** (local fallback if needed)

---

**Ready for Create Apps Championship 2025! 🚀**
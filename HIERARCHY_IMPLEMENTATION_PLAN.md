# Project → Product → Component → Evidence Hierarchy Implementation

## Current Status: MODELS UPDATED ✅

The database models have been updated to support the complete hierarchy as specified in your requirements.

## New Database Structure

```
Project (e.g., "MonthlyVA")
  └── Product (e.g., "SeriMuka")
       └── Component (e.g., "192.168.1.1" or "web-server")
            └── Evidence (title, description, date, files[])
```

## Changes Made So Far

### ✅ Models Updated:
1. **Product Model** (`app/models/product.py`) - CREATED
   - Links to Project
   - Contains Components

2. **Component Model** (`app/models/component.py`) - CREATED
   - Links to Product
   - Has host_ip field for server/IP addresses
   - Contains Evidence

3. **Evidence Model** (`app/models/evidence.py`) - UPDATED
   - Now links to Component (not directly to Project)
   - Added `evidence_date` field (Date type)
   - Added `share_token` field for shareable URLs
   - Kept `project_id` for quick filtering

4. **Project Model** - UPDATED
   - Added `products` relationship

5. **Database Init** - UPDATED
   - Now imports all models

## What Still Needs To Be Done

### 1. Create Schemas (Pydantic)
- [ ] `app/schemas/product.py` - ProductCreate, ProductUpdate, ProductResponse
- [ ] `app/schemas/component.py` - ComponentCreate, ComponentUpdate, ComponentResponse
- [ ] Update `app/schemas/evidence.py` - Add date field, component_id

### 2. Create API Endpoints

#### Products API (`app/api/products.py`)
- [ ] `POST /api/products/` - Create product under a project
- [ ] `GET /api/products/?project_id=X` - List products in a project
- [ ] `GET /api/products/{id}` - Get product details
- [ ] `PATCH /api/products/{id}` - Update product
- [ ] `DELETE /api/products/{id}` - Delete product

#### Components API (`app/api/components.py`)
- [ ] `POST /api/components/` - Create component under a product
- [ ] `GET /api/components/?product_id=X` - List components in a product
- [ ] `GET /api/components/{id}` - Get component details
- [ ] `PATCH /api/components/{id}` - Update component
- [ ] `DELETE /api/components/{id}` - Delete component

#### Evidence API Updates
- [ ] Update `POST /api/evidence/` - Now requires component_id + date
- [ ] Add `GET /api/share/{share_token}` - Public access to evidence (no JWT required)
- [ ] Update evidence list to filter by component

### 3. Shareable Evidence URLs

When evidence is created, generate a unique share_token:
```python
import secrets
share_token = secrets.token_urlsafe(32)
```

URLs will be:
```
http://localhost:8000/share/{share_token}
```

This URL can be copied and pasted anywhere - works without login!

### 4. Frontend Updates

#### New Pages Needed:
- [ ] **Products Page** - Create/list/edit products under a project
- [ ] **Components Page** - Create/list/edit components under a product
- [ ] **Updated Evidence Page** - Select Component instead of Project, add date picker

#### Updated Flow:
1. Engineer logs in
2. Goes to Projects → Clicks "Manage Products"
3. Creates Product (e.g., "SeriMuka")
4. Clicks Product → "Manage Components"
5. Creates Component (e.g., "192.168.1.1")
6. Clicks Component → "Add Evidence"
7. Fills: Title, Description, Date, Upload Files
8. Gets shareable URL after upload

#### Dashboard Update:
Admin/Engineer/Auditor should see:
- Projects (count)
- Products (count)
- Components (count)
- Evidence (count)

### 5. Database Migration

Since we're adding new tables and changing Evidence structure, we need to:

```bash
# Drop all volumes and recreate
docker-compose down -v
docker-compose up --build -d
```

## Implementation Order

1. **Create Schemas** (20 min)
2. **Create Product API** (30 min)
3. **Create Component API** (30 min)
4. **Update Evidence API** (20 min)
5. **Add Shareable URL endpoint** (15 min)
6. **Update Frontend - Products Page** (45 min)
7. **Update Frontend - Components Page** (45 min)
8. **Update Frontend - Evidence Page** (30 min)
9. **Update Dashboard** (15 min)
10. **Test Complete Flow** (30 min)

**Total Estimated Time: ~4 hours**

## Test Scenario After Implementation

```
1. Register as admin
2. Login
3. Create Project: "MonthlyVA"
4. Create Product: "SeriMuka" (under MonthlyVA)
5. Create Component: "192.168.1.100" (under SeriMuka)
6. Upload Evidence:
   - Title: "Vulnerability Scan Results"
   - Description: "Monthly scan for SeriMuka server"
   - Date: 2025-10-23
   - Files: scan_report.pdf, screenshot.png
7. Copy shareable URL
8. Open URL in incognito window (no login) → Should see evidence!
9. As Auditor: View all Projects → Products → Components → Evidence
```

## Current Database State

**IMPORTANT**: The database needs to be reset because the schema has changed significantly:
- Added 2 new tables (products, components)
- Changed evidence table structure (added fields, changed foreign keys)

Run:
```bash
docker-compose down -v
docker-compose up --build -d
```

## Next Steps

Would you like me to:
1. **Continue with full implementation** (all schemas, APIs, frontend)?
2. **Implement just the backend APIs first** (test with curl/Postman)?
3. **Show me the current implementation status** and let you decide?

The models are ready - we just need to build the APIs and frontend on top of them!

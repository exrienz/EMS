# Next Steps - Complete Hierarchy Implementation

## ✅ Completed So Far (40% Done)

1. **Database Models** - Product, Component, Evidence updated ✅
2. **Schemas** - Product, Component, Evidence schemas ✅
3. **Product API** - Full CRUD ✅
4. **Component API** - Full CRUD ✅

## 🔧 Remaining Work (60% - Est. 2.5 hours)

### Backend (30 minutes)

#### 1. Update Evidence API (`app/api/evidence.py`)
Key changes needed:
```python
# In create_evidence function:
- Add: evidence_date: date = Form(...)
- Change: component_id: int = Form(...)  # Not Optional[str]
- Add: import secrets
- Add: share_token = secrets.token_urlsafe(32)
- Validate Component exists (not Project)
- Add share_token to Evidence model
```

#### 2. Create Shareable URL Endpoint
New file: `app/api/share.py`
```python
@router.get("/share/{share_token}")
async def view_shared_evidence(share_token: str):
    # NO JWT required - public access
    # Find evidence by share_token
    # Return HTML page with evidence details + download links
```

#### 3. Update main.py
```python
from app.api.products import router as products_router
from app.api.components import router as components_router
from app.api.share import router as share_router

app.include_router(products_router)
app.include_router(components_router)
app.include_router(share_router)

# Add page routes
@app.get("/products") - Products management page
@app.get("/components") - Components management page
```

### Frontend (2 hours)

#### 4. Products Page (`app/templates/products.html`)
Similar to current projects.html but:
- Filter by project
- Create product under selected project
- Edit/delete products
- Button: "View Components" → navigates to components page filtered by product

#### 5. Components Page (`app/templates/components.html`)
- Filter by product
- Create component with name, description, host/IP
- Edit/delete components
- Button: "Upload Evidence" → navigates to evidence page with component selected

#### 6. Update Evidence Page (`app/templates/evidence.html`)
Major changes:
- Add date picker field
- Change project selector to: Project → Product → Component (3-level cascading dropdown)
- After upload, show shareable URL with copy button
- Display share URL in evidence list

#### 7. Update Dashboard (`app/templates/dashboard.html`)
Add statistics:
```javascript
- Products: X
- Components: Y
- Evidence: Z
```

Update navigation:
- Admin/Engineer: "Projects → Products → Components → Evidence"

#### 8. Create Share View Page (`app/templates/share.html`)
Public page (no auth) showing:
- Evidence title, description, date
- Download links for all files
- Simple, clean layout

### Database Reset (5 minutes)

```bash
docker-compose down -v
docker-compose up --build -d
```

### Testing (15 minutes)

Complete flow test:
1. Register admin
2. Create Project "MonthlyVA"
3. Create Product "SeriMuka"
4. Create Component "192.168.1.100"
5. Upload Evidence with date + files
6. Copy share URL
7. Open share URL in incognito → Should work!

## Quick Start Option

If you want to test the backend first without frontend:

```bash
# After updating Evidence API
curl -X POST http://localhost:8000/api/products/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"SeriMuka","description":"Web app","project_id":1}'

curl -X POST http://localhost:8000/api/components/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"Web Server","host_ip":"192.168.1.100","product_id":1}'
```

## Decision Point

Would you like me to:

**Option A**: Continue with full implementation (backend + frontend) in one go?
**Option B**: Finish backend APIs first, then test with curl before doing frontend?
**Option C**: I'll create a complete working version and push it all at once?

The models and 2 APIs are done. Remaining is Evidence API update + Share endpoint + Frontend pages.

Let me know which approach you prefer!

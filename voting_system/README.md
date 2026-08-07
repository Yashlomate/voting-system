# 🗳️ EVM India – Online Voting System
### Final Year Project | Django + Python + SQLite

---

## 🚀 Quick Start

```bash
# 1. Install requirements
pip install django

# 2. Run migrations
python manage.py migrate

# 3. Seed demo data
python manage.py seed_data

# 4. Create admin user
python manage.py createsuperuser

# 5. Start server
python manage.py runserver

# Visit: http://127.0.0.1:8000/
```

---

## ✅ Features Implemented

### 1. Document Verification (Aadhar + PAN + Voter ID)
- Validates format of all 3 documents
- Checks all 3 against the database — must all belong to same voter
- Detects fake/mismatched documents with error messages
- Logs every verification attempt (success + failure)
- Prevents double-voting (one voter = one vote, ever)

### 2. Location-based Candidate Listing
- After verification, only candidates from voter's own:
  - **State → District → Taluka → Village** are shown
- No cross-location voting is possible

### 3. Live Vote Count
- Vote counts update in real-time (auto-refresh every 5 seconds)
- Filter results by State / District / Taluka / Village
- State-wise turnout table
- Bar chart with percentage for each candidate

### 4. Admin Dashboard
- Real-time stats: total voters, votes cast, turnout %
- Recent vote activity log (last 20 votes)
- Full Django admin at `/admin/`

---

## 🔑 Test Credentials

| Voter | Aadhar | PAN | Voter ID | Location |
|-------|--------|-----|----------|----------|
| Aarav Kapoor | 123456789012 | ABCDE1234F | MH1234567 | Andheri East, Mumbai, MH |
| Sneha Kulkarni | 234567890123 | BCDFE2345G | MH2345678 | Andheri East, Mumbai, MH |
| Rahul Sharma | 345678901234 | CDEFG3456H | MH3456789 | Andheri East, Mumbai, MH |
| Kavya Nair | 456789012345 | DEFGH4567I | MH4567890 | Versova, Mumbai, MH |
| Sanjay Verma | 567890123456 | EFGHI5678J | DL5678901 | Rohini, North Delhi, DL |
| Pooja Yadav | 678901234567 | FGHIJ6789K | DL6789012 | Rohini, North Delhi, DL |

**Django Admin:** http://127.0.0.1:8000/admin/  
Username: `admin` | Password: `admin123`

---

## 🏗️ Project Structure

```
voting_system/
├── manage.py
├── README.md
├── db.sqlite3               ← SQLite database
├── voting_system/
│   ├── settings.py          ← Django settings
│   └── urls.py              ← Root URLs
├── voting/
│   ├── models.py            ← All 9 database models
│   ├── views.py             ← All views + AJAX APIs
│   ├── urls.py              ← App URLs
│   ├── admin.py             ← Admin config
│   └── management/commands/
│       └── seed_data.py     ← Demo data seeder
├── templates/voting/
│   ├── base.html            ← Navigation, footer
│   ├── home.html            ← Landing page
│   ├── verify.html          ← Document verification form
│   ├── cast_vote.html       ← Candidate selection
│   ├── vote_success.html    ← Confirmation page
│   ├── results.html         ← Live results
│   └── admin_dashboard.html ← Admin overview
└── static/css/
    └── style.css            ← Full custom CSS (India-themed)
```

---

## 🗃️ Database Models (SQL Tables)

| Model | Purpose |
|-------|---------|
| State | Indian states |
| District | Districts per state |
| Taluka | Talukas per district |
| Village | Villages/wards per taluka |
| Voter | Registered voters with all 3 document IDs |
| Party | Political parties with symbol & color |
| Candidate | Candidates linked to location & party |
| VoteRecord | Immutable audit log of every vote |
| VerificationLog | All verification attempts (pass/fail) |

---

## 🌐 URL Routes

| URL | Purpose |
|-----|---------|
| `/` | Home page |
| `/verify/` | Document verification |
| `/vote/` | Cast vote (session-protected) |
| `/vote/success/` | Confirmation |
| `/results/` | Live results with filters |
| `/dashboard/` | Election dashboard |
| `/admin/` | Django admin |
| `/api/vote-counts/` | AJAX: live counts |
| `/api/districts/` | AJAX: cascade filter |
| `/api/talukas/` | AJAX: cascade filter |
| `/api/villages/` | AJAX: cascade filter |

---

## 🔒 Security Features
- CSRF protection on all forms
- Session-based vote flow (token expires after vote)
- Triple document cross-verification
- Atomic database transactions (no partial votes)
- Duplicate vote prevention at DB level (OneToOne)
- IP logging of all verification attempts

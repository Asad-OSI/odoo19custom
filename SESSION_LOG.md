# Session Log — Clinic Referral Intake

> **Last updated:** 2025-11-27 (Thursday)
> **Author:** Asad (Gray Matter Logic)
> **Repository:** `Asad-OSI/odoo19custom` on GitHub
> **Next action:** See "WORK ON MONDAY" section below

---

## Environment

| Item | Details |
|---|---|
| **OS** | Windows 11 laptop (i7-1355U, 16 GB RAM, no GPU) |
| **Odoo 19 Community** | `http://127.0.0.1:8069` — installed at `C:\Program Files\Odoo 19.0.20261126\server\odoo` |
| **Python** | Odoo's bundled Python: `C:\Program Files\Odoo 19.0.20261126\python\python.exe` |
| **n8n** | `http://127.0.0.1:5678` |
| **Ollama** | `http://127.0.0.1:11434` |
| **Git repo root** | `C:\odoo\custom_addons` |
| **Remote** | `https://github.com/Asad-OSI/odoo19custom.git` (main branch) |
| **Runtime inbox** | `C:\ReferralInbox\{incoming,processing,processed,failed}` |
| **n8n live workflows** | `C:\n8n-workflows\` |
| **Versioned n8n exports** | `C:\odoo\custom_addons\n8n\` |

## Odoo Module

| Item | Value |
|---|---|
| **Name** | `clinic_referral_intake` |
| **Version** | `19.0.1.0.0` |
| **Depends** | `crm`, `mail` |
| **License** | `Other OSI approved licence` (NOT 'MIT' — Odoo 19 Selection field constraint) |
| **Author** | Gray Matter Logic |

### Module structure (skeleton — no logic yet)

```
clinic_referral_intake/
├── __init__.py
├── __manifest__.py
├── controllers/
│   ├── __init__.py
│   └── controllers.py
├── models/
│   ├── __init__.py
│   └── models.py (skeleton)
├── security/
│   └── ir.model.access.csv (skeleton)
├── views/
│   ├── views.xml (skeleton)
│   └── templates.xml (skeleton)
└── demo/
    └── demo.xml (skeleton)
```

---

## Git History

| Commit | Hash | Description |
|---|---|---|
| Phase 0 | `5cd0ebd` | Rename my_custom → clinic_referral_intake, create repo layout and scaffold module |
| License Fix | `a6e1489` | Fix license from MIT to Other OSI approved licence (Odoo 19 Selection field constraint) |
| Phase 1 | `9adfdd0` | Synthetic test data — 12 fake referral PDFs + ground-truth JSON |

---

## Key Decisions & Lessons Learned

### Odoo 19 License Field — CRITICAL LESSON
- **Problem:** `ValueError: Wrong value for ir.module.module.license: 'MIT'`
- **Cause:** Odoo 19 uses a `Selection` field for licenses. SPDX strings like `'MIT'` are NOT valid.
- **Solution:** Use `'Other OSI approved licence'` — closest valid option for MIT modules.
- **Source:** Check `ir_module.py` at `C:\Program Files\Odoo 19.0.20261126\server\odoo\addons\base\models\ir_module.py`
- **Lesson:** Never assume standard SPDX strings work in Odoo 19 manifest files.

### reportlab is already installed
- Odoo 19's bundled Python includes `reportlab 4.1.0`, `pillow 10.2.0` — no pip install needed.

---

## Phase 1 — Synthetic Test Data (COMPLETED, pushed as commit 9adfdd0)

### 12 PDF Scenarios

| # | File | Description | Test Case |
|---|---|---|---|
| 1 | `01_clean_typed.pdf` | Clean typed referral — standard form | Baseline: all fields present |
| 2 | `02_scanned_style.pdf` | Grey background, Courier font | Simulates scanned document |
| 3 | `03_two_page.pdf` | Two-page layout (platypus) | Multi-page PDFs |
| 4 | `04_missing_dob.pdf` | DOB = "[NOT PROVIDED]" | Triggers needs_review |
| 5 | `05_non_referral.pdf` | Clinic newsletter (green tint) | `document_is_referral: false` |
| 6 | `06_duplicate_of_01.pdf` | Exact copy of #01 | Duplicate detection (same sha256) |
| 7 | `07_handwritten_reason.pdf` | Different style, leg numbness | Varies visual quality |
| 8 | `08_emergency.pdf` | Urgent — acute appendicitis | Emergent urgency |
| 9 | `09_child_patient.pdf` | 8-year-old, speech delay | Pediatric referral |
| 10 | `10_blank_page.pdf` | Grey blank page | `document_is_referral: false` |
| 11 | `11_detailed_referral.pdf` | Cardiology, long clinical notes | Extended notes |
| 12 | `12_missing_date.pdf` | Date = "[NOT SPECIFIED]" | Triggers needs_review |

### Duplicate Detection Verified
- Files #01 and #06 share sha256: `812c56ff2d2a4cf0...` (intentional)

### Ground-Truth JSON
- Location: `C:\odoo\custom_addons\test_data\synthetic\expected\`
- Each JSON maps patient, referral, referrer fields + confidence scores
- Re-generate: `& 'C:\Program Files\Odoo 19.0.20261126\python\python.exe' 'C:\odoo\custom_addons\tools\make_synthetic_referrals.py'`

---

## WORK ON MONDAY — Recommended Next Steps

### Step 1: Review Phase 1 Output
- Open `C:\odoo\custom_addons\test_data\synthetic\pdf\` — visually inspect 3-4 PDFs
- Read sample ground-truth: `test_data/synthetic/expected/01_clean_typed.json`, `04_missing_dob.json`

### Step 2: Design the `clinic.referral` Odoo Model (CRITICAL FIRST STEP)
Define fields before writing code. Key fields to discuss:

**Patient:** first_name, last_name, dob, sex, health_card_number, health_card_version, phone, email, address (street, city, province, postal_code)
**Referral:** referral_date (nullable → needs_review), urgency (routine/urgent/emergent), reason, diagnosis (ICD code), requested_service, notes, page_count, document_is_referral, status, confidence_score, sha256 (duplicate detection)
**Referrer:** name, billing_number, clinic, phone, fax
**Technical:** source_pdf (binary), source_pdf_filename, ocr_text, raw_json

### Step 3: Implement Model
1. Agree on field list with Asad
2. Create `models/models.py` with `clinic.referral` model
3. Create views (tree, form, search)
4. Update `security/ir.model.access.csv`
5. Restart Odoo + upgrade: `-u clinic_referral_intake`
6. Verify in Settings → Technical → Database Structure → Models

### Step 4: Build PDF Parser
- Create `schemas/` with JSON schema
- Create `prompts/` with LLM prompts for Ollama
- Build `tools/extract_referral.py` — reads PDF, OCR, extracts fields

### Step 5: Wire up n8n Workflow
- Watch `C:\ReferralInbox\incoming\` → trigger extraction → create Odoo CRM opportunity

---

## Key Files & Paths (Quick Lookup)

| Purpose | Path |
|---|---|
| Manifest | `C:\odoo\custom_addons\clinic_referral_intake\__manifest__.py` |
| Module models | `C:\odoo\custom_addons\clinic_referral_intake\models\models.py` |
| Module views | `C:\odoo\custom_addons\clinic_referral_intake\views\views.xml` |
| Security ACL | `C:\odoo\custom_addons\clinic_referral_intake\security\ir.model.access.csv` |
| PDF generator | `C:\odoo\custom_addons\tools\make_synthetic_referrals.py` |
| Synthetic PDFs | `C:\odoo\custom_addons\test_data\synthetic\pdf\` |
| Expected JSON | `C:\odoo\custom_addons\test_data\synthetic\expected\` |
| .gitignore | `C:\odoo\custom_addons\.gitignore` |
| README | `C:\odoo\custom_addons\README.md` |
| **Odoo 19 source** | `C:\Program Files\Odoo 19.0.20261126\server\odoo\` |
| ir_module.py | `...\addons\base\models\ir_module.py` |
| n8n live | `http://127.0.0.1:5678` |
| Ollama | `http://127.0.0.1:11434` |
| Odoo | `http://127.0.0.1:8069` |

---

## Rules (from .clinerules)

1. **ALWAYS ASK** — never invent field names, values, model names without confirmation
2. **Read Odoo 19 source** for real API references
3. **Ask before** installing software, changing configs, deleting files, or git push
4. **PHI compliance** — never log or commit real patient values
5. **After model changes** — restart Odoo and upgrade module
6. **Commit at end of each phase**
7. **Customization approval** — never add/rename fields without Asad's approval
8. **STOP at every STOP — review**

---

*End of session log. Save this file. Refer to "WORK ON MONDAY" section to pick up.*


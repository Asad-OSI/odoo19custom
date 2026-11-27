# Clinic Referral Intake

Automated patient referral intake system for Odoo 19. Scanned referral PDFs are processed locally through OCR and a local LLM (Ollama), then CRM opportunities are created in Odoo with the original PDF attached.

## Architecture

```
C:\ReferralInbox\incoming\*.pdf
        │
        ▼  n8n → Ollama (OCR + extraction) → Odoo JSON-2 API
        ▼
Odoo CRM: one opportunity per referral, with PDF attached
```

## Prerequisites

- Windows 11 laptop (i7-1355U, 16 GB RAM, no GPU)
- Odoo 19 Community running at `http://127.0.0.1:8069`
- n8n running at `http://127.0.0.1:5678`
- Ollama running at `http://127.0.0.1:11434`

## Project Structure

```
C:\odoo\custom_addons\
├── clinic_referral_intake\   <- Odoo module
├── tools\                    <- Python helpers
├── schemas\                  <- JSON schema for extracted data
├── prompts\                  <- LLM prompts
├── n8n\                      <- Versioned n8n workflow exports
├── test_data\synthetic\      <- Fake PDFs + expected JSON
└── docs\                     <- Reports and documentation
```

## License

MIT

## Author

Gray Matter Logic — https://graymatterlogic.com

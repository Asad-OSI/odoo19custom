"""
make_synthetic_referrals.py - Generate fake referral PDFs for testing.

Usage:
    python tools/make_synthetic_referrals.py

Output:
    test_data/synthetic/pdf/          - fake PDFs
    test_data/synthetic/expected/     - expected JSON for each PDF
"""

import json
import os
import hashlib
import shutil
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.lib.colors import grey, black, Color
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '..', 'test_data', 'synthetic')
PDF_DIR = os.path.join(OUTPUT_DIR, 'pdf')
JSON_DIR = os.path.join(OUTPUT_DIR, 'expected')


def ensure_dirs():
    os.makedirs(PDF_DIR, exist_ok=True)
    os.makedirs(JSON_DIR, exist_ok=True)


def sha256_file(filepath):
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(8192), b''):
            h.update(chunk)
    return h.hexdigest()


def _simple_pdf(path, title, lines, bg_color=None, font_size=10):
    c = canvas.Canvas(path, pagesize=letter)
    if bg_color:
        c.setFillColor(bg_color)
        c.rect(0, 0, letter[0], letter[1], fill=1, stroke=0)
    c.setFillColor(black)
    c.setFont('Helvetica', font_size)
    y = letter[1] - inch
    if title:
        c.setFont('Helvetica-Bold', 14)
        c.drawString(inch, y, title)
        y -= 30
    c.setFont('Helvetica', font_size)
    for line in lines:
        c.drawString(inch, y, line)
        y -= 18
        if y < 1 * inch:
            c.showPage()
            c.setFillColor(black)
            c.setFont('Helvetica', font_size)
            y = letter[1] - inch
    c.save()


def _two_page_pdf(path, title, lines_p1, lines_p2):
    doc = SimpleDocTemplate(path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    ts = ParagraphStyle('CT', parent=styles['Title'], fontSize=14, spaceAfter=12)
    bs = ParagraphStyle('B', parent=styles['Normal'], fontSize=10, spaceAfter=4)
    story.append(Paragraph(title, ts))
    for line in lines_p1:
        story.append(Paragraph(line, bs))
    story.append(Spacer(1, 12))
    story.append(Paragraph('--- Page 2 ---', ts))
    for line in lines_p2:
        story.append(Paragraph(line, bs))
    doc.build(story)


def _non_referral_pdf(path):
    c = canvas.Canvas(path, pagesize=letter)
    c.setFont('Helvetica', 10)
    c.setFillColor(Color(0.1, 0.4, 0.1))
    c.drawString(inch, letter[1] - inch, "Oakwood Clinic Newsletter - November 2026")
    c.setFillColor(black)
    y = letter[1] - (2 * inch)
    for line in ["Welcome to our November edition!", "", "Events:",
                  "  - Flu Shot Drive: Nov 15, 9am-3pm",
                  "  - Senior Health Workshop: Nov 20", "",
                  "New Staff:", "  - Dr. Sarah Chen - Pediatrics",
                  "", "Office hours remain unchanged."]:
        c.drawString(inch, y, line)
        y -= 18
    c.save()


def _ref_exp(pfn, pln, dob, hc, phone, reason, urgency='routine',
             pb='', clinic='', fax='', email='', rdate='2026-11-15',
             diag='', rsvc='Orthopaedic Consultation', notes=''):
    return {"patient": {"first_name": pfn, "last_name": pln, "date_of_birth": dob,
            "sex": "M", "health_card_number": hc, "health_card_version": "1",
            "phone": phone, "email": email,
            "address": {"street": "123 Fake Street", "city": "Toronto",
                        "province": "ON", "postal_code": "M5V 3A8"}},
            "referral": {"referral_date": rdate, "urgency": urgency,
                         "reason": reason, "diagnosis": diag,
                         "requested_service": rsvc, "notes": notes},
            "referrer": {"physician_name": '', "billing_number": pb,
                         "clinic_name": clinic, "phone": "", "fax": fax},
            "meta": {"document_is_referral": True, "page_count": 1,
                     "confidence": {"patient.first_name": 0.98,
                         "patient.last_name": 0.98, "patient.date_of_birth": 0.97,
                         "patient.health_card_number": 0.95,
                         "referrer.physician_name": 0.97,
                         "referral.reason": 0.96,
                         "referral.urgency": 0.95},
                     "overall_confidence": 0.97}}


def _not_ref_exp():
    return {"meta": {"document_is_referral": False, "page_count": 1,
            "confidence": {"document_is_referral": 0.99},
            "overall_confidence": 0.99}}


def _wj(fname, data):
    with open(os.path.join(JSON_DIR, fname + '.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


def generate_all():
    ensure_dirs()
    result = []
    # 1
    _simple_pdf(os.path.join(PDF_DIR, '01_clean_typed.pdf'),
        "Ontario General Referral Form", [
        "Date: November 15, 2026", "Patient: James Mitchell",
        "DOB: 1985-04-12", "Sex: M", "OHIP #: 1234 5678 90",
        "Phone: (416) 555-0142", "Email: james.mitchell@email.com",
        "Address: 123 Fake Street, Toronto, ON M5V 3A8", "",
        "Referring Physician: Dr. Emily Park", "Billing #: 123456789",
        "Clinic: Downtown Family Health Team", "Fax: (416) 555-9900", "",
        "Reason for Referral: Persistent lower back pain for 6 weeks",
        "Diagnosis: Lumbago with sciatica (M54.16)",
        "Requested Service: Orthopaedic Consultation", "Urgency: Routine"])
    _wj('01_clean_typed', _ref_exp('James', 'Mitchell', '1985-04-12',
        '1234567890', '(416) 555-0142', 'Persistent lower back pain for 6 weeks',
        urgency='routine', pb='123456789', clinic='Downtown Family Health Team',
        fax='(416) 555-9900', email='james.mitchell@email.com',
        diag='Lumbago with sciatica (M54.16)'))
    result.append(('01_clean_typed.pdf', 'Clean typed referral - standard form'))
    # 2
    c = canvas.Canvas(os.path.join(PDF_DIR, '02_scanned_style.pdf'), pagesize=letter)
    c.setFillColor(grey)
    c.rect(0, 0, letter[0], letter[1], fill=1, stroke=0)
    c.setFillColor(black)
    c.setFont('Courier', 10)
    y = letter[1] - inch
    for line in ["REGIONAL HEALTH REFERRAL FORM", "",
                  "Date of Referral: 2026-11-10", "Patient Name: Maria Garcia Santos",
                  "Date of Birth: 1992-08-23", "Gender: F",
                  "Health Card: 9876 5432 10", "Phone: (647) 555-0198",
                  "Address: 456 Elm Avenue, Mississauga, ON L5B 2K3", "",
                  "Referring Provider: Dr. Alan Wong", "Billing Number: 987654321",
                  "Facility: Elmwood Medical Centre", "Fax: (905) 555-0077", "",
                  "Chief Complaint: Knee pain and swelling after sports injury",
                  "ICD Code: M23.51 (Internal derangement of knee, right)",
                  "Service Requested: Physiotherapy Assessment", "Urgency: Routine"]:
        c.drawString(inch, y, line)
        y -= 16
    c.save()
    _wj('02_scanned_style', _ref_exp('Maria', 'Garcia Santos', '1992-08-23',
        '9876543210', '(647) 555-0198', 'Knee pain and swelling after sports injury',
        urgency='routine', pb='987654321', clinic='Elmwood Medical Centre',
        fax='(905) 555-0077', rdate='2026-11-10'))
    result.append(('02_scanned_style.pdf', 'Scanned-style - grey bg, monospace'))
    # 3
    _two_page_pdf(os.path.join(PDF_DIR, '03_two_page.pdf'),
        "Specialist Referral Form", [
        "<b>Date:</b> 2026-11-20", "<b>Patient:</b> Robert Tanaka",
        "<b>DOB:</b> 1978-03-05", "<b>Sex:</b> M", "<b>OHIP:</b> 1111 2222 33",
        "<b>Phone:</b> (289) 555-0156", "<b>Email:</b> r.tanaka@email.com",
        "<b>Address:</b> 789 Oak Road, Brampton, ON L6P 1G4", "",
        "<b>Referring Physician:</b> Dr. Lisa Nguyen",
        "<b>Billing:</b> 555123456", "<b>Clinic:</b> Brampton Wellness Clinic",
        "<b>Fax:</b> (905) 555-8844", "",
        "<b>Reason:</b> Chronic migraines unresponsive to medication"], [
        "<b>Diagnosis:</b> G43.909 - Migraine, unspecified",
        "<b>Service Requested:</b> Neurology Consultation", "<b>Urgency:</b> Urgent",
        "<b>Notes:</b> Patient reports 4-5 headaches per week, lasting 8-12 hours.",
        "Trialed ibuprofen and acetaminophen without relief."])
    _wj('03_two_page', _ref_exp('Robert', 'Tanaka', '1978-03-05',
        '1111222233', '(289) 555-0156', 'Chronic migraines unresponsive to medication',
        urgency='urgent', pb='555123456', clinic='Brampton Wellness Clinic',
        fax='(905) 555-8844', email='r.tanaka@email.com',
        diag='G43.909 - Migraine, unspecified',
        notes='Patient reports 4-5 headaches per week, lasting 8-12 hours.'))
    result.append(('03_two_page.pdf', 'Two-page referral - neurology, urgent'))
    # 4
    _simple_pdf(os.path.join(PDF_DIR, '04_missing_dob.pdf'), "Referral Form", [
        "Date: November 18, 2026", "Patient: Sofia Reyes",
        "DOB: [NOT PROVIDED]", "Sex: F", "Health Card: 4444 5555 66",
        "Phone: (905) 555-0177", "Address: 321 Pine Lane, Oakville, ON L6H 5T2",
        "", "Referring Physician: Dr. Kevin Lee", "Billing #: 666777888",
        "Clinic: Oakville Family Practice", "Fax: (905) 555-2233", "",
        "Reason for Referral: Pediatric developmental delay assessment",
        "Diagnosis: Z00.4 (Routine child health examination)",
        "Requested Service: Developmental Paediatrics", "Urgency: Routine"])
    _wj('04_missing_dob', _ref_exp('Sofia', 'Reyes', '', '4444555566',
        '(905) 555-0177', 'Pediatric developmental delay assessment',
        urgency='routine', pb='666777888', clinic='Oakville Family Practice',
        fax='(905) 555-2233', rdate='2026-11-18'))
    result.append(('04_missing_dob.pdf', 'Missing DOB - needs_review'))
    # 5
    _non_referral_pdf(os.path.join(PDF_DIR, '05_non_referral.pdf'))
    _wj('05_non_referral', _not_ref_exp())
    result.append(('05_non_referral.pdf', 'Non-referral - clinic newsletter'))
    # 6
    shutil.copy2(os.path.join(PDF_DIR, '01_clean_typed.pdf'),
                 os.path.join(PDF_DIR, '06_duplicate_of_01.pdf'))
    _wj('06_duplicate_of_01', _ref_exp('James', 'Mitchell', '1985-04-12',
        '1234567890', '(416) 555-0142', 'Persistent lower back pain for 6 weeks',
        urgency='routine', pb='123456789', clinic='Downtown Family Health Team',
        fax='(416) 555-9900', email='james.mitchell@email.com',
        diag='Lumbago with sciatica (M54.16)'))
    result.append(('06_duplicate_of_01.pdf', 'Exact duplicate of 01 - same sha256'))
    # 7
    _simple_pdf(os.path.join(PDF_DIR, '07_handwritten_reason.pdf'), "Referral Form", [
        "Date: November 12, 2026", "Patient: William Chang",
        "DOB: 1960-11-30", "Sex: M", "Health Card: 7777 8888 99",
        "Phone: (416) 555-0133", "Address: 555 Cedar Blvd, North York, ON M2N 6L8",
        "", "Referring Physician: Dr. Helen Patel", "Billing #: 111222333",
        "Clinic: North York Medical Group", "Fax: (416) 555-4455", "",
        "Reason for Referral: Difficulty walking, leg numbness",
        "Diagnosis: Spinal stenosis (M48.06)",
        "Requested Service: Neurosurgery Consultation", "Urgency: Urgent"])
    _wj('07_handwritten_reason', _ref_exp('William', 'Chang', '1960-11-30',
        '7777888899', '(416) 555-0133', 'Difficulty walking, leg numbness',
        urgency='urgent', pb='111222333', clinic='North York Medical Group',
        fax='(416) 555-4455', diag='Spinal stenosis (M48.06)'))
    result.append(('07_handwritten_reason.pdf', 'Handwritten-style reason'))
    # 8
    _simple_pdf(os.path.join(PDF_DIR, '08_emergency.pdf'), "URGENT REFERRAL FORM", [
        "Date: November 22, 2026", "Patient: Ahmed Hassan",
        "DOB: 1975-06-18", "Sex: M", "Health Card: 2222 3333 44",
        "Phone: (647) 555-0188", "Address: 88 Birch Court, Scarborough, ON M1P 4P9",
        "", "Referring Physician: Dr. Raj Mehta", "Billing #: 444555666",
        "Clinic: Scarborough Emergency Care", "Fax: (416) 555-6677", "",
        "Reason for Referral: Acute abdominal pain, possible appendicitis",
        "Diagnosis: K35.9 (Acute appendicitis, unspecified)",
        "Requested Service: General Surgery Consultation", "Urgency: Emergent"])
    _wj('08_emergency', _ref_exp('Ahmed', 'Hassan', '1975-06-18', '2222333344',
        '(647) 555-0188', 'Acute abdominal pain, possible appendicitis',
        urgency='emergent', pb='444555666', clinic='Scarborough Emergency Care',
        fax='(416) 555-6677', diag='K35.9 (Acute appendicitis, unspecified)'))
    result.append(('08_emergency.pdf', 'Emergency referral - acute appendicitis'))
    # 9
    _simple_pdf(os.path.join(PDF_DIR, '09_child_patient.pdf'), "Pediatric Referral Form", [
        "Date: November 19, 2026", "Patient: Emma Thompson",
        "DOB: 2018-02-14", "Sex: F", "Health Card: 5555 6666 77",
        "Phone: (289) 555-0165", "Address: 210 Maple Drive, Hamilton, ON L8P 2R5",
        "", "Referring Physician: Dr. Jennifer Adams", "Billing #: 777888999",
        "Clinic: Hamilton Pediatric Associates", "Fax: (905) 555-3344", "",
        "Reason for Referral: Speech delay, not speaking full sentences",
        "Diagnosis: F80.1 (Expressive language development disorder)",
        "Requested Service: Speech-Language Pathology", "Urgency: Routine"])
    _wj('09_child_patient', _ref_exp('Emma', 'Thompson', '2018-02-14', '5555666677',
        '(289) 555-0165', 'Speech delay, not speaking full sentences',
        urgency='routine', pb='777888999', clinic='Hamilton Pediatric Associates',
        fax='(905) 555-3344', diag='F80.1 (Expressive language development disorder)'))
    result.append(('09_child_patient.pdf', 'Child patient - speech delay'))
    # 10
    _simple_pdf(os.path.join(PDF_DIR, '10_blank_page.pdf'), '', [], bg_color=grey)
    _wj('10_blank_page', _not_ref_exp())
    result.append(('10_blank_page.pdf', 'Blank page - not a referral'))
    # 11
    _simple_pdf(os.path.join(PDF_DIR, '11_detailed_referral.pdf'),
        "Specialist Referral - Cardiology", [
        "Date: November 25, 2026", "Patient: Dorothy Williams",
        "DOB: 1952-12-03", "Sex: F", "Health Card: 3333 4444 55",
        "Phone: (905) 555-0144", "Email: d.williams@email.com",
        "Address: 67 Willow Way, Burlington, ON L7L 6M3", "",
        "Referring Physician: Dr. Michael Brooks", "Billing #: 222333444",
        "Clinic: Burlington Internal Medicine", "Fax: (905) 555-5566", "",
        "Reason for Referral: Palpitations and occasional chest discomfort",
        "Diagnosis: I49.1 (Atrial premature depolarizations)",
        "Requested Service: Cardiology Consultation - Echocardiogram",
        "Urgency: Urgent", "",
        "Notes: Patient has history of hypertension (well-controlled on",
        "Lisinopril 10mg). Reports palpitations starting 2 weeks ago.",
        "", "Attachments: Recent ECG, 30-day Holter monitor results"])
    _wj('11_detailed_referral', _ref_exp('Dorothy', 'Williams', '1952-12-03',
        '3333444455', '(905) 555-0144', 'Palpitations and occasional chest discomfort',
        urgency='urgent', pb='222333444', clinic='Burlington Internal Medicine',
        fax='(905) 555-5566', email='d.williams@email.com',
        diag='I49.1 (Atrial premature depolarizations)',
        rsvc='Cardiology Consultation - Echocardiogram',
        notes='Patient has history of hypertension on Lisinopril 10mg.',
        rdate='2026-11-25'))
    result.append(('11_detailed_referral.pdf', 'Detailed cardiology referral'))
    # 12
    _simple_pdf(os.path.join(PDF_DIR, '12_missing_date.pdf'), "Referral Form", [
        "Date: [NOT SPECIFIED]", "Patient: Benjamin Foster",
        "DOB: 1990-07-25", "Sex: M", "Health Card: 8888 9999 00",
        "Phone: (416) 555-0122", "Address: 99 Spruce Ave, Etobicoke, ON M9C 4Y1",
        "", "Referring Physician: Dr. Susan Kim", "Billing #: 999000111",
        "Clinic: Etobicoke Health Clinic", "Fax: (416) 555-7788", "",
        "Reason for Referral: Persistent cough for 3 weeks",
        "Diagnosis: R05.9 (Cough, unspecified)",
        "Requested Service: Pulmonology Consultation", "Urgency: Routine"])
    _wj('12_missing_date', _ref_exp('Benjamin', 'Foster', '1990-07-25', '8888999900',
        '(416) 555-0122', 'Persistent cough for 3 weeks',
        urgency='routine', pb='999000111', clinic='Etobicoke Health Clinic',
        fax='(416) 555-7788', diag='R05.9 (Cough, unspecified)', rdate=''))
    result.append(('12_missing_date.pdf', 'Missing referral date - needs_review'))
    # Summary
    print("\n=== Generated PDFs ===\n")
    for fname, desc in result:
        sha = sha256_file(os.path.join(PDF_DIR, fname))
        print(f"  {fname:35s}  sha256={sha[:16]}...  ({desc})")
    print(f"\nTotal: {len(result)} PDFs + JSON files in test_data/synthetic/")


if __name__ == '__main__':
    generate_all()

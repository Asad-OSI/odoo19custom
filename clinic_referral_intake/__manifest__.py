{
    'name': "Clinic Referral Intake",
    'summary': "Automated patient referral intake from scanned PDFs",
    'description': """
        Clinic Referral Intake
        ======================
        Processes scanned referral PDFs through local OCR and LLM,
        then creates CRM opportunities in Odoo with PDF attachments.
        Fully local, no cloud APIs.
    """,
    'author': "Gray Matter Logic",
    'website': "https://graymatterlogic.com",
    'category': 'Healthcare',
    'version': '19.0.1.0.0',
    'license': 'Other OSI approved licence',
    'depends': ['crm', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'views/views.xml',
        'views/templates.xml',
    ],
    'demo': [
        'demo/demo.xml',
    ],
}


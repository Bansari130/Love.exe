{
    "name": "PashuMitra Pet Clinic",
    "version": "20.0.1.0.1",
    "category": "Services",
    "summary": "Pet clinic, appointments, medical records and boarding management",
    "description": """
        PashuMitra - Pet Clinic Management System

        Features:
        - Pet Registration
        - Appointment Management
        - Medical Records
        - Vaccination Management
        - Boarding Management
        - Kennel Management
        - Dashboard and Business Analytics
    """,
    "depends": [
        "base",
        "contacts",
        "mail",
        "product",
        "stock",
        "account"
    ],
    "data": [
        "security/pashumitra_groups.xml",
        "security/ir.access.csv",

        "views/pet_views.xml",
        "views/operations_views.xml",
        "views/dashboard_views.xml",
        "views/menus.xml"
    ],
    "application": True,
    "installable": True,
    "license": "LGPL-3"
}

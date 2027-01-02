# 🐾 PashuMitra – Pet Care & Veterinary Clinic Management System

**Odoo × JG University Hackathon 2027**


## 📌 About the Project

PashuMitra is a Pet Care and Veterinary Clinic Management System developed using **Odoo 20**.

The platform aims to simplify veterinary clinic operations by bringing pet registration, appointments, medical records, vaccinations, boarding and kennel management into one centralized system.

Our goal is to make pet healthcare management smarter, easier and more organized.

## ✨ Key Features

| Module | Capabilities |
|---|---|
| **Pet Registration** | Register and manage pet profiles and pet-related information |
| **Appointment Management** | Schedule appointments and organize veterinary visits |
| **Medical Records** | Maintain medical history and store treatment information |
| **Vaccination Management** | Maintain vaccination records and track upcoming vaccinations |
| **Boarding Management** | Manage pet boarding information and track boarding activities |
| **Kennel Management** | Organize kennel information and manage availability |
| **Dashboard & Analytics** | View key clinic metrics in one place |

### 📊 Dashboard Metrics

- Total Pets
- Today's Appointments
- Upcoming Vaccinations
- Active Boarding
- Monthly Revenue
- Low Stock Products

## 🧰 Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python |
| ERP Framework | Odoo 20 |
| Frontend | XML, HTML, CSS |
| Database | PostgreSQL |
| Access Control | CSV & XML |

## 📁 Project Structure

```text
pashumitra/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── pet.py
│   ├── operations.py
│   └── dashboard.py
├── security/
│   ├── pashumitra_groups.xml
│   └── ir.access.csv
└── views/
    ├── pet_views.xml
    ├── operations_views.xml
    ├── dashboard_views.xml
    └── menus.xml
```

## ⚙️ Installation & Setup

### Requirements

- Odoo 20
- PostgreSQL
- Python

### Installation Steps

1. Download or clone the project repository.
2. Copy the `pashumitra` folder into your `custom_addons` directory.
3. Configure the `custom_addons` path in `odoo.conf`.
4. Restart the Odoo service.
5. Open Odoo in your browser.
6. Enable **Developer Mode**.
7. Navigate to **Apps**.
8. Click **Update Apps List**.
9. Search for **PashuMitra Pet Clinic**.
10. Click **Install**.

## 👥 Team Members

- Saumil Doshi
- Bansari Pandya

## 🚀 Future Enhancements

- Improved dashboard and analytics
- Automated appointment reminders
- Vaccination notifications
- Advanced reporting
- Better pet owner communication
- Enhanced inventory management

## 📄 License

This project is licensed under **LGPL-3**.

---

<p align="center">
  🐾 <strong>PashuMitra</strong><br>
  Making Pet Care Management Smarter!
</p>


<img width="1600" height="780" alt="WhatsApp Image 2027-01-02 at 5 17 10 PM" src="https://github.com/user-attachments/assets/16b4c301-2d30-4008-b428-98832001a37a" />


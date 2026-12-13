
# 🛡️ Privacy Shield AI

## Intelligent Personal Information Detection & Redaction Platform

Privacy Shield AI is a Python-based cybersecurity application that detects and redacts Personally Identifiable Information (PII) from text. It helps protect sensitive information through automated detection, redaction, and output validation.

## 📌 Project Overview

This project is developed as a standalone academic prototype for a simulated environment. It identifies sensitive information, masks detected values, and displays scan results through an interactive Streamlit dashboard.

## 🎯 Objectives

- Detect Personally Identifiable Information (PII).
- Identify sensitive email addresses and phone numbers.
- Automatically redact detected information.
- Validate the redacted output.
- Measure missed fields through test cases.
- Maintain privacy-safe scan history.
- Provide an interactive dashboard.

## ✨ Features

- **PII Detection:** Identifies supported personal information.
- **Smart Redaction:** Automatically masks sensitive values.
- **Output Validation:** Checks redacted text for remaining supported PII patterns.
- **PII Intelligence:** Displays PII detection statistics.
- **Security Center:** Displays system status.
- **Audit Vault:** Maintains scan metadata.
- **Dashboard:** Provides an interactive user interface.

## 🔍 Supported PII Categories

The application supports 10 PII categories:

1. Email Address
2. Phone Number
3. Aadhaar Number
4. PAN Number
5. UPI ID
6. IFSC Code
7. Passport Number
8. GSTIN
9. IP Address
10. Date of Birth

## 🖥️ Dashboard Modules

### 1. Command Center
Displays total scans, PII findings, validation status, and scan statistics.

### 2. Smart Redaction
Detects sensitive information and automatically replaces it with redaction placeholders.

### 3. PII Intelligence
Displays category-wise PII detection statistics.

### 4. Security Center
Displays security-related system information and protection status.

### 5. Audit Vault
Maintains scan history and provides metadata export functionality.

## 🔄 System Workflow

```text
User Input
    |
    v
PII Detection
    |
    v
Data Redaction
    |
    v
Output Validation
    |
    v
Dashboard Results
```

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python 3 | Core Programming |
| Streamlit | Web Dashboard |
| Regular Expressions | PII Detection |
| Pandas | Data Handling |
| Pydantic | Data Validation |
| JSON | Structured Data |
| Pytest | Testing |

## 📂 Project Structure

```text
PRIVACY_SHIELD_AI/
│
├── app.py
├── engine.py
├── detector.py
├── redactor.py
├── validator.py
├── schemas.py
├── prompt_manager.py
├── requirements.txt
└── README.md
```

## ⚙️ Installation and Setup

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Navigate to Project Folder

```bash
cd PRIVACY_SHIELD_AI
```

### Step 3: Create Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate Virtual Environment

For Windows PowerShell:

```powershell
venv\Scripts\Activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
streamlit run app.py
```

## 🧪 Sample Input

```text
Name: Demo User
Email: demo.user@example.com
Phone: 9876543210
PAN: ABCDE1234F
```

## 🔐 Sample Redacted Output

```text
Name: Demo User
Email: [REDACTED_EMAIL]
Phone: [REDACTED_PHONE]
PAN: [REDACTED_PAN]
```

## ✅ Testing and Validation

- Test valid input examples.
- Test incomplete input examples.
- Test malformed input examples.
- Test instruction-injection examples.
- Verify redaction results.
- Measure missed fields.
- Check validation failures explicitly.

## 🔒 Privacy and Security

- Audit history stores scan metadata rather than original input text or raw PII values.
- Redacted output is checked for supported PII patterns.
- Synthetic data is recommended for testing.
- Scan history is session-based in the current prototype.

## ⚠️ Limitations

- Detection primarily uses predefined patterns.
- Some unusual PII formats may not be detected.
- Pattern matching does not verify identity or document authenticity.
- Current audit history is session-based.
- This project is an academic prototype, not a production security service.

## 🚀 Future Enhancements

- AI and NLP-based PII detection.
- Multilingual support.
- Database integration.
- User authentication.
- Configurable redaction policies.
- Improved detection accuracy.
- Expanded automated testing.

## 🎓 Project Information

**Project Name:** Privacy Shield AI

**Project Type:** Generative AI – Individual Assignment

**Application:** PII Redaction Assistant

**Environment:** Standalone Simulated Environment

## 👨‍💻 Author

**Name:** Your Name

## ⭐ Conclusion

Privacy Shield AI provides an automated approach to detecting and protecting supported personal information through detection, redaction, validation, and dashboard reporting.

**DETECT → REDACT → VALIDATE → PROTECT**

# Thank You! 🛡️

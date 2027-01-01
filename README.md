# readme.md

# VelozaPay | Internal Controls & Third-Party Risk Audit

> **Data Privacy & Confidentiality Disclaimer:** This project uses 100% synthetic data generated programmatically via NumPy. No confidential, proprietary, non-public, or personally identifiable information (PII) from any employer, client, financial institution, or third party was used in the development, testing, or demonstration of this application. All entity names, customer records, and financial transactions are entirely fictional.

## Project Overview

VelozaPay is a simulated consumer fintech platform offering
installment-based credit card and Buy Now, Pay Later (BNPL) products.

This project demonstrates an Internal Audit and Data Analytics
approach to evaluating automated controls across a fictional
consumer credit and payment processing environment.

Using Python, Polars, NumPy, Altair, and Streamlit, the application
generates 10,000 synthetic transaction records, executes automated
control tests, identifies exceptions, and produces downloadable
audit evidence.

**Important:** VelozaPay, Meridian National Bank, and PulsarNet
are fictional entities. All records are synthetic.

---

## Business Scenario

The simulated operating model includes three stakeholders:

| Stakeholder | Responsibility |
| --- | --- |
| Meridian National Bank | Consumer underwriting and credit origination |
| VelozaPay Platform | Customer onboarding, billing, and fee disclosure |
| PulsarNet Card Network | Payment authorization and settlement |

The audit evaluates selected controls across these three
operational areas.

---

## Audit Objectives

1. Evaluate underwriting policy compliance.
2. Identify potentially undisclosed consumer fees.
3. Reconcile authorized and settled transaction amounts.
4. Identify and quantify control exceptions.
5. Demonstrate automated audit testing using Python and Polars.
6. Generate downloadable audit evidence and workpapers.

---

## Technology Stack

- Python
- Polars
- NumPy
- Streamlit
- Altair
- Pandas
- PyArrow
- Parquet
- GitHub

---

## Project Structure

```
VelozaPay-Internal-Audit/
│
├── streamlit_app.py
├── requirements.txt
├── README.md
└── .gitignore
```

---

## Automated Audit Controls

### CTRL-01: Underwriting Policy Compliance

**Risk:** Borrowers may be approved despite failing
the configured internal credit policy.

**Control Owner:** Meridian National Bank

**Control Type:** Preventative / Automated

**Testing Logic:**

Flag approved applications when:

- Credit score is below the configured minimum.
- Debt-to-income ratio exceeds the configured maximum.

**Default Parameters:**

- Minimum credit score: 640
- Maximum DTI: 43%

### CTRL-02: Consumer Fee Disclosure

**Risk:** Customers may be charged fees without
an affirmative disclosure indicator.

**Control Owner:** VelozaPay Platform

**Control Type:** Preventative / Automated

**Testing Logic:**

Flag transactions when:

- Fee charged is greater than $0.
- Fee disclosure indicator is False.

**Internal Control Objective:**

Zero tolerance for fees failing the configured
disclosure control.

### CTRL-03: Settlement Reconciliation

**Risk:** Differences between authorized and settled
amounts may cause financial reporting inaccuracies
or customer disputes.

**Control Owner:** PulsarNet Card Network

**Control Type:** Detective / Automated

**Testing Logic:**

Flag settled transactions when:

Absolute value of:

Authorized Amount - Settled Amount

exceeds the configured tolerance.

**Default Tolerance:** $0.01

---

## Benchmark & Regulatory Rationale

The dashboard uses illustrative internal policy assumptions
informed by publicly available regulatory and industry materials.

| Parameter | Default | Classification |
| --- | --- | --- |
| Minimum Credit Score | 640 | Internal policy assumption |
| Maximum DTI | 43% | Historical mortgage benchmark adapted as an illustrative assumption |
| Undisclosed Fees | 0% tolerance | Internal control objective informed by consumer protection requirements |
| Settlement Variance | $0.01 | Internal reconciliation assumption |

### Credit Score

The 640 minimum is an illustrative internal underwriting
threshold informed by FICO credit score classifications.

FICO classifies scores from 580–669 as Fair and
670–739 as Good.

A score of 640 is not a universal regulatory minimum.

### Debt-to-Income Ratio

The 43% benchmark reflects the historical General
Qualified Mortgage DTI ceiling under Regulation Z.

The CFPB subsequently replaced that specific General QM
DTI ceiling with price-based thresholds.

The 43% figure is used here as an illustrative internal
risk appetite assumption, not as a current universal
requirement for consumer credit or BNPL products.

### Fee Disclosure

The fee disclosure control is informed by applicable
Truth in Lending Act and Regulation Z disclosure obligations
and Dodd-Frank UDAAP consumer protection principles.

The application tests an internal requirement for an
affirmative disclosure indicator before a fee is charged.
This simplified test is not a complete legal compliance assessment.

### Settlement Tolerance

The $0.01 tolerance is an internally selected reconciliation
assumption designed to accommodate minor rounding differences.

It is not represented as a universal banking standard.

---

## Dashboard Features

### Tab 1: Executive Dashboard & Control Testing

- Total synthetic population tested.
- Overall exception rate.
- Number of flagged transactions.
- Settlement variance.
- Exception rates by control.
- Credit score versus DTI visualization.
- Filterable exception population.
- Downloadable Parquet exception records.
- Downloadable Markdown audit workpaper.

### Tab 2: Risk & Control Matrix

- Risk identification.
- Control ownership.
- Control descriptions.
- Preventative and detective control classifications.
- Automated testing procedures.
- Exception counts.
- Control results.
- CSV export.

### Tab 3: Audit Business Case & Scope

- Fictional business model.
- Audit objectives.
- Audit methodology.
- Regulatory and benchmark rationale.
- Audit scope and limitations.
- APA 7 reference list.

---

## Installation & Execution

### Step 1: Install Python

Install Python 3.10 or later.

Official download:

[https://www.python.org/downloads/](https://www.python.org/downloads/)

### Step 2: Clone the GitHub Repository

```bash
git clone <https://github.com/YOUR-USERNAME/VelozaPay-Internal-Audit.git>
```

Navigate into the project directory:

```bash
cd VelozaPay-Internal-Audit
```

### Step 3: Create a Virtual Environment

Windows:

```bash
python -m venv venv
venv\Scripts\activate
```

Mac/Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Run the Streamlit Application

```bash
streamlit run streamlit_app.py
```

The application will open in your browser.

If it does not open automatically, navigate to:

[http://localhost:8501](http://localhost:8501/)

---

## GitHub Deployment

1. Create a new public GitHub repository.
2. Upload `streamlit_app.py`.
3. Upload `requirements.txt`.
4. Upload `README.md`.
5. Upload `.gitignore`.
6. Verify that the application runs locally.
7. Open Streamlit Community Cloud.
8. Connect your GitHub account.
9. Select the VelozaPay repository.
10. Set the main file path to `streamlit_app.py`.
11. Deploy the application.

Streamlit Community Cloud:

[https://share.streamlit.io/](https://share.streamlit.io/)

---

## Audit Methodology & Limitations

This project uses synthetic data generated with NumPy
and a fixed random seed to support reproducibility.

Polars performs vectorized testing across the generated
transaction population.

The application demonstrates:

- Automated control testing.
- Exception identification.
- Risk and control mapping.
- Audit evidence generation.
- Basic data visualization.
- Configurable threshold sensitivity analysis.

The application does not establish the operating effectiveness
of actual financial institution controls.

It does not independently validate a bank's underwriting model,
make legal determinations, or test actual regulatory compliance.

Actual regulatory applicability depends on the product,
institution, transaction, and relevant legal requirements.

---

## References (APA 7th Edition)

Consumer Financial Protection Bureau. (2020).
*Qualified mortgage definition under the Truth in Lending Act
(Regulation Z): General QM loan definition.*

[https://www.consumerfinance.gov/rules-policy/final-rules/qualified-mortgage-definition-under-truth-lending-act-regulation-z-general-qm-loan-definition/](https://www.consumerfinance.gov/rules-policy/final-rules/qualified-mortgage-definition-under-truth-lending-act-regulation-z-general-qm-loan-definition/)

Consumer Financial Protection Bureau. (2012).
*Unfair, deceptive, or abusive acts or practices (UDAAPs)
examination procedures.*

[https://www.consumerfinance.gov/compliance/supervision-examinations/unfair-deceptive-or-abusive-acts-or-practices-udaaps-examination-procedures/](https://www.consumerfinance.gov/compliance/supervision-examinations/unfair-deceptive-or-abusive-acts-or-practices-udaaps-examination-procedures/)

Consumer Financial Protection Bureau. (n.d.).
*12 CFR § 1026.5—General disclosure requirements.*

[https://www.consumerfinance.gov/rules-policy/regulations/1026/5/](https://www.consumerfinance.gov/rules-policy/regulations/1026/5/)

Fair Isaac Corporation. (n.d.).
*What is a FICO® score and why is it important?*

[https://www.myfico.com/credit-education/credit-scores/what-is-a-fico-score](https://www.myfico.com/credit-education/credit-scores/what-is-a-fico-score)

---

## Author's Note

This project was developed as a portfolio demonstration
of Internal Audit, Financial Services Risk, Data Analytics,
and Automated Control Testing capabilities.

It is intended to demonstrate how audit professionals
can use Python-based analytics to improve exception
identification, control monitoring, and audit documentation.

**Project Classification:** Portfolio Simulation

**Data Classification:** Synthetic / Non-Production

**Framework:** Automated Internal Control Testing

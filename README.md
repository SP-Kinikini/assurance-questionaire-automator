# Enterprise Security Assurance & RFP Questionnaire Automator

[![Security Assurance Questionnaire Automator CI](https://github.com/SP-Kinikini/assurance-questionnaire-automator/actions/workflows/automator-ci.yml/badge.svg)](https://github.com/SP-Kinikini/assurance-questionnaire-automator/actions/workflows/automator-ci.yml)

**Version-controlled GRC Knowledge Base (`YAML`) and Python matching engine that automates enterprise customer security questionnaires (SIG, CAIQ, custom RFPs) with confidence scoring and framework citations (`SOC 2`, `PCI DSS v4.0.1`, `ISO 27001`, `GDPR`).**

---

### Business Value
Enterprise sales cycles frequently stall on 300+ item customer security assessments. This tool treats security assurance responses as structured, auditable code—auto-drafting verified answers with framework traceability while routing net-new or edge-case questions (`MANUAL_SME_REQUIRED`) to a GRC Engineer.

### Quick Start
```bash
pip install -r requirements.txt
python automate_questionnaire.py
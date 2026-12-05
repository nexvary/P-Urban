# Reuse matrix

| Candidate pattern | Implementation reviewed | Benefit, dependencies and risk | Disposition |
| --- | --- | --- | --- |
| Evidence provenance and citation locators | Research handlers and stores | High evidence value. Use benchmark source identifiers and native locators with an independent implementation | REIMPLEMENT |
| Provider integration and report generation | Local/external dispatch and render code | External calls, attribution and domain dependencies add cost. Reports offer little assessment benefit | REFERENCE_ONLY |
| Typed data and evidence boundaries | FastAPI/SQLAlchemy responses | Useful type boundary with low independent design cost. Deployment and migrations can wait | REIMPLEMENT |
| Vector-capable infrastructure | Compose configuration | Additional dependencies and no observed need in the assessment | REJECTED |
| Source validation and freshness | Schema, validator and written policy | High data quality value. Implement against official headers and source declarations | REIMPLEMENT |
| Access control, audit logging and i18n | Admin guard and localization. Audit trail pending verification | Prototype concern. Stack mismatch and proprietary licensing make direct reuse unsuitable | REFERENCE_ONLY |
| Communications features | Code and documentation present | No competition need and substantial integration cost | REJECTED |

[Repository audit](REPOSITORY-AUDIT.md) and [Licence compatibility](LICENSE-COMPATIBILITY.md) document inspection scope and rights decisions.

# Requirements

Replace these with your project's requirements. Keep the IDs in the first column; the traceability gate reads them.

| ID | Requirement | Verification |
|---|---|---|
| FR-001 | Greet a user by name, trimming surrounding spaces. | Automated test |
| FR-002 | Reject blank or missing names with IllegalArgumentException. | Automated test |
| NFR-001 | Line coverage is at least 90% (JaCoCo). | CI coverage gate |
| SEC-001 | No SpotBugs/FindSecBugs errors and no high or critical dependency vulnerabilities. | CI security gates |

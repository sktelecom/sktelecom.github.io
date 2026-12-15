---
title: "Regulatory Trends"
linkTitle: "Regulatory Trends"
weight: 2
type: docs
description: >
  Examines the state of software supply chain security regulations that are being strengthened worldwide, such as U.S. EO 14028 and the EU CRA.
---


## 1. United States: Executive Order 14028 (EO 14028)

In May 2021, the Biden administration issued the "Executive Order on Improving the Nation's Cybersecurity (Executive Order 14028)."

### Key Provisions
- Defining SBOM minimum elements: EO 14028 directed defining the minimum elements of an SBOM (data fields, automation support, etc.) and secure software development practices. The NTIA (U.S. National Telecommunications and Information Administration) first defined the minimum elements in 2021, and in July 2026 CISA (the U.S. Cybersecurity and Infrastructure Security Agency) published the [2026 Minimum Elements for an SBOM](https://www.cisa.gov/sites/default/files/2026-07/2026_cisa_sbom_minimum_elements_508c.pdf), which replaces them.
- Secure development baseline: The Secure Software Development Framework (SSDF, SP 800-218) from NIST (the U.S. National Institute of Standards and Technology) serves as the secure development baseline for federal procurement.
- Changes in federal procurement requirements: OMB (U.S. Office of Management and Budget) memorandum M-22-18 (2022) required companies selling software to federal agencies to self-attest to SSDF conformance. In January 2026, M-26-05 rescinded it, and each agency now decides on a risk basis whether to require an SBOM and in what form.

## 2. European Union (EU): Cyber Resilience Act (CRA)

Through the Cyber Resilience Act (CRA, Regulation (EU) 2024/2847), the EU has enacted into law security requirements spanning the entire lifecycle of digital products. It entered into force on December 10, 2024; the vulnerability and incident reporting obligations apply from September 11, 2026, and most other obligations apply from December 11, 2027.

### Key Provisions
- CE marking: In-scope products with digital elements can only be sold in the EU if they meet the essential cybersecurity requirements, pass a conformity assessment, and bear the CE mark. Most products are self-assessed by the manufacturer; some important and critical products require a third-party assessment.
- Defined security support period: Manufacturers must provide security updates throughout the expected product use period, which is, in principle, at least five years. If the expected use period is shorter than five years, the support period matches it (Regulation (EU) 2024/2847, Article 13 and Recital 60). In other words, five years is a baseline, not a cap.
- Vulnerability reporting obligation: On becoming aware of an actively exploited vulnerability or a severe security incident, the manufacturer must submit an early warning within 24 hours and a notification within 72 hours. The final report is due within 14 days after a corrective measure is available for an exploited vulnerability, and within one month after the notification for a severe incident. Reports go through the single reporting platform of ENISA (the EU Agency for Cybersecurity) to the coordinating CSIRT (Computer Security Incident Response Team) and ENISA (Regulation (EU) 2024/2847, Article 14).
- SBOM management: Manufacturers must identify and document (via an SBOM) the software components of their products.

## 3. South Korea: SW Supply Chain Security Guidelines

In step with the global trend, the South Korean government (the Ministry of Science and ICT, KISA, and the National Intelligence Service) released the "SW Supply Chain Security Guidelines 1.0" in May 2024 and is pursuing proof-of-concept initiatives. The latest materials are on the [KISA guidelines page](https://www.kisa.or.kr/2060204).

### Key Contents (based on v1.0)
- Recommendation to adopt SBOM: It is recommended that an SBOM be generated and utilized when developing and delivering software in both the public and private sectors.
- Supplier security activities: Suppliers are advised to build a secure development environment, generate and provide an SBOM, and inspect for security vulnerabilities.

SK Telecom's requirements in response to these regulatory trends are laid out in the [SK Telecom Supply Chain Security Policy](../policy/).

## Related Documents

- [Supply Chain Security Overview](../): Concepts and notable cases of software supply chain attacks
- [SK Telecom Supply Chain Security Policy](../policy/): The specific policy that SK Telecom requires of suppliers
- [Supplier Guide](/en/guide/supply-chain/for-suppliers/): Guidance on SBOM generation and submission for suppliers

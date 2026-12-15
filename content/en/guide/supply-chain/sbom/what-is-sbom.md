---
title: "SBOM Concept and Necessity"
linkTitle: "SBOM Concept"
weight: 1
type: docs
description: >
  Explains the definition of an SBOM as a software bill of materials and the three core purposes of adopting it (security, licensing, and management).
---

## Definition of an SBOM

An SBOM (Software Bill of Materials) is a formalized specification that describes the list of all components, libraries, modules, and so on that make up a piece of software, along with the dependency relationships among them. It applies the manufacturing concept of a BOM (Bill of Materials), used to manage a product's parts list, to software engineering.

```mermaid
graph LR
    P[Software Product]

    subgraph D1["Direct dependencies"]
      A[Library A v1.2.3]
      B[Library B v2.0.1]
      C[Library C v3.1.0]
    end

    subgraph D2["Transitive dependencies"]
      D[Library D v1.0.0]
      E[Library E v2.5.0]
    end

    P --> A
    P --> B
    P --> C
    A --> D
    B --> D
    B --> E

    classDef root fill:#F2F2F2,stroke:#171717,color:#171717,stroke-width:1.5px
    classDef direct fill:#D9F0E4,stroke:#00A651,color:#0A5A32,stroke-width:1.5px
    classDef trans fill:#EEDCF3,stroke:#68127A,color:#4A0D57,stroke-width:1.5px

    class P root
    class A,B,C direct
    class D,E trans
    style D1 fill:#F1FAF5,stroke:#00A651,stroke-width:1px,color:#0A5A32
    style D2 fill:#FAF4FB,stroke:#68127A,stroke-width:1px,color:#4A0D57
```

## Key Components of an SBOM

An SBOM document carries the following information.

- Component information: name, version, supplier, license
- Unique identifiers: standardized identifiers that pinpoint a component. Package URL (purl) is the most widely used (e.g., `pkg:maven/org.springframework/spring-core@5.3.20`)
- Dependency relationships: direct dependencies (used by the project itself) and transitive dependencies (what the direct dependencies depend on)
- Metadata: generation tool, generation time, author

For submissions to SK Telecom, which items are required and in what form is defined by the [Submission Requirements](/en/guide/supply-chain/for-suppliers/requirements/).

## Why Is It Needed?

An SBOM is not merely a document; it is core data for software transparency.

### 1. Rapid Identification of Security Vulnerabilities
When a new vulnerability is disclosed (e.g., the Log4j incident), you can immediately determine where in your services the affected library is being used. Without an SBOM, you would have to conduct an exhaustive inspection of every server and codebase one by one, and you would miss the golden window for response.

### 2. License Risk Management
Open source license violations can lead to legal disputes. Through an SBOM, you can identify all licenses included in a project and block, in advance, the use of incompatible licenses (e.g., combining GPL with commercial code).

### 3. Software Quality and Obsolescence Management
By identifying old and unsupported (EOL, End-of-Life) components, you can manage technical debt and maintain the health of your software.

Against this backdrop, regulations also call for SBOMs. The EU Cyber Resilience Act (CRA) requires manufacturers to draw up an SBOM, and in the United States federal agencies require SBOMs in procurement based on risk. See [Regulatory Trends](/en/guide/supply-chain/overview/regulations/) for details.

## Related Documents

- [SBOM Standards Comparison (SPDX vs CycloneDX)](../standards/)
- [Supplier Guide](/en/guide/supply-chain/for-suppliers/): How to generate and submit an SBOM

## References

- [CISA 2026 Minimum Elements for an SBOM](https://www.cisa.gov/sites/default/files/2026-07/2026_cisa_sbom_minimum_elements_508c.pdf) (replaces the 2021 NTIA document)
- [NTIA SBOM Minimum Elements (2021)](https://www.ntia.gov/files/ntia/publications/sbom_minimum_elements_report.pdf)
- [CISA SBOM Sharing Lifecycle](https://www.cisa.gov/sbom)
- [Linux Foundation: SBOM Guide](https://www.linuxfoundation.org/tools/the-state-of-software-bill-of-materials-sbom-and-cybersecurity-readiness/)

---
title: "Supplier SBOM Submission Guide"
linkTitle: "Supplier Guide"
weight: 1
type: docs
description: >
  An SBOM generation and submission guide for partner companies that supply software to SK Telecom.
---

To strengthen the transparency and security of its software supply chain, SK Telecom asks suppliers to submit an SBOM (Software Bill of Materials) for all software components and dependencies they deliver. This guide explains how suppliers can generate and submit an SBOM in a format that meets SK Telecom's security policy. For the background and principles behind this request, see the [SK Telecom Supply Chain Security Policy](/en/guide/supply-chain/overview/policy/).

## Quick Start: Six Steps to Submission

1. Check the accepted formats (CycloneDX JSON recommended) and required data fields in the [Submission Requirements](requirements/).
2. If you already run your own tool chain, generate the SBOM with it (see the open source tool guidance in [How to Generate an SBOM](creation-guide/)). If you do not have one yet, generate it with [BomLens](skt-scanner/).
3. If your delivery includes an OS, such as a server, a container image, or firmware with a built-in OS, follow the server delivery section of [How to Generate an SBOM](creation-guide/#server-delivery). Either generate the OS and application layers and submit them together, or, for a product that carries your own programs built from C/C++ and similar, scan once with a declaration file and submit one SBOM.
4. Verify PURLs (Package URL, a standard identifier for a package) and transitive dependency coverage with the [Validation Checklist](checklist/).
5. Check for known vulnerabilities. In the security report in the BomLens output folder (`_security.html`), or in the vulnerability tool you already use, look for Critical and High vulnerabilities and patch or mitigate them. If a patch is not possible, prepare a written justification. Ask the business unit representative for your contract about its form and the time allowed ([Supply Chain Security Policy](/en/guide/supply-chain/overview/policy/)).
6. Name the file and submit it following the [Submission Process](submission/).

If you supply commercial software or a finished product made by a third party and have no access to the source code, skip steps 2–3 and follow [Commercial Software](commercial-software/) to obtain the SBOM from the manufacturer and submit it. If your submission is rejected, check [Common Rejection Reasons](rejection-reasons/) for the cause and how to fix it.

## Scope of Application

All suppliers (including developers and resellers) that deliver the following types of software are subject to these guidelines.

*   Source code: Applications written in Java, Python, JavaScript, Go, C/C++, etc.
*   Container images: Docker images or OCI-compliant containers
*   Executables: Compiled binaries (.jar, .dll, .so) and libraries
*   Embedded systems: Firmware images, RootFS (an extracted root filesystem), device drivers
*   Servers: A system combining an OS (rootfs and installed packages) with an application
*   Commercial software and finished products: packaged software or appliances made by a third party (including reseller and distributor deliveries)


## SBOM Submission Process

We ask suppliers to follow the procedure below, from the time of contract through final delivery.

```mermaid
flowchart TD
    A[Contract Review] --> B["Software Development/Build"]
    B --> C{Choose how to generate}
    C -->|Use your own tool| E["Use open source tools<br>(cdxgen, Syft, etc.)"]
    C -->|Use SKT-provided tool| D[Use BomLens]
    C -->|Commercial finished product| K[Obtain the manufacturer's SBOM]
    D --> F["Data Validation (PURL Check)"]
    E --> F
    K --> F
    F --> L["Vulnerability Check and Remediation"]
    L --> G["Submit SBOM (Email/Designated channel)"]
    G --> H[SKT Security Review]
    H -->|Approved| I[Delivery Complete]
    H -->|Rejected| J[Remediate and Resubmit]
    J --> F

    classDef start fill:#F2F2F2,stroke:#171717,color:#171717,stroke-width:1.5px
    classDef proc fill:#ffffff,stroke:#c8c8c8,color:#171717,stroke-width:1px
    classDef decision fill:#FFF3CD,stroke:#E0A800,color:#5A4100,stroke-width:1.5px
    classDef good fill:#D9F0E4,stroke:#00A651,color:#0A5A32,stroke-width:1.5px
    classDef danger fill:#FDE1E7,stroke:#EA002C,color:#8A0019,stroke-width:1.5px
    classDef vendor fill:#FFF3CD,stroke:#E0A800,color:#5A4100,stroke-width:1.5px

    class A start
    class B,E,F,G,L proc
    class C,H decision
    class D,I good
    class J danger
    class K vendor

```


## Related Documents

- [SK Telecom Supply Chain Security Policy](/en/guide/supply-chain/overview/policy/): Background and principles of the mandatory SBOM submission policy
- [Global Regulatory Trends](/en/guide/supply-chain/overview/regulations/): Domestic and international regulatory landscape related to SBOM
</content>

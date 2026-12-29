---
title: "SBOM Submission Process"
linkTitle: "Submission Process"
weight: 6
type: docs
description: >
  Explains the submission channels for the prepared SBOM file, the email template, and the post-submission process.
---

## 1. Submission Unit

The submission unit is one delivered product. A product where several nodes form one cluster is no exception; you do not need one per node.

*   If all nodes have the same configuration, generate from a single representative node and submit that.
*   If the installed software differs by node role (for example a management node and a storage node), generate per role and submit them together.

One product may come with several SBOM files. A server generated as separate layers is submitted with the files as they are, not merged, and SK Telecom's system treats the documents registered against the same product version as a single combined list. Each file needs its own name, and a resubmission must reuse the same name. Name the files according to the [file naming rule](#file-naming-rule) below.

### File Naming Rule

Name the SBOM file in the form `{product name}_{version}_bom.json` (e.g. `myserver_1.0.0_bom.json`). Use the name and version you recorded for the SBOM's top-level component as the product name and version. For a format other than JSON, such as SPDX Tag-Value, change only the extension to match that format.

When you submit separate layers, add a suffix naming the layer to the product name so that each file has its own name.

| Layer | Example file name |
|----|--------------|
| OS | `myserver-os_1.0.0_bom.json` |
| Application | `myserver-app_1.0.0_bom.json` |

Reuse the same name on a resubmission. The SBOM document name is the identity of the scan, so a changed name leaves the previous submission in place and vulnerabilities you have already fixed keep being counted. A layer suffix is fine because it does not change on resubmission, but do not append a sequence number for the submission round.

BomLens builds a file name in this form automatically from the `--project` and `--version` values. For tool-specific steps, see the submit each layer section of [How to Generate an SBOM](../creation-guide/#submit-each-layer).

## 2. When to Submit
*   At initial delivery after concluding a software contract
*   When delivering a new version whose components have changed, including patch releases
*   When a regular submission schedule specified in the contract arrives

## 3. How to Submit

The SBOM file is submitted to SK Telecom's business unit and security team representatives via email (or a channel designated by the representative).

- Email subject: `[SBOM Submission] SupplierName_ProjectName_Version`
- Attachment: Only the SBOM file whose name ends in `_bom.json` in the output folder, one per layer if you generated layers. Reports such as `_security.json` and `_conformance.json` are not SBOMs, so do not attach them, and do not send the whole output folder as an archive. (Password-protected archive files are not allowed)

Required information in the body:

1. Delivery contract number
2. Representative information (name, department, contact)
3. Project information (system name, detailed version)
4. Tool used and its version (e.g., BomLens, cdxgen)
5. If a vendor binary, or a component with no file of its own (for example a HAL compiled into the firmware), has no PURL you can give, the component name and the reason (see [Submission Requirements](../requirements/#5-first-party-components))

## 4. Post-Submission Validation and Actions

The submitted SBOM is registered in TOSCA, the internal open source and SBOM management system, and then validated according to the procedure below. TOSCA is an internal system, so suppliers do not need access to it.

| Stage | Description |
| --- | --- |
| Format validation | Check for missing required fields. Notify of rejection if not met |
| Security vulnerability analysis | Automatically analyze whether Critical/High severity vulnerabilities are detected |
| Action request | Request a patch plan or a written justification when serious vulnerabilities are found |

The validation results and action requests are communicated to the supplier and the security team representative through the business unit representative.

## Contact

For SBOM submissions and action requests, contact the business unit representative for your contract. For questions about this guide or how to generate an SBOM, write to [opensource@sktelecom.com](mailto:opensource@sktelecom.com).

## Related Documents

* [Validation Checklist](../checklist/): Essential items to verify before submission
* [Common Rejection Reasons](../rejection-reasons/): Identifying causes and remediating after a rejection
* [Submission Requirements](../requirements/): SBOM format and required data fields
* [Supplier Guide Home](/en/guide/supply-chain/for-suppliers/): View the full process flow
</content>

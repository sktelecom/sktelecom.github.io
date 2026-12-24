---
title: "BomLens"
linkTitle: "Generate with BomLens"
weight: 3
type: docs
description: >
  Explains how to generate an SBOM that meets SK Telecom policy using BomLens.
---

## BomLens

BomLens is an open source tool that lets suppliers generate deliverables that meet SK Telecom policy in a Docker environment. You do not need to install per-language tools locally; it analyzes multiple languages and produces a CycloneDX (JSON) deliverable.

This page covers only the deliverables and the pre-submission check. For installation, how to run it, the full set of options, and the web UI, the BomLens documentation below is the authoritative source. This guide assumes BomLens v1.17.0 or later, so use the [latest release](https://github.com/sktelecom/bomlens/releases/latest).

> [github.com/sktelecom/bomlens](https://github.com/sktelecom/bomlens)
>
> Bug reports, feature suggestions, and Pull Request contributions are welcome.

## Deliverables Generated

A run generates the following deliverables by default in a `{project}_{version}/` subfolder. The file you submit is the one SBOM whose name ends in `_bom.json`; the rest are for your own review. `--all` also writes an SPDX 2.3 copy. `--no-report` leaves out the notice, the security report and the open source risk analysis report, so do not add it to a scan you intend to submit.

| Deliverable | File | Purpose |
|--------|------|------|
| SBOM | `{project}_{version}_bom.json` | CycloneDX 1.6 component specification (the file you submit) |
| Open Source Notice | `{project}_{version}_NOTICE.{txt,html}` | Notice document for fulfilling license obligations |
| Security Report | `{project}_{version}_security.{json,md,html}` | Known vulnerabilities, for the check before delivery |
| Open Source Risk Analysis Report | `{project}_{version}_risk-report.{md,html}` | Aggregation of license and vulnerability risks |
| Conformance Report | `{project}_{version}_conformance.{json,md,html}` | Whether the submission quality criteria are met, and what is missing |

The conformance report comes from the same checks BomLens applies to a submitted SBOM, so you can use it as is for the pre-submission check. Add `--conformance-profile skt-submission` to the generation command to check against SK Telecom's review criteria (100% PURL coverage, no `pkg:generic`). Without this option the report uses looser default criteria, so always add it to a scan you intend to submit. In the desktop app and the web UI, open **Output format** in the scan settings and set **Conformance profile** to SKT submission ([Submitting an SBOM you made](https://sktelecom.github.io/bomlens/guides/supplier-sbom/)).

```bash
# --target is the source folder to scan. Without it, the current folder is scanned
./scripts/bomlens.sh --project myserver --version 1.0.0 \
  --target /path/to/app-source \
  --conformance-profile skt-submission --generate-only
```

On Windows, replace `./scripts/bomlens.sh` with `scripts\bomlens.bat` and run it on one line (Git Bash is required).

```bat
scripts\bomlens.bat --project myserver --version 1.0.0 --target C:\work\app-source --conformance-profile skt-submission --generate-only
```

When the run ends, check that the `Components:` count at the end is about the size you expect. If it is zero or far too small, `--target` may be wrong. With no components at all, the check against the submission criteria fails. It can still pass when only some were found, so check the count as well as the result.

See whether the SBOM passes in the conformance report made along with it, or on the web UI's conformance screen; you do not need to check it again. If you do re-check an existing SBOM with `--analyze`, give it a different output folder with `-o`. If you run it with the same output folder, `--project`, and `--version`, the input SBOM file is treated as an earlier result and deleted. If you declared first-party components, see the note in the [Validation Checklist](../checklist/#bomlens-automated-validation-recommended).

```bash
./scripts/bomlens.sh --analyze myserver_1.0.0/myserver_1.0.0_bom.json --project myserver --version 1.0.0 \
  --conformance-profile skt-submission -o check --generate-only
```

## Getting Started

BomLens runs on Docker, so Docker Engine 20.10 or later is required. For installation and your first SBOM, follow [Getting started](https://sktelecom.github.io/bomlens/start/first-scan/); if you are not comfortable with the command line, see [Getting started without the command line](https://sktelecom.github.io/bomlens/start/no-cli/) for the installer app and the web UI. Until you submit, we recommend using the `--generate-only` option so files are created only locally.

## Learn More

The authoritative source for using the tool is the repository documentation.

| Topic | Document |
|------|------|
| Installation, first SBOM, web UI | [Getting started](https://sktelecom.github.io/bomlens/start/first-scan/) |
| Full options, by language, CI/CD | [CLI reference](https://sktelecom.github.io/bomlens/reference/cli/) |
| Scenarios by input form | [Input scenarios](https://sktelecom.github.io/bomlens/guides/by-input/) |
| Notice & security reports | [Reports guide](https://sktelecom.github.io/bomlens/guides/reports/) |
| Server (OS + application) delivery | [Server delivery guide](https://sktelecom.github.io/bomlens/guides/server-delivery/) |
| Linux server or device (distribution + your own programs) delivery | [Linux device SBOM guide](https://sktelecom.github.io/bomlens/guides/linux-device/) |

## Next Steps

After generating the SBOM, verify the file with the [Validation Checklist](../checklist/) and submit it following the [Submission Process](../submission/). For the required data fields, see the [Submission Requirements](../requirements/); to use tools such as cdxgen or Syft directly instead of the SKT tool, see [How to Generate an SBOM](../creation-guide/).

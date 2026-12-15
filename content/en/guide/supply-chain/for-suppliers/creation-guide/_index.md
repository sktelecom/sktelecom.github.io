---
title: "Generating an SBOM with Open Source Tools"
linkTitle: "How to Generate an SBOM"
weight: 2
type: docs
description: >
  Explains how to generate an SBOM for each environment using general-purpose open source tools.
aliases:
  - /guide/supply-chain/for-suppliers/server-delivery/
---

> If you already run your own tool chain, generate the SBOM with it and use the Tool Selection Guide below to fill any gaps. If you do not have one yet, [BomLens](../skt-scanner/) alone can scan source code, container images, server rootfs, executables, and firmware, and it only needs Docker.

## Tool Selection Guide

```mermaid
graph TD
    A{{"Classify the supplied software"}}

    subgraph G1["Software delivery"]
      direction LR
      T1["Source code / app<br>(e.g., OSS/BSS, portals, middleware)"]
      T2["Executable / library<br>(e.g., .jar, .dll, .so)"]
      T3["Firmware with no OS<br>(e.g., bare-metal / RTOS devices)"]
    end

    subgraph G2["Delivery including an OS (e.g., Linux)"]
      direction LR
      T4["Container image<br>(e.g., CNF, containerized network function)"]
      T5["Server / VM image<br>(e.g., VNF, server appliance)"]
      T6["Firmware with an embedded OS<br>(e.g., base stations, routers, OLT/ONT, set-top boxes)"]
    end

    %% Left: source-code scan with an inner box
    subgraph M1["Scan the source code"]
      M1_Sub["BomLens or cdxgen"]
    end

    %% Right: source + OS image scan with inner boxes (stacked vertically)
    subgraph M2["Scan source + OS image"]
      direction TB
      M2_Top["OS (e.g., Linux) scan<br>(BomLens or Syft/Trivy;<br>BomLens for firmware with an embedded OS)"]
      M2_Bottom["Source code scan<br>(BomLens or cdxgen)"]
    end

    A --> G1
    A --> G2
    
    %% Connect only to the group borders (one arrow per box)
    G1 --> M1
    G2 --> M2
    
    %% Groups flow to the next step
    M1 --> P(["Submit the SBOM"])
    M2 --> P

    classDef start fill:#F2F2F2,stroke:#171717,color:#171717,stroke-width:1.5px
    classDef typebox fill:#ffffff,stroke:#c8c8c8,color:#171717,stroke-width:1px
    classDef submit fill:#F2F2F2,stroke:#171717,color:#171717,stroke-width:1.5px
    
    %% White inner-box styles (left/right border colors)
    classDef subwhite_left fill:#ffffff,stroke:#00A651,color:#171717,stroke-width:1px
    classDef subwhite_right fill:#ffffff,stroke:#68127A,color:#171717,stroke-width:1px

    class A start
    class T1,T2,T3,T4,T5,T6 typebox
    class M1_Sub subwhite_left
    class M2_Top,M2_Bottom subwhite_right
    class P submit

    style G1 fill:#F1FAF5,stroke:#00A651,stroke-width:1px,color:#0A5A32
    style G2 fill:#FAF4FB,stroke:#68127A,stroke-width:1px,color:#4A0D57
    
    %% Outer group boxes keep their fill and border colors
    style M1 fill:#D9F0E4,stroke:#00A651,stroke-width:1px,color:#0A5A32
    style M2 fill:#EEDCF3,stroke:#68127A,stroke-width:1px,color:#4A0D57

```

Source code and apps, executables or libraries, and firmware with no OS are all scanned from the source code you developed with [BomLens](../skt-scanner/) or cdxgen. Scanning a finished binary directly yields no package manager metadata, so purls are omitted and the SBOM is rejected.

When you ship an OS or base image as part of the delivery (a container image, a server, or firmware with an embedded OS), split it into two layers, scan each, and submit them together. Scan the image or rootfs as delivered with BomLens or Syft/Trivy for the OS layer, and the source code (the app layer) with BomLens or cdxgen. For firmware with an embedded OS, scan the firmware file or the OS-area folder with BomLens for the OS layer. The per-layer commands and the file naming rule are in [Server delivery](#server-delivery) below.

If you supply commercial software or a finished product made by a third party and have no access to the source code, obtain the SBOM from the manufacturer instead of scanning. See [Commercial Software](../commercial-software/).

## Major Tools

### BomLens (provided by SK Telecom)

BomLens is an SBOM generation tool built by SK Telecom. It scans source code, container images, server rootfs, executables, and firmware with a single Docker container, instead of installing the open source tools below individually. It also includes features tuned for SK Telecom's submission criteria, such as automatically filling in the top-level component name and self-checking the SBOM (a conformance report) before submission.

Before submission, verify against SK Telecom's own review criteria (100% PURL coverage and more) with the `--conformance-profile skt-submission` option. See the [Validation Checklist](../checklist/) for details. If a scan errors out or the result looks wrong, check [Common Rejection Reasons](../rejection-reasons/) for a similar case first.

- Usage: [BomLens](../skt-scanner/) (on Windows, use `scripts\scan-sbom.bat` or the desktop app instead of `scan-sbom.sh`; installation is covered on that page too)
- GitHub: [https://github.com/sktelecom/bomlens](https://github.com/sktelecom/bomlens)

If BomLens does not cover your case, or you prefer to combine open source tools directly, see below.

### cdxgen (source code analysis)

Automatically analyzes projects in various languages such as Java, Python, Node.js, and Go, and generates an SBOM in CycloneDX format.

- Official documentation: [https://cdxgen.github.io/cdxgen](https://cdxgen.github.io/cdxgen)
- GitHub: [https://github.com/CycloneDX/cdxgen](https://github.com/CycloneDX/cdxgen)
- Supported languages: Java (Maven/Gradle), Python, Node.js, Go, Ruby, PHP, Rust, .NET, C/C++, etc.

> cdxgen statically parses lockfiles and manifests. For accurate results, run it when dependencies are installed or resolved (a lockfile is present, or after a build). Scanning pure source without resolved dependencies may omit some components or purls.

### Syft (container image and binary analysis)

Analyzes built container images and build artifacts that include package manager metadata to identify both OS packages and application libraries. Supports CycloneDX and SPDX formats.

- Official documentation: [https://github.com/anchore/syft](https://github.com/anchore/syft)
- Recommended analysis targets: built Docker images, OCI images, tar files

{{% alert title="Warning: Do not scan installation directories or collections of raw files (PURL omission causes full rejection)" color="danger" %}}
If you use `syft dir:` mode to scan an installation directory or a collection of binaries that has no
package manager metadata (`package.json`, `go.mod`, `*.jar`, RPM/DEB package DB, etc.), Syft cannot
identify the ecosystem and produces an **SBOM with empty PURLs**. Because SK Telecom's system maps
vulnerabilities by PURL, such an SBOM fails matching entirely and is rejected.

For a real case rejected this way, see [Common Rejection Reasons](../rejection-reasons/).

Run Syft against the following targets.

```bash
# Recommended: scan a built image (PURL and ecosystem identified automatically)
syft <image-name>:<tag> -o cyclonedx-json=sbom.json

# Not recommended: scan an installation directory or raw files without a package DB (rejected due to missing PURL)
# (A rootfs root with a package DB is fine; see the server delivery section below.)
syft dir:/root/nag_pkg   # without package manager metadata, PURL count becomes 0
```

Immediately after generation, be sure to check the PURL count. See the [Validation Checklist](../checklist/) for how to verify.
{{% /alert %}}

### Trivy (container image analysis)

An all-in-one tool that can perform container image analysis and vulnerability scanning together.

- Official documentation: [https://trivy.dev/](https://trivy.dev/)
- GitHub: [https://github.com/aquasecurity/trivy](https://github.com/aquasecurity/trivy)

{{% alert title="Security Warning: Trivy Supply Chain Attack Incident (2026)" color="danger" %}}
In March 2026, a supply chain attack occurred in which an attacker re-pointed existing release tags
of `aquasecurity/trivy` to inject malware. **The GitHub release v0.69.4 (3/19) and the DockerHub images
v0.69.5 and v0.69.6 (3/22) have been confirmed as compromised, so please stop using them.**

To use Trivy safely, follow these principles.

- **GitHub Actions**: Use a pinned commit SHA or a verified version tag instead of mutable tags (`@master`, `@latest`, `@v1`, etc.).

  ```yaml
  # Recommended: pin to a verified version
  - uses: aquasecurity/trivy-action@0.35.0
  # Safer: pin to a commit SHA
  - uses: aquasecurity/trivy-action@<commit-sha>
  ```

- **Docker images**: Specify a particular version tag, or pin to an image digest (`@sha256:...`).

  ```bash
  docker run aquasecurity/trivy:<verified-version> image <target-image>
  ```

- **Security advisory**: See Trivy's [security advisory (GHSA-69fq-xp46-6x23)](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23) for the details and scope of this incident.

This incident shows that if you do not pin versions when adopting an open source tool, you can be exposed to a supply chain attack at any time. Always specify the version of every external tool and verify its integrity before use.
{{% /alert %}}

### Language-Specific Dedicated Plugins

Using a build tool plugin lets you extract more accurate dependency information.

| Language/Build Tool | Plugin/Tool | Official Documentation |
|---|---|---|
| Java (Maven) | cyclonedx-maven-plugin | [Link](https://github.com/CycloneDX/cyclonedx-maven-plugin) |
| Java (Gradle) | cyclonedx-gradle-plugin | [Link](https://github.com/CycloneDX/cyclonedx-gradle-plugin) |
| Python | cyclonedx-bom | [Link](https://github.com/CycloneDX/cyclonedx-python) |
| Node.js | @cyclonedx/cyclonedx-npm | [Link](https://github.com/CycloneDX/cyclonedx-node-npm) |
| Go | cyclonedx-gomod | [Link](https://github.com/CycloneDX/cyclonedx-gomod) |

## Server Delivery

This applies when you deliver something that includes an OS or base image (a server, a container image, or firmware with an embedded OS). Generate each of the two layers and submit them together.

| Layer | Target | Symptom if missing |
|----|------|--------------|
| OS | The operating system and every installed package (for example RHEL and every package in the rpm database) | OS vulnerabilities omitted |
| Application | The delivered application and its package manager dependencies (direct and transitive) | App dependencies omitted |

### Scan the two layers separately

For the OS layer, target the server's rootfs (the extracted root filesystem) or its container image. Syft reads the package database (rpm/dpkg/apk) and identifies every installed package with a real purl (`pkg:rpm/...`). The target must be the state delivered after the build, not the original base image you received, because it must include the OS packages installed during the build. Scanning a folder that only holds unpacked installation files with no package database yields empty purls and is rejected.

The target must be the root of the rootfs. Point Syft at a subdirectory and it still reads the package database, but it cannot determine the distribution. Syft takes the distribution from `/etc/os-release` inside the target and writes it into each purl. A correct result looks like `pkg:rpm/redhat/bind@9.11.36-16.el8_10.6`, with the distribution between the type and the package name. When that slot is empty, the SBOM passes format validation but SK Telecom's system cannot identify the packages, so every OS package fails to match and the submission is rejected. Confirm that this file is present in the target before you scan.

{{% alert title="Warning: do not point --target at a release folder that only wraps the rootfs" color="warning" %}}
Point `--target` at the rootfs folder itself. If your delivery has the rootfs nested one level inside a release folder, like `release-20260919/rootfs/`, and you point `--target` at that release folder, BomLens 1.13.2 and earlier do not recognize it as a rootfs. They silently fall back to a plain source scan and produce an SBOM with almost no components. From 1.13.3 on, if a folder that is not a source tree directly holds one rootfs or firmware image, BomLens scans it with a notice; if it holds several, BomLens stops and prints the `--target` to use for each. If you see that message, run it again with the target shown. You can also compress the whole release folder as a `.tar.gz` or `.zip` (an archive is searched a level or two deep automatically, so a nested rootfs inside it is still found).
{{% /alert %}}

```bash
# First confirm the target carries distribution information
cat /path/to/server-rootfs/etc/os-release

# With BomLens (point it at the rootfs directory directly; it also fills in the top-level component name)
./scan-sbom.sh --project myserver-os --version 1.0.0 --target /path/to/server-rootfs --generate-only

# To use an open source tool directly instead: against a rootfs directory
syft dir:/path/to/server-rootfs -o cyclonedx-json=myserver-os_1.0.0_bom.json

# If the server is packaged as a container image (BomLens takes the image name as the target directly)
./scan-sbom.sh --project myserver-os --version 1.0.0 --target myserver:7 --generate-only
syft myserver:7 -o cyclonedx-json=myserver-os_1.0.0_bom.json
```

For the application layer, scan the application source after the build is complete. With a package manager (Maven, npm, pip, Go modules, Conan, and so on), transitive dependencies are resolved automatically.

```bash
cd /path/to/app-source
cdxgen -o myserver-app_1.0.0_bom.json

# Or with BomLens
./scan-sbom.sh --project myserver-app --version 1.0.0 --target /path/to/app-source --generate-only
```

The OS-layer scan sometimes picks up dependencies installed as files, such as Python or Node.js packages. Generate the application layer anyway. A C/C++ application that vendors its libraries into the source is not identified by the OS-layer scan at all.

{{% alert title="Scanning only the application source drops the OS packages entirely" color="warning" %}}
Server deliveries repeatedly arrive with only the application source tree scanned. In that case not a single installed rpm package is included, so upgrading the OS never shows up in the SBOM. Confirm that you generated both layers.
{{% /alert %}}

### Firmware with an embedded OS (base stations, routers, and similar)

Firmware that embeds an OS, such as a base station, router, OLT/ONT, or set-top box, follows the same two-layer structure above. The OS layer, however, must not be produced the server way (scanning the rootfs with Syft or Trivy). An embedded device usually has no package database, so that produces an SBOM in which almost no open source is identified. Produce the OS layer with BomLens 1.13.9 or later as follows.

Point the scan at the firmware file you install on the device, or at the OS-area folder (rootfs) produced by your build. Use whichever you have; the result is the same. Submit only the generated `mydevice-os_1.0.0_bom.json`. The notice, security report, and other files created in the same folder are for your own review.

```bash
# Scanning the firmware file
./scan-sbom.sh --project mydevice-os --version 1.0.0 --target /path/to/firmware.bin --firmware --generate-only

# Scanning the OS-area folder
./scan-sbom.sh --project mydevice-os --version 1.0.0 --target /path/to/rootfs --firmware --generate-only
```

If you build with Yocto, point the scan at the finished build directory instead. BomLens reads the installed packages and their exact versions from the build records, so the result is more accurate.

```bash
./scan-sbom.sh --project mydevice-os --version 1.0.0 --target /path/to/yocto-build --generate-only
```

If the firmware is encrypted or in a format BomLens cannot unpack, contact your SK Telecom representative.

If a separate application runs on top of an embedded Linux, scan its source the same way as the "application layer" above. If the firmware image already bundles the application, the OS-layer scan alone may be enough.

#### When some components have no version

A firmware scan may find the name of an open source component but not its version. A component without a version cannot be checked for vulnerabilities, so SK Telecom may ask you to fill in versions. In that case, write the version actually shipped in the product into `mydevice-os_1.0.0_component-versions.template.csv`, created along with the scan, and scan the same target again. If you cannot give a version, leave it empty and give a reason: `own-code` (your own code), `not-open-source` (not open source), or `version-unknown` (cannot be confirmed).

```
name,version,reason
net-snmp,5.7.1,
libradius,,own-code
```

```bash
./scan-sbom.sh --project mydevice-os --version 1.0.0 --target /path/to/firmware.bin --firmware \
  --component-versions mydevice-os_1.0.0_component-versions.template.csv --generate-only
```

### Submit each layer

Submit the per-layer SBOMs as they are, without merging them. SK Telecom's system registers each SBOM document as one scan unit and treats the documents registered against the same product version as a single combined list. The layers may even use different formats.

Each file needs its own name, and a resubmission must reuse the same name. The SBOM document name is the identity of the scan, so a changed name leaves the previous submission in place and vulnerabilities you have already fixed keep being counted. A suffix naming the layer is safe because it does not change on resubmission, but do not append a sequence number for the submission round.

| Layer | Example file name |
|----|--------------|
| OS | `myserver-os_1.0.0_bom.json` |
| Application | `myserver-app_1.0.0_bom.json` |

The layer is distinguished by a suffix on the `--project` value (`-os`, `-app`). BomLens always produces `{project name}_{version}_bom.json`, so give each layer a different `--project` (e.g. `myserver-os`, `myserver-app`) when generating both with BomLens. Running it twice with the same name produces the same file name, so the later run overwrites the earlier one's output. When you generate a layer directly with cdxgen or Syft, match its output file name to the same convention (e.g. `-o myserver-app_1.0.0_bom.json`).

Record the same value as the leading part of the file name (`{name}_{version}`) for the top-level component name (`metadata.component.name` in CycloneDX, `name` in SPDX JSON, `DocumentName` in SPDX Tag-Value). BomLens fills this in automatically from `--project`/`--version`, so you do not need to edit it by hand. That value is the identifier that must be unique across all submissions. See the metadata section of [Submission Requirements](../requirements/#matching-the-file-name) for details.

For how to decide the submission unit for a product with several nodes, such as a cluster, see the submission unit section of [Submission Procedure](../submission/).

## Common Precautions

Verify the following before using a tool.

- Transitive dependency inclusion: Generate the SBOM after the build (package installation) is complete so that transitive dependencies are included. Missing dependencies are grounds for rejection; for the per-language build commands to run first, see the dependency scope section of the [Submission Requirements](../requirements/).
- PURL inclusion: Verify that the generated SBOM includes a `purl` field for every component. SK Telecom's system maps vulnerabilities based on PURL. For the verification commands and the regeneration procedure, see the [Validation Checklist](../checklist/).
- Output format: CycloneDX JSON format is recommended. (Use `-o cyclonedx-json` or an equivalent option)
- Project information: Verify that the metadata accurately records the name and version of the delivered project.

## Related Documents

- [Submission Requirements](../requirements/): The required data fields that must be included in the SBOM
- [Validation Checklist](../checklist/): Items to verify before submission
- [BomLens](../skt-scanner/): SK Telecom's SBOM generation tool
</content>

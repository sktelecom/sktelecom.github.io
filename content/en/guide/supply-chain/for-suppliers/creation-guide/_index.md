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

> If you already run your own tool chain, generate the SBOM with it and use the Tool Selection Guide below to fill any gaps. If you do not have one yet, [BomLens](../skt-scanner/) alone can scan source code, container images, a server rootfs (extracted root filesystem), and firmware, and it only needs Docker.

## Tool Selection Guide

{{< inline-svg "tool-selection.svg" >}}

Source code and apps, executables or libraries, and firmware with no OS are all scanned from the source code you developed with [BomLens](../skt-scanner/) or cdxgen. Scanning a finished binary directly yields no package manager metadata, so purls are omitted and the SBOM is rejected. BomLens can also scan an executable directly, but that is for your own review; make the SBOM you submit from the source code.

When you ship an OS or base image as part of the delivery (a container image, a server, or firmware with an embedded OS), split it into two layers, scan each, and submit them together. Scan the image or rootfs as delivered with BomLens or Syft/Trivy for the OS layer, and the source code (the app layer) with BomLens or cdxgen. For firmware with an embedded OS, scan the firmware file or the OS-area folder with BomLens for the OS layer. For a product that carries your own programs, built from C/C++ and similar, on a Linux distribution, scan once with a declaration file and submit one SBOM instead of two layers. How to choose, the per-layer commands and the file naming rule are in [Server delivery](#server-delivery) below.

If you supply commercial software or a finished product made by a third party and have no access to the source code, obtain the SBOM from the manufacturer instead of scanning. See [Commercial Software](../commercial-software/).

## Major Tools

### BomLens (provided by SK Telecom)

BomLens is an SBOM generation tool built by SK Telecom. It scans source code, container images, server rootfs, and firmware with a single Docker container, instead of installing the open source tools below individually. It also includes features tuned for SK Telecom's submission criteria, such as automatically filling in the top-level component name and self-checking the SBOM (a conformance report) before submission.

Before submission, verify against SK Telecom's own review criteria (100% PURL coverage and more) with the `--conformance-profile skt-submission` option. See the [Validation Checklist](../checklist/) for details. If a scan errors out or the result looks wrong, check [Common Rejection Reasons](../rejection-reasons/) for a similar case first.

- Usage: [BomLens](../skt-scanner/) (on Windows, use `scripts\bomlens.bat` or the desktop app instead of `bomlens.sh`; installation is covered on that page too)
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

Generate a CycloneDX SBOM as shown below. Following the security warning below, run a verified version pinned in place.

```bash
# Container image
trivy image --format cyclonedx --output raw.json myserver:7

# Server rootfs (point at the root of the rootfs)
trivy rootfs --format cyclonedx --output raw.json /path/to/server-rootfs

# Make the top-level component name and version match the file name
jq '.metadata.component.name="myserver-os" | .metadata.component.version="1.0.0"' \
  raw.json > myserver-os_1.0.0_bom.json
```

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

This applies when you deliver something that includes an OS or base image (a server, a container image, or firmware with an embedded OS). Choose the method by the applications in the product.

| Product | Method | SBOMs to submit |
|------|------|------|
| Applications that use a package manager, such as Java, Node.js or Python | [Scan the two layers separately](#scan-the-two-layers-separately) | Two: the OS layer and the application layer |
| Your own programs, built from C/C++ and similar, on a Linux distribution | [Scan once with a declaration file](#a-product-with-your-own-programs-on-a-linux-distribution-server-or-device) | One |

If the product has both, submit the SBOM scanned with the declaration file together with an SBOM for the applications that use a package manager. When you split by layer, the target of each layer is as follows.

| Layer | Target | Symptom if missing |
|----|------|--------------|
| OS | The operating system and every installed package (for example RHEL and every package in the rpm database) | OS vulnerabilities omitted |
| Application | The delivered application and its package manager dependencies (direct and transitive) | App dependencies omitted |

### Scan the two layers separately

For the OS layer, target the server's rootfs (the extracted root filesystem) or its container image. Syft reads the package database (rpm/dpkg/apk) and identifies every installed package with a real purl (`pkg:rpm/...`). The target must be the state delivered after the build, not the original base image you received, because it must include the OS packages installed during the build. Scanning a folder that only holds unpacked installation files with no package database yields empty purls and is rejected.

The target must be the root of the rootfs. Point Syft at a subdirectory and it still reads the package database, but it cannot determine the distribution. Syft takes the distribution from `/etc/os-release` inside the target and writes it into each purl. A correct result looks like `pkg:rpm/redhat/bind@9.11.36-16.el8_10.6`, with the distribution between the type and the package name. When that slot is empty, the SBOM passes format validation but SK Telecom's system cannot identify the packages, so every OS package fails to match and the submission is rejected. Confirm that this file is present in the target before you scan.

{{% alert title="Warning: do not point --target at a release folder that only wraps the rootfs" color="warning" %}}
Point `--target` at the rootfs folder itself. If your delivery has the rootfs nested one level inside a release folder, like `release-20260919/rootfs/`, and you point `--target` at that release folder, BomLens scans the rootfs or firmware image with a notice when a folder that is not a source tree directly holds just one; if it holds several, BomLens stops and prints the `--target` to use for each. If you see that message, run it again with the target shown. You can also compress the whole release folder as a `.tar.gz` or `.zip` (an archive is searched a level or two deep automatically, so a nested rootfs inside it is still found).
{{% /alert %}}

```bash
# First confirm the target carries distribution information
cat /path/to/server-rootfs/etc/os-release

# With BomLens (point it at the rootfs directory directly; it also fills in the top-level component name)
./scripts/bomlens.sh --project myserver-os --version 1.0.0 --target /path/to/server-rootfs \
  --conformance-profile skt-submission --generate-only

# To use an open source tool directly instead: against a rootfs directory
syft dir:/path/to/server-rootfs --source-name myserver-os --source-version 1.0.0 \
  -o cyclonedx-json=myserver-os_1.0.0_bom.json

# If the server is packaged as a container image (BomLens takes the image name as the target directly)
./scripts/bomlens.sh --project myserver-os --version 1.0.0 --target myserver:7 \
  --conformance-profile skt-submission --generate-only
syft myserver:7 --source-name myserver-os --source-version 1.0.0 \
  -o cyclonedx-json=myserver-os_1.0.0_bom.json
```

For the application layer, scan the application source after the build is complete. With a package manager (Maven, npm, pip, Go modules, Conan, and so on), transitive dependencies are resolved automatically.

```bash
cd /path/to/app-source
cdxgen -o raw.json
# Make the top-level component name and version match the file name
jq '.metadata.component.name="myserver-app" | .metadata.component.version="1.0.0"' \
  raw.json > myserver-app_1.0.0_bom.json

# Or with BomLens
./scripts/bomlens.sh --project myserver-app --version 1.0.0 --target /path/to/app-source \
  --conformance-profile skt-submission --generate-only
```

The OS-layer scan sometimes picks up dependencies installed as files, such as Python or Node.js packages. Generate the application layer anyway. A C/C++ application that vendors its libraries into the source is not identified by the OS-layer scan. Find and list those libraries as described in [Submission Requirements](../requirements/#36-libraries-included-as-source).

{{% alert title="Scanning only the application source drops the OS packages entirely" color="warning" %}}
Server deliveries repeatedly arrive with only the application source tree scanned. In that case not a single installed rpm package is included, so upgrading the OS never shows up in the SBOM. Confirm that you generated both layers.
{{% /alert %}}

### Firmware with an embedded OS (base stations, routers, and similar)

Firmware that embeds an OS, such as a base station, router, OLT/ONT, or set-top box, follows the same two-layer structure above. The OS layer, however, must not be produced the server way (scanning the rootfs with Syft or Trivy). An embedded device usually has no package database, so that produces an SBOM in which almost no open source is identified. Produce the OS layer with BomLens as follows.

Point the scan at the firmware file you install on the device, or at the OS-area folder (rootfs) produced by your build. Use whichever you have; the result is the same. Of the files in the output folder, `mydevice-os_1.0.0_bom.json` is the one to submit for the OS layer. If the product has applications that use a package manager, generate the application layer too and submit them together. If it has your own programs built from C/C++ and similar, [scan once with a declaration file](#a-product-with-your-own-programs-on-a-linux-distribution-server-or-device) as described below instead. The notice, security report, and other files created in the same folder are for your own review.

```bash
# Scanning the firmware file
./scripts/bomlens.sh --project mydevice-os --version 1.0.0 --target /path/to/firmware.bin --firmware \
  --conformance-profile skt-submission --generate-only

# Scanning the OS-area folder
./scripts/bomlens.sh --project mydevice-os --version 1.0.0 --target /path/to/rootfs --firmware \
  --conformance-profile skt-submission --generate-only
```

If you build with Yocto, point the scan at the finished build directory instead. BomLens reads the installed packages and their exact versions from the build records, so the result is more accurate.

```bash
./scripts/bomlens.sh --project mydevice-os --version 1.0.0 --target /path/to/yocto-build \
  --conformance-profile skt-submission --generate-only
```

If the firmware is encrypted or in a format BomLens cannot unpack, contact your SK Telecom representative.

#### When some components have no version

A firmware scan may find the name of an open source component but not its version. A component without a version cannot be checked for vulnerabilities, so SK Telecom may ask you to fill in versions. In that case, write the version actually shipped in the product into `mydevice-os_1.0.0_component-versions.template.csv`, created along with the scan, and scan the same target again. If you cannot give a version, leave it empty and give a reason: `own-code` (your own code), `not-open-source` (not open source), or `version-unknown` (cannot be confirmed).

```
name,version,reason
net-snmp,5.7.1,
libradius,,own-code
```

```bash
./scripts/bomlens.sh --project mydevice-os --version 1.0.0 --target /path/to/firmware.bin --firmware \
  --component-versions mydevice-os_1.0.0/mydevice-os_1.0.0_component-versions.template.csv \
  --conformance-profile skt-submission --generate-only
```

### A product with your own programs on a Linux distribution (server or device)

For a server or device that runs a Linux distribution such as Debian, Ubuntu, RHEL or a Yocto build with your own daemons on top (for example `/usr/sbin/telcod`), an OS-layer scan alone is not enough, even when the delivered image holds every program. The distribution's packages are identified from the package database, but your programs belong to no package and do not appear in the SBOM. The same goes for open source compiled into them, such as a copy of zlib kept in the source tree.

Write your programs and the open source inside them in a declaration file, and pass it with `--components` when you scan the firmware image, the root filesystem (a folder or a tar file) or the container image you deliver. Give each program's path inside the delivered filesystem in `bomlens:artifact` (for example `usr/sbin/telcod`). This one scan puts the distribution's packages, the kernel, your programs, the open source inside them and the libraries they load into one SBOM. Leave out `--firmware` in the command below when the target is not a firmware image.

```bash
./scripts/bomlens.sh --project mydevice --version 1.0.0 --target /path/to/firmware.bin --firmware \
  --components sbom-declared.cdx.json --conformance-profile skt-submission --generate-only
```

The scan lists the executables and libraries that belong to no package and are not declared in `mydevice_1.0.0/mydevice_1.0.0_components.template.cdx.json`. Copy this file under another name, mark each entry `first-party` (you built it) or `third-party` (you obtained it elsewhere), and fill in the supplier. Give a version for each `third-party` entry too, and delete entries you do not deliver. Then scan again, passing it together with your original declaration file. If you pass only the filled-in file, the components you declared first are missing from the SBOM.

```bash
./scripts/bomlens.sh --project mydevice --version 1.0.0 --target /path/to/firmware.bin --firmware \
  --components sbom-declared.cdx.json \
  --components mydevice-filled.cdx.json \
  --conformance-profile skt-submission --generate-only
```

For the declaration format, how to copy the filesystem off a running device and what to check, see the BomLens [Linux device SBOM guide](https://sktelecom.github.io/bomlens/guides/linux-device/).

### Submit each layer

Submit the per-layer SBOMs as they are, without merging them. SK Telecom's system registers each SBOM document as one scan unit and treats the documents registered against the same product version as a single combined list. The layers may even use different formats. Each layer's file name carries a suffix (`-os`, `-app`), following the file naming rule section of [Submission Process](../submission/#file-naming-rule).

With BomLens, the layer is distinguished by a suffix on the `--project` value. BomLens always produces `{project name}_{version}_bom.json`, so give each layer a different `--project` (e.g. `myserver-os`, `myserver-app`) when generating both with BomLens. Running it twice with the same name produces the same file name, so the later run overwrites the earlier one's output. When you generate a layer directly with cdxgen or Syft, match its output file name to the same convention (e.g. `myserver-app_1.0.0_bom.json`).

Record the same value as the leading part of the file name (`{name}_{version}`) for the top-level component name (`metadata.component.name` in CycloneDX, `name` in SPDX JSON, `DocumentName` in SPDX Tag-Value). BomLens fills this in automatically from `--project`/`--version`, so you do not need to edit it by hand. cdxgen, Trivy and the language plugins write the name from the project file or the scanned path, so correct it with `jq` as in the examples above; for Syft, set `--source-name` and `--source-version`. That value is the identifier that must be unique across all submissions. See the metadata section of [Submission Requirements](../requirements/#matching-the-file-name) for details.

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

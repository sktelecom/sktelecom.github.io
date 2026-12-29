---
title: "SBOM Submission Requirements"
linkTitle: "Submission Requirements"
weight: 1
type: docs
description: >
  Defines in detail the standard SBOM format, required information, and PURL identifier rules under SK Telecom policy.
---

## 1. Standard Data Formats

SK Telecom supports both formats that have become established as global standards. Suppliers may choose and submit the format supported by the tool they use.

| Format | Version | Recommended Use | File Format |
|------|------|----------|-----------| 
| CycloneDX | v1.3, v1.4, v1.5, v1.6, v1.7 | Application security, vulnerability management focus | JSON (recommended), XML |
| SPDX | v2.2, v2.3 | License compliance focus | JSON, Tag-Value |

> Note: Both formats are recognized equally, but CycloneDX (JSON) format is recommended for internal system interoperability.

## Requirement Levels at a Glance

The requirement level of each item. A missing required item leads to rejection. A missing recommended item does not, but including it is encouraged.

| Item | Level | Details |
|---|:---:|---|
| Standard format and version (CycloneDX or SPDX) | Required | 1. Standard Data Formats |
| Metadata (timestamp, generation tool, top-level component) | Required | 2.1 Metadata |
| Component name and version | Required | 2.2 Component Information |
| Direct and transitive dependencies | Required | 2.3 Dependency Scope |
| PURL (Package URL, a standard identifier that points to a software package; `pkg:` form, a type defined by the spec, and no empty namespace where the type requires one; section 5 lists the exceptions for first-party components, vendor binaries that are in no public repository, and components with no file of their own) | Required | 3. PURL Compliance |
| Dev-only dependencies | Recommended | 2.3 Dependency Scope |
| License information | Recommended | 4. Sample Documents |
| First-party components (the executables, libraries, firmware and archives the supplier builds and ships, plus vendor binaries and copied-in source that scans cannot find; with supplier, license and hash) | Recommended | 5. First-Party Components |

Download the [example SBOM file (CycloneDX 1.6 JSON)](/samples/sbom-example-cyclonedx16.json) that meets the acceptance criteria and compare its structure.

## 2. Required Information

The SBOM document you submit must include the following information. Missing information may result in rejection.

### 2.1 Metadata
Information about the document itself and the generation tool.
*   Timestamp: Generation date and time (ISO 8601 format)
*   Tool Info: Vendor, name, and version of the generation tool (e.g., `CycloneDX-Maven-Plugin v2.7.9`)
*   Component Info: Name and version of the top-level software being delivered

> **The Component Info name must be a unique value that identifies the specific device or product.** An empty value, a meaningless value such as `.`, or a fixed path value that a generation tool fills in automatically (e.g., `/scan`) will collide with a different submission and cause registration to be rejected. SK Telecom treats this value as an identifier that must be unique across all submissions.

#### Matching the File Name

When you submit multiple layers (OS, application, and so on), each layer's top-level component name and version must match the leading part of that SBOM's file name (`{name}_{version}`). For example, if the file name is `myserver-os_1.0.0_bom.json`, `metadata.component.name` (CycloneDX) or the SPDX document name (`name` in JSON, `DocumentName` in Tag-Value) must be `myserver-os` and the version must be `1.0.0`.

Keep this name the same on a resubmission. It is the identity of the scan, so a changed name leaves the previous submission in place and vulnerabilities you have already fixed keep being counted.

Generating with BomLens fills this field in automatically from `--project` and `--version`, so you do not need to edit it by hand. For the file naming rule, see the file naming rule section of [Submission Process](../submission/#file-naming-rule).

#### Generation Tool Specification Format

Generation tool information must be recorded in the following fields depending on the format.

*   **SPDX**: Record the tool name and version in the `creationInfo.creators` field with the `Tool:` prefix
*   **CycloneDX**: For 1.5 and later, record the tool's `name` and `version` in `metadata.tools.components`. The `metadata.tools` array form (`vendor`, `name`, `version`) used up to 1.4 is also accepted.

```json
// SPDX creationInfo example
"creationInfo": {
  "created": "2026-04-06T03:22:00Z",
  "creators": ["Tool: Syft-0.98.0", "Organization: VendorName"]
}
```

### 2.2 Components
Information about the individual libraries and packages that make up the software. Components the supplier builds itself can be listed here too (see [5. First-Party Components](#5-first-party-components)).
*   Name: Component name (e.g., `commons-lang3`)
*   Version: Component version (e.g., `3.12.0`), required. Record the exact version in SPDX's `versionInfo` field or CycloneDX's `version` field; without a version, vulnerability mapping is impossible.
*   PURL (Package URL): [Required] Package identifier

### 2.3 Dependency Scope

> **Important: Transitive dependencies must be included.**

SK Telecom analyzes vulnerabilities based on the submitted SBOM. An SBOM that includes only direct dependencies may miss hidden vulnerabilities and may therefore be rejected.

| Dependency Type | Description | Inclusion |
|---|---|---|
| Direct | Libraries explicitly declared by the project | Required |
| Transitive | Libraries that the direct dependencies in turn depend on | Required |
| Dev-only | Libraries not included at runtime, such as test and build tools | Inclusion recommended |

**What are transitive dependencies?**

For example, if a project uses `library-A` directly, and `library-A` internally uses `library-B`, then `library-B` is a transitive dependency. Even if `library-B` has a vulnerability, it cannot be detected unless it is included in the SBOM.

**Prerequisites for generating a correct SBOM**

For transitive dependencies to be included accurately, the SBOM must be generated with the build (or package installation) completed. When only source code is present, transitive dependencies may be omitted.

- Java (Maven): Generate after running `mvn package` or `mvn dependency:resolve`
- Java (Gradle): Generate after running `./gradlew dependencies`
- Python: Generate after `pip install -r requirements.txt` (with the virtual environment activated)
- Node.js: Generate after running `npm install` or `yarn install`
- Go: Generate after running `go mod download`

For npm and Maven projects, BomLens resolves the dependencies itself even before a build. Still, keep a lock file or finish the build first so that the versions recorded are the ones you deliver.

> For how to include transitive dependencies with each tool, refer to [How to Generate an SBOM](../creation-guide/).

## 3. Package URL (PURL) Compliance

PURL (Package URL) is a standard URL format for uniquely identifying a software package. SK Telecom's vulnerability analysis system operates based on PURL, so a valid PURL must be included for every component.

Here, "component" means an entry in the SBOM's `components` list (an individual library or package); it does not apply to the top-level product itself (the component information in the SBOM's metadata). A first-party component that has a supplier and a SHA-512 hash may also be submitted without a PURL (see [5. First-Party Components](#5-first-party-components)). A vendor binary that is in no public repository, and a closed-source component with no file of its own, may also be submitted without one when they have the information described in the same section.

A scan of an image, a binary or firmware can also record entries whose `type` is `file` (an individual file such as an executable or a configuration file) and `operating-system` (the distribution itself, for example `debian 12`). The Package URL specification defines no type for a single file or for a whole distribution, so these two kinds of entries are exempt from the PURL requirement. A file entry is identified by its hash. A package contained in such a file (for example a jar inside an image or a library linked into a binary) still needs its own component with a PURL.

> **A PURL must be in the standard format beginning with the `pkg:` prefix.** Free text such as `name:version` or `org/repo:tag` is not allowed; in such cases vulnerability mapping is impossible and the SBOM will be rejected.

Some PURLs look well formed and still fail to match. The three rules below are not caught by schema validation, so check them with particular care.

### 3.1 Types Defined by the Spec

The type slot may only hold a type defined by the Package URL specification. These are names such as `maven`, `npm`, `pypi` and `rpm` that identify both the ecosystem and the repository to query; the full list is in [purl-types-index.json](https://github.com/package-url/purl-spec/blob/main/purl-types-index.json) in the specification repository.

An invented name (for example `pkg:applications/java@11.0.25`) passes format validation, but there is no way to tell which repository to query, so matching fails. `pkg:generic/`, which identifies no ecosystem, is not allowed for the same reason.

### 3.2 Types That Require a Namespace

The namespace is the slot between the type and the package name. The specification makes it required for these types:

`alpm` `apk` `bitbucket` `composer` `deb` `git` `github` `golang` `huggingface` `maven` `qpkg` `rpm` `swift` `virtual` `vscode-extension`

When that slot is empty the identifier looks well formed but names no specific package, so matching fails and the SBOM is rejected. The two patterns seen most often in actual intake are these:

*   **Maven**: the groupId belongs in the namespace. `pkg:maven/org.slf4j/jcl-over-slf4j@2.0.15` is the correct form; `pkg:maven/org.slf4j.jcl-over-slf4j@2.0.15`, with the groupId and artifactId joined by a dot, is a coordinate that does not exist in the repository and is rejected.
*   **OS packages (rpm, deb, apk)**: the distribution belongs in the namespace (`pkg:rpm/rhel/bind@9.11.36-16.el8_10.6`). For Red Hat family packages, both `rhel` and `redhat` are accepted.

The distribution value is only recognized in that position (the namespace). Placing it in a query parameter after the question mark (e.g. `?distro=rhel-8.10`) is not accepted; that value is treated as auxiliary information and is not used for matching, so an empty namespace is rejected the same way as above.

### 3.3 What Belongs in the Namespace

The namespace must hold the identifier the repository itself uses. A human-readable company name or a URL is not an identifier. When a generation tool copies the vendor string from a manifest into the groupId slot, the result looks like `pkg:maven/The%2BApache%2BSoftware%2BFoundation/poi@5.4.1` or `pkg:maven/http%3A/www.jboss.org/jbossxts@1.1`; neither coordinate exists in the repository, so neither matches. For Maven, record the real groupId, as in `pkg:maven/org.apache.poi/poi@5.4.1`.

### 3.4 PURL Examples by Language

| Ecosystem | PURL Format Example |
| :--- | :--- |
| Java (Maven) | `pkg:maven/org.springframework/spring-core@5.3.20` |
| JavaScript (NPM) | `pkg:npm/express@4.18.2` |
| Python (PyPI) | `pkg:pypi/django@4.1.0` |
| Go | `pkg:golang/github.com/gin-gonic/gin@v1.8.1` |
| .NET (NuGet) | `pkg:nuget/Newtonsoft.Json@13.0.1` |
| Ruby (RubyGems) | `pkg:gem/rails@7.0.4` |
| GitHub (Actions / source hosting) | `pkg:github/actions/checkout@v3` |
| OS package (RPM) | `pkg:rpm/centos/glibc@2.17-317.el7?arch=x86_64` |

### 3.5 Correct / Incorrect PURL Examples

| Incorrect | Correct |
|---|---|
| `commons-lang3:3.12.0` | `pkg:maven/org.apache.commons/commons-lang3@3.12.0` |
| `actions/checkout:v3` | `pkg:github/actions/checkout@v3` |
| `lodash@4.17.21` | `pkg:npm/lodash@4.17.21` |
| `pkg:generic/foo@1.0` | (Change to a type appropriate for the ecosystem) |
| `pkg:applications/java@11.0.25` | (Change to a type defined by the spec) |
| `pkg:maven/org.slf4j.jcl-over-slf4j@2.0.15` | `pkg:maven/org.slf4j/jcl-over-slf4j@2.0.15` |
| `pkg:maven/The%2BApache%2BSoftware%2BFoundation/poi@5.4.1` | `pkg:maven/org.apache.poi/poi@5.4.1` |
| `pkg:rpm/bind@9.11.36-16.el8_10.6` | `pkg:rpm/rhel/bind@9.11.36-16.el8_10.6` |
| `pkg:rpm/bind@9.11.36-16.el8_10.6?distro=rhel-8.10` | `pkg:rpm/rhel/bind@9.11.36-16.el8_10.6` |

### 3.6 Libraries Included as Source

A component needs a PURL even when its source was copied into your project without a package manager, or copied and then modified. A component without a PURL does not appear in the analysis result and is left out of the check. Because the SBOM is accepted without any error, the submitter has no way to notice that it was left out.

Write the PURL based on the original repository the source was taken from. For source taken from GitHub, use `pkg:github/<owner>/<repo>@<version>`. Use the tag of the original you took as the version. For an older version that has no tag, use the version number written in that source.

*   **Example**: cJSON taken from the `v1.7.18` tag of the repository owned by `DaveGamble` is `pkg:github/DaveGamble/cJSON@v1.7.18`.
*   **If you modified it**: Put the version of the original you took in the PURL, and record the modification in the component's `description` and `pedigree`. PURL matching works on the repository and the version, so a modification does not change how it behaves.
*   **Spelling**: If the owner or repository name differs by even one character, it will not match. Check it against the original repository address.
*   **Source whose origin is unknown or that the analysis system does not know**: A PURL may still not match. In that case, also write the original address, version, and license in the component's description.

BomLens finds C/C++ open source copied into your source tree with the `--identify-vendored` option. It sends file hashes, not the source itself, to an external service (OSSKB) for matching. Check that the names, versions and PURLs it finds match the originals, and list whatever it misses in the [declaration file](#example-declaration-file). See the BomLens guide [Identify bundled open source](https://sktelecom.github.io/bomlens/guides/identify-vendored/).

Only the submitter knows where the source was taken from, so please decide the PURL value yourself by checking the original repository.

> For detailed PURL specifications, refer to the [official Package URL spec](https://github.com/package-url/purl-spec).

## 4. Sample Document

### CycloneDX Sample

```json
{
  "bomFormat": "CycloneDX",
  "specVersion": "1.6",
  "version": 1,
  "metadata": {
    "timestamp": "2026-04-06T10:30:00Z",
    "tools": [{
      "vendor": "Example Corp",
      "name": "cyclonedx-maven-plugin",
      "version": "2.7.9"
    }],
    "component": {
      "type": "application",
      "name": "PaymentModule",
      "version": "2.1.0",
      "purl": "pkg:maven/com.example/payment-module@2.1.0"
    }
  },
  "components": [{
    "type": "library",
    "name": "spring-core",
    "version": "5.3.20",
    "purl": "pkg:maven/org.springframework/spring-core@5.3.20",
    "licenses": [{
      "license": {
        "id": "Apache-2.0"
      }
    }]
  }]
}
```

## 5. First-Party Components

A source code scan finds the open source that comes in through package managers and lock files. It does not find the executables or libraries the supplier builds itself, binaries from a chip vendor, or code copied into the source tree without a package manager, so these are missing from the SBOM. SK Telecom recommends listing these components in the SBOM as well. This is a recommended item, so an SBOM without them is not rejected.

### Why is this recommended?

- BSI TR-03183-2 v2.1.0, the technical guideline of Germany's Federal Office for Information Security (BSI), defines the scope of an SBOM as every software part created by the supplier or a third party and delivered with the product (8.1.11). Executables and archives must be listed as components (3.2.1).
- Annex I, Part II(1) of the EU Cyber Resilience Act (CRA) requires manufacturers to draw up an SBOM covering at least the top-level dependencies of the product.
- Some European customers ask for an SBOM that covers the supplier's own software as well as open source. The same SBOM can then serve both the SK Telecom submission and other customers.

### What goes in?

List only the components the scan does not find. Do not list again the open source that came in through a package manager and that the scan already found.

- Deployable artifacts you build: executables, libraries, firmware images and archives. List one component per file you ship.
- Binaries from a vendor: drivers or prebuilt libraries from a chip vendor
- Third-party code copied in as source: code such as a HAL or an RTOS placed in the source tree without a package manager

For each component, give the name, version, supplier (a name with a URL or email address) and distribution license, and add a SHA-512 hash for components shipped as files. A license that is not on the SPDX License List, such as your own proprietary license, is written as a name starting with `LicenseRef-` (for example `LicenseRef-ExampleCorp-Proprietary`).

First-party components are not published to a package repository, so they have no PURL. A first-party component that has a supplier, a SHA-512 hash and the property `bomlens:origin` set to `first-party` is exempt from the PURL requirement in section 3. Leave the PURL out, and do not write `pkg:generic` either. Components that have an original repository, such as copied-in source, still need a PURL.

For a vendor binary that is in no public repository, leave the PURL out, give the supplier, name, version and SHA-512, and set the property `bomlens:origin` to `third-party`. If any of these is missing, the conformance check fails. The exception is a `library` or `framework` that lacks only the SHA-512: it is treated as a component with no file of its own and gets a warning, so check yourself that a library you deliver as a file has its hash. An SBOM made from a Yocto build may give a SHA-256 instead. Do not invent coordinates that no repository has, and do not use `pkg:generic`. In the submission email, give the component name and the reason it has no PURL. Open source needs the PURL of its original repository even when a vendor delivered it.

A closed-source component compiled into an executable or firmware, such as a chip vendor's HAL, has no file of its own and so no SHA-512 to give. Whether you built it or a vendor supplied it, it is accepted without a PURL and a hash when its `type` is `library` or `framework` and it has a name, a version, a supplier and `bomlens:origin`. In the submission email, give the component name and the reason it has no PURL here too. Do not use this exception for a component you deliver as a file; give its SHA-512. A type that is delivered as a file, such as an application or firmware, needs a SHA-512.

The BomLens conformance report lists by name, as warnings, the components it accepts without a PURL this way, with components that have no file of their own on a separate list. BomLens accepts components with no file of their own from v1.19.2; the conformance check of earlier versions fails them. None of them block the submission, and SK Telecom looks through the lists on receipt. If you made the SBOM with another tool, add `bomlens:origin` to the `properties` of those components yourself. SPDX 2.x cannot carry this property, so submit CycloneDX.

### Example declaration file

With BomLens, the components the scan cannot find are written into a `sbom-declared.cdx.json` file kept in the repository. The file is a CycloneDX document that holds only `components`, and it uses the CycloneDX field names as they are. The `bomlens:origin` property tells components you built (`first-party`) from components obtained elsewhere (`third-party`), and the `bomlens:artifact` property gives the path of the build artifact.

```json
{
  "bomFormat": "CycloneDX",
  "specVersion": "1.6",
  "components": [
    {
      "type": "application",
      "name": "media-daemon",
      "supplier": { "name": "Example Corp", "url": ["https://example.com"] },
      "licenses": [ { "license": { "name": "LicenseRef-ExampleCorp-Proprietary" } } ],
      "properties": [
        { "name": "bomlens:origin", "value": "first-party" },
        { "name": "bomlens:artifact", "value": "out/bin/media-daemon" }
      ]
    },
    {
      "type": "library",
      "name": "cJSON",
      "version": "1.7.18",
      "purl": "pkg:github/DaveGamble/cJSON@v1.7.18",
      "supplier": { "name": "cJSON project", "url": ["https://github.com/DaveGamble/cJSON"] },
      "licenses": [ { "license": { "id": "MIT" } } ],
      "properties": [
        { "name": "bomlens:origin", "value": "third-party" }
      ]
    }
  ]
}
```

A `first-party` component with no version takes the product version (`--version`). A `third-party` component must give the version you received. A component with no file of its own, such as cJSON or a HAL compiled into the program, is listed without `bomlens:artifact`. Give open source such as cJSON its PURL, and leave the PURL out for a closed-source component.

### Adding them to the SBOM with BomLens

Run the build first so the artifacts the declaration file points to exist, then scan. BomLens adds the declared components to the SBOM and fills in, from each build artifact, the SHA-512 and SHA-256 hashes, the file name, and whether the file is an executable and whether it is an archive. A `sbom-declared.cdx.json` at the root of the scan target is read without any option; a file elsewhere is passed with `--components` (repeat the option for several files).

```bash
make   # builds the artifacts the declaration file points to (e.g. out/bin/media-daemon)

/path/to/scripts/bomlens.sh --project "MediaBox" --version "2.1.0" \
  --components sbom-declared.cdx.json \
  --conformance-profile skt-submission --generate-only
```

To check against BSI TR-03183-2, add the options below. `--supplier` records the product's supplier, `--sbom-author` the SBOM author, and `--license` the product's distribution license. If the SBOM does not meet the guideline, `--fail-on-conformance` makes the CI job fail.

```bash
/path/to/scripts/bomlens.sh --project "MediaBox" --version "2.1.0" \
  --components sbom-declared.cdx.json \
  --generate-only \
  --conformance-profile bsi-tr-03183-2 --fail-on-conformance \
  --supplier "Example Corp <https://example.com>" \
  --sbom-author "Example Corp <sbom@example.com>" \
  --license Apache-2.0
```

The scan refuses a declaration file that breaks its rules (for example, a component without `bomlens:origin`, or a build artifact that does not exist), and the CI job fails. For the file format, the refusal rules, examples by platform (Android, Zephyr, bare-metal firmware, Yocto) and a GitHub Actions example, see the BomLens guide [Declaring your own components](https://sktelecom.github.io/bomlens/guides/declared-components/).

For a server or device that runs your own programs on a Linux distribution, give the same declaration file with `--components` when you scan the firmware image, root filesystem or container image you deliver. `bomlens:artifact` then names the path inside the delivered filesystem, and the hashes are read from the file the product ships. See the BomLens [Linux device SBOM guide](https://sktelecom.github.io/bomlens/guides/linux-device/).

## References

- [CycloneDX Specification](https://cyclonedx.org/specification/overview/)
- [SPDX Specification](https://spdx.github.io/spdx-spec/)
- [Package URL Specification](https://github.com/package-url/purl-spec)

## Related Documents

- [Supplier Guide Home](../)
- [BomLens](../skt-scanner/): SK Telecom's SBOM generation tool
- [How to Generate an SBOM](../creation-guide/): Guidance on open source tools such as cdxgen and Syft
- [Validation Checklist](../checklist/): Items to verify before submission, plus the validation tools (BomLens automated validation, CycloneDX Validator)
- [Submission Process](../submission/): Submission method and email template
</content>

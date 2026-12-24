---
title: "오픈소스 도구를 활용한 SBOM 생성"
linkTitle: "SBOM 생성 방법"
weight: 2
type: docs
description: >
  범용 오픈소스 도구를 활용하여 환경별로 SBOM을 생성하는 방법을 안내합니다.
aliases:
  - /guide/supply-chain/for-suppliers/server-delivery/
---

> 이미 운영 중인 자체 도구 체계가 있다면 그 도구로 SBOM을 생성하고, 아래 도구 선택 가이드를 참고해 빠진 부분을 보완합니다. 아직 도구 체계가 없다면 Docker만 설치되어 있으면 [BomLens](../skt-scanner/) 하나로 소스코드, 컨테이너 이미지, 서버 rootfs(추출한 루트 파일시스템), 펌웨어를 모두 스캔할 수 있습니다.

## 도구 선택 가이드

{{< inline-svg "tool-selection.svg" >}}

소스코드·앱, 실행 파일이나 라이브러리, OS 없는 펌웨어는 모두 자기가 개발한 소스코드를 [BomLens](../skt-scanner/) 또는 cdxgen으로 스캔합니다. 완성된 바이너리를 그대로 스캔하면 패키지 매니저 메타데이터가 없어 purl이 누락되고 반려됩니다. BomLens로 실행 파일을 직접 스캔할 수도 있지만 이는 자체 점검용이며, 제출용 SBOM은 소스코드로 만듭니다.

OS나 베이스 이미지를 포함해 공급하는 경우(컨테이너 이미지, 서버, OS 내장 펌웨어)는 두 층으로 나눠 각각 스캔해 함께 제출합니다. OS 층은 납품되는 상태의 이미지나 rootfs를 BomLens 또는 Syft·Trivy로, 소스코드(앱 층)는 BomLens 또는 cdxgen으로 스캔합니다. OS 내장 펌웨어의 OS 층은 펌웨어 파일이나 OS 영역 폴더를 BomLens로 스캔합니다. C/C++ 등으로 빌드한 자체 프로그램을 리눅스 배포판 위에 올린 제품은 두 층으로 나누는 대신 선언 파일과 함께 한 번 스캔해 SBOM 하나를 제출합니다. 고르는 기준, 층별 명령과 파일 이름 규칙은 아래 [서버 납품](#서버-납품)에 있습니다.

타사가 제조한 상용 소프트웨어나 완제품을 공급해 소스코드에 접근할 수 없는 경우는 스캔 대신 제조사로부터 SBOM을 받아 제출합니다. [상용 소프트웨어 공급](../commercial-software/)을 참고하세요.

## 주요 도구 안내

### BomLens (SK텔레콤 제공)

SK텔레콤이 만든 SBOM 생성 도구입니다. 소스코드, 컨테이너 이미지, 서버 rootfs, 펌웨어를 아래 오픈소스 도구들을 개별적으로 설치하지 않고 하나의 Docker 컨테이너로 스캔합니다. 최상위 컴포넌트 이름 자동 기입, 제출 전 자체 검증(적합성 리포트) 등 SK텔레콤 제출 기준에 맞춘 기능이 포함되어 있습니다.

제출 전에는 `--conformance-profile skt-submission` 옵션으로 SK텔레콤 심사 기준(PURL 포함률 100% 등)을 미리 확인하시기 바랍니다. 자세한 내용은 [검증 체크리스트](../checklist/)를 참고하세요. 스캔 중 오류가 나거나 결과가 이상하면 [자주 발생하는 반려 사유](../rejection-reasons/)에서 비슷한 사례를 먼저 확인하시기 바랍니다.

- 사용법: [BomLens](../skt-scanner/) (Windows는 `bomlens.sh` 대신 `scripts\bomlens.bat`나 데스크톱 앱을 씁니다. 설치 방법도 이 페이지에 있습니다)
- GitHub: [https://github.com/sktelecom/bomlens](https://github.com/sktelecom/bomlens)

BomLens로 처리되지 않는 경우이거나 오픈소스 도구를 직접 조합해서 쓰려면 아래를 참고하시기 바랍니다.

### cdxgen (소스코드 분석)

Java, Python, Node.js, Go 등 다양한 언어 프로젝트를 자동 분석하여 CycloneDX 형식의 SBOM을 생성합니다.

- 공식 문서: [https://cdxgen.github.io/cdxgen](https://cdxgen.github.io/cdxgen)
- GitHub: [https://github.com/CycloneDX/cdxgen](https://github.com/CycloneDX/cdxgen)
- 지원 언어: Java (Maven/Gradle), Python, Node.js, Go, Ruby, PHP, Rust, .NET, C/C++ 등

> cdxgen은 lockfile이나 매니페스트를 정적으로 해석합니다. 정확한 결과를 얻으려면 의존성이 설치되거나 해결된 상태(lockfile이 있거나 빌드한 뒤)에서 실행하시기 바랍니다. 의존성이 해결되지 않은 순수 소스만 스캔하면 일부 컴포넌트나 purl이 누락될 수 있습니다.

### Syft (컨테이너 이미지 및 바이너리 분석)

빌드된 컨테이너 이미지나 패키지 매니저 메타데이터가 포함된 빌드 산출물을 분석하여 OS 패키지와 애플리케이션 라이브러리를 모두 식별합니다. CycloneDX 및 SPDX 형식을 지원합니다.

- 공식 문서: [https://github.com/anchore/syft](https://github.com/anchore/syft)
- 권장 분석 대상: 빌드된 Docker 이미지, OCI 이미지, tar 파일

{{% alert title="경고: 설치 디렉터리나 원시 파일 모음은 스캔하지 마십시오 (purl 누락으로 전량 반려)" color="danger" %}}
`syft dir:` 모드로 패키지 매니저 메타데이터(`package.json`, `go.mod`, `*.jar`, RPM/DEB 패키지 DB 등)가
없는 설치 디렉터리나 바이너리 모음을 스캔하면, Syft가 생태계(ecosystem)를 식별하지 못해 **purl이 비어 있는
SBOM**이 생성됩니다. SK텔레콤 시스템은 purl로 취약점을 매핑하므로, 이런 SBOM은 매칭이 전량 실패하여 반려됩니다.

이렇게 반려된 실제 사례는 [자주 발생하는 반려 사유](../rejection-reasons/)를 참고하십시오.

Syft는 다음 대상으로 실행하시기 바랍니다.

```bash
# 권장: 빌드된 이미지 스캔 (purl과 생태계를 자동 식별)
syft <이미지명>:<태그> -o cyclonedx-json=sbom.json

# 비권장: 패키지 DB가 없는 설치 디렉터리나 원시 파일 스캔 (purl 누락으로 반려)
# (패키지 DB가 있는 rootfs 루트는 괜찮습니다. 아래 서버 납품 절 참고)
syft dir:/root/nag_pkg   # 패키지 매니저 메타데이터가 없으면 purl이 0개가 됩니다
```

생성 직후 반드시 purl 개수를 확인하시기 바랍니다. 검증 방법은 [검증 체크리스트](../checklist/)를 참고하십시오.
{{% /alert %}}

### Trivy (컨테이너 이미지 분석)

컨테이너 이미지 분석과 취약점 스캔을 함께 수행할 수 있는 올인원 도구입니다.

- 공식 문서: [https://trivy.dev/](https://trivy.dev/)
- GitHub: [https://github.com/aquasecurity/trivy](https://github.com/aquasecurity/trivy)

SBOM은 CycloneDX 형식으로 다음과 같이 생성합니다. 아래 보안 경고에 따라 검증된 버전을 고정해 실행하시기 바랍니다.

```bash
# 컨테이너 이미지
trivy image --format cyclonedx --output raw.json myserver:7

# 서버 rootfs (rootfs의 루트를 대상으로 지정)
trivy rootfs --format cyclonedx --output raw.json /path/to/server-rootfs

# 최상위 컴포넌트 이름과 버전을 파일 이름과 맞춘다
jq '.metadata.component.name="myserver-os" | .metadata.component.version="1.0.0"' \
  raw.json > myserver-os_1.0.0_bom.json
```

{{% alert title="보안 경고: Trivy 공급망 공격 사례 (2026년)" color="danger" %}}
2026년 3월, 공격자가 `aquasecurity/trivy`의 기존 릴리즈 태그를 재지정하여 악성코드를 삽입하는
공급망 공격이 발생하였습니다. **GitHub 릴리즈 v0.69.4(3/19) 및 DockerHub 이미지
v0.69.5·v0.69.6(3/22)이 오염된 것으로 확인되었으므로 사용을 중단하시기 바랍니다.**

Trivy를 안전하게 사용하려면 다음 원칙을 따르시기 바랍니다.

- **GitHub Actions**: 가변 태그(`@master`, `@latest`, `@v1` 등) 대신 고정된 Commit SHA 또는 검증된 버전 태그를 사용합니다.

  ```yaml
  # 권장: 검증된 버전 고정
  - uses: aquasecurity/trivy-action@0.35.0
  # 더 안전: Commit SHA 고정
  - uses: aquasecurity/trivy-action@<commit-sha>
  ```

- **Docker 이미지**: 특정 버전 태그를 명시하거나 이미지 다이제스트(`@sha256:...`)로 고정합니다.

  ```bash
  docker run aquasecurity/trivy:<검증된-버전> image <대상-이미지>
  ```

- **보안 권고**: 이 사고의 상세 내용과 영향 범위는 Trivy의 [보안 권고(GHSA-69fq-xp46-6x23)](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)에서 확인합니다.

이 사례는 오픈소스 도구를 도입할 때 버전을 고정하지 않으면 언제든 공급망 공격에 노출될 수 있음을 보여줍니다. 모든 외부 도구는 버전을 명시하고 무결성을 검증한 뒤 사용하시기 바랍니다.
{{% /alert %}}

### 언어별 전용 플러그인

빌드 도구 플러그인을 사용하면 더 정확한 의존성 정보를 추출할 수 있습니다.

| 언어/빌드 도구 | 플러그인/도구 | 공식 문서 |
|---|---|---|
| Java (Maven) | cyclonedx-maven-plugin | [링크](https://github.com/CycloneDX/cyclonedx-maven-plugin) |
| Java (Gradle) | cyclonedx-gradle-plugin | [링크](https://github.com/CycloneDX/cyclonedx-gradle-plugin) |
| Python | cyclonedx-bom | [링크](https://github.com/CycloneDX/cyclonedx-python) |
| Node.js | @cyclonedx/cyclonedx-npm | [링크](https://github.com/CycloneDX/cyclonedx-node-npm) |
| Go | cyclonedx-gomod | [링크](https://github.com/CycloneDX/cyclonedx-gomod) |

## 서버 납품

OS나 베이스 이미지를 포함해 공급하는 경우(서버, 컨테이너 이미지, OS 내장 펌웨어)에 해당합니다. 제품에 들어 있는 애플리케이션에 따라 방법을 고릅니다.

| 제품 구성 | 방법 | 제출하는 SBOM |
|------|------|------|
| Java, Node.js, Python처럼 패키지 매니저를 쓰는 애플리케이션 | [두 층으로 나눠 스캔](#두-층으로-나눠-스캔) | OS 층과 애플리케이션 층 두 개 |
| 리눅스 배포판 위에 C/C++ 등으로 빌드한 자체 프로그램 | [선언 파일과 함께 한 번 스캔](#리눅스-배포판-위에-자체-프로그램을-올린-제품서버-장비) | 하나 |

두 종류가 모두 들어 있으면 선언 파일과 함께 스캔한 SBOM에 패키지 매니저를 쓰는 애플리케이션의 SBOM을 더해 함께 제출합니다. 층별로 나눌 때 각 층의 대상은 다음과 같습니다.

| 층 | 대상 | 누락 시 증상 |
|----|------|--------------|
| OS | 운영체제와 설치된 패키지 전체 (예: RHEL과 rpm 데이터베이스의 모든 패키지) | OS 취약점 누락 |
| 애플리케이션 | 납품 애플리케이션과 패키지 매니저 의존성(직접·전이) | 앱 의존성 누락 |

### 두 층으로 나눠 스캔

OS 층은 서버의 rootfs(추출한 루트 파일시스템)나 그 컨테이너 이미지를 대상으로 합니다. 패키지 데이터베이스(rpm/dpkg/apk)를 읽어 설치된 패키지를 모두 실제 purl(`pkg:rpm/...`)로 식별합니다. 대상은 받아온 원본 베이스가 아니라 빌드가 끝나 납품되는 상태여야 합니다. 빌드 과정에서 설치한 OS 패키지까지 포함해야 하기 때문입니다. 설치 파일만 풀어 놓고 패키지 데이터베이스가 없는 폴더를 스캔하면 purl이 비어 반려됩니다.

대상은 rootfs의 루트여야 합니다. 하위 디렉터리만 지정하면 패키지 데이터베이스는 읽혀도 배포판이 판정되지 않습니다. Syft는 대상 안의 `/etc/os-release`로 배포판을 정하고 그 값을 purl에 넣습니다. 정상이라면 `pkg:rpm/redhat/bind@9.11.36-16.el8_10.6`처럼 타입과 패키지 이름 사이에 배포판이 들어갑니다. 이 자리가 비면 형식 검증은 통과하지만 SK텔레콤 시스템이 패키지를 식별하지 못해 OS 패키지가 전량 미매칭으로 반려됩니다. 스캔 전에 대상 안에 이 파일이 있는지 확인하시기 바랍니다.

{{% alert title="주의: rootfs를 감싼 릴리스 폴더를 그대로 지정하지 마십시오" color="warning" %}}
`--target`은 rootfs 폴더 자체를 가리켜야 합니다. `릴리스-20260919/rootfs/`처럼 rootfs를 감싼 릴리스 폴더를 주면, BomLens는 소스 트리가 아닌 폴더 바로 아래에 rootfs나 펌웨어 이미지가 하나만 있으면 알림과 함께 그것을 스캔하고, 여러 개 있으면 스캔을 멈추고 대상마다 지정할 `--target`을 안내합니다. 안내가 나오면 안내된 대상으로 다시 실행하시기 바랍니다. 릴리스 폴더 전체를 `.tar.gz`나 `.zip`으로 압축해서 지정해도 됩니다(압축 파일은 안에 rootfs가 한두 단계 아래 있어도 자동으로 찾습니다).
{{% /alert %}}

```bash
# 대상 안에 배포판 정보가 있는지 먼저 확인
cat /path/to/server-rootfs/etc/os-release

# BomLens로 (rootfs 디렉터리를 그대로 대상으로 지정, 최상위 컴포넌트 이름도 자동 기입)
./scripts/bomlens.sh --project myserver-os --version 1.0.0 --target /path/to/server-rootfs \
  --conformance-profile skt-submission --generate-only

# 오픈소스 도구를 직접 쓰려면: rootfs 디렉터리를 대상으로
syft dir:/path/to/server-rootfs --source-name myserver-os --source-version 1.0.0 \
  -o cyclonedx-json=myserver-os_1.0.0_bom.json

# 서버가 컨테이너 이미지로 패키징돼 있다면(BomLens는 이미지 이름을 그대로 대상으로 지정)
./scripts/bomlens.sh --project myserver-os --version 1.0.0 --target myserver:7 \
  --conformance-profile skt-submission --generate-only
syft myserver:7 --source-name myserver-os --source-version 1.0.0 \
  -o cyclonedx-json=myserver-os_1.0.0_bom.json
```

애플리케이션 층은 빌드를 마친 뒤 애플리케이션 소스를 스캔합니다. 패키지 매니저(Maven, npm, pip, Go modules, Conan 등)를 쓰면 전이 의존성까지 자동으로 해석됩니다.

```bash
cd /path/to/app-source
cdxgen -o raw.json
# 최상위 컴포넌트 이름과 버전을 파일 이름과 맞춘다
jq '.metadata.component.name="myserver-app" | .metadata.component.version="1.0.0"' \
  raw.json > myserver-app_1.0.0_bom.json

# 또는 BomLens로
./scripts/bomlens.sh --project myserver-app --version 1.0.0 --target /path/to/app-source \
  --conformance-profile skt-submission --generate-only
```

OS 층 스캔에 파이썬이나 Node.js처럼 파일로 설치된 의존성이 함께 잡히기도 합니다. 그래도 애플리케이션 층은 따로 만드시기 바랍니다. C/C++처럼 소스에 라이브러리를 복사해 넣는 방식은 OS 층 스캔으로 식별되지 않습니다. 이런 라이브러리는 [제출 요구사항](../requirements/#36-소스를-직접-포함한-라이브러리)의 방법으로 찾아 적습니다.

{{% alert title="애플리케이션 소스만 스캔하면 OS 패키지가 통째로 빠집니다" color="warning" %}}
서버 납품인데 애플리케이션 소스 트리만 스캔해 제출하는 사례가 반복됩니다. 이 경우 설치된 rpm 패키지가 하나도 담기지 않아, OS를 업그레이드해도 그 결과가 SBOM에 나타나지 않습니다. 두 층을 모두 만들었는지 확인하시기 바랍니다.
{{% /alert %}}

### OS 내장 펌웨어(기지국, 라우터 등)

기지국, 라우터, OLT/ONT, 셋톱박스처럼 OS를 내장한 펌웨어도 위와 같은 두 층 구조입니다. 다만 OS 층은 위의 서버 방식(rootfs를 Syft나 Trivy로 스캔)으로 만들면 안 됩니다. 임베디드 장비에는 대개 패키지 정보가 없어서 오픈소스가 거의 식별되지 않는 SBOM이 만들어집니다. OS 층은 BomLens로 아래와 같이 만듭니다.

장비에 설치하는 펌웨어 파일이나, 빌드 과정에서 만들어진 OS 영역 폴더(rootfs)를 지정해 스캔합니다. 둘 중 가지고 있는 것을 쓰면 되고, 결과는 같습니다. 결과 폴더의 파일 중 OS 층으로 제출할 파일은 `mydevice-os_1.0.0_bom.json`입니다. 패키지 매니저를 쓰는 애플리케이션이 들어 있으면 애플리케이션 층도 따로 만들어 함께 제출합니다. C/C++ 등으로 빌드한 자체 프로그램이 들어 있으면 이 방법 대신 아래의 [선언 파일과 함께 한 번 스캔](#리눅스-배포판-위에-자체-프로그램을-올린-제품서버-장비)하는 방법을 씁니다. 같은 폴더에 생기는 고지문, 보안 보고서 등은 공급사가 자체 점검에 쓰는 자료입니다.

```bash
# 펌웨어 파일을 스캔할 때
./scripts/bomlens.sh --project mydevice-os --version 1.0.0 --target /path/to/firmware.bin --firmware \
  --conformance-profile skt-submission --generate-only

# OS 영역 폴더를 스캔할 때
./scripts/bomlens.sh --project mydevice-os --version 1.0.0 --target /path/to/rootfs --firmware \
  --conformance-profile skt-submission --generate-only
```

Yocto로 빌드한다면 펌웨어 파일 대신 빌드가 끝난 빌드 디렉터리를 지정합니다. 빌드 기록에서 설치된 패키지와 정확한 버전을 읽으므로 더 정확합니다.

```bash
./scripts/bomlens.sh --project mydevice-os --version 1.0.0 --target /path/to/yocto-build \
  --conformance-profile skt-submission --generate-only
```

펌웨어가 암호화되어 있거나 BomLens가 풀지 못하는 형식이면 SK텔레콤 담당자에게 문의하시기 바랍니다.

#### 버전을 읽지 못한 컴포넌트가 있을 때

펌웨어 파일 스캔은 오픈소스 이름은 찾았지만 버전을 읽지 못하는 경우가 있습니다. 버전이 없으면 그 컴포넌트는 취약점을 확인할 수 없으므로, SK텔레콤이 버전 보충을 요청할 수 있습니다. 이때는 스캔과 함께 생성된 `mydevice-os_1.0.0_component-versions.template.csv`에 제품에 실제로 들어간 버전을 적어, 처음과 같은 대상으로 다시 스캔합니다. 버전을 적을 수 없으면 버전을 비우고 사유(`own-code` 자체 개발 코드, `not-open-source` 오픈소스 아님, `version-unknown` 확인 불가)를 적습니다.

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

### 리눅스 배포판 위에 자체 프로그램을 올린 제품(서버, 장비)

Debian, Ubuntu, RHEL, Yocto 같은 리눅스 배포판 위에 공급사가 만든 데몬(예: `/usr/sbin/telcod`)을 올린 서버나 장비는, 납품하는 이미지 안에 프로그램이 모두 들어 있어도 OS 층 스캔만으로는 충분하지 않습니다. 배포판 패키지는 패키지 데이터베이스로 식별되지만, 공급사 프로그램은 어떤 패키지에도 속하지 않아 SBOM에 나타나지 않기 때문입니다. 프로그램 안에 함께 컴파일된 오픈소스(예: 소스 트리에 복사해 둔 zlib)도 마찬가지입니다.

이때는 공급사 프로그램과 그 안의 오픈소스를 선언 파일에 적고, 납품하는 펌웨어 이미지, 루트 파일시스템(폴더나 tar 파일), 컨테이너 이미지를 스캔할 때 `--components`로 함께 지정합니다. 선언 파일의 각 프로그램에는 납품 파일시스템 안의 경로를 `bomlens:artifact`로 적습니다(예: `usr/sbin/telcod`). 이렇게 한 번 스캔하면 배포판 패키지, 커널, 공급사 프로그램, 그 안의 오픈소스, 프로그램이 불러오는 라이브러리와의 의존 관계가 SBOM 하나에 담깁니다. 펌웨어 이미지가 아니면 아래 명령에서 `--firmware`를 뺍니다.

```bash
./scripts/bomlens.sh --project mydevice --version 1.0.0 --target /path/to/firmware.bin --firmware \
  --components sbom-declared.cdx.json --conformance-profile skt-submission --generate-only
```

스캔은 어떤 패키지에도 속하지 않고 선언에도 없는 실행 파일과 라이브러리를 `mydevice_1.0.0/mydevice_1.0.0_components.template.cdx.json`에 나열합니다. 이 파일을 다른 이름으로 복사해 항목마다 `first-party`(직접 만든 것)나 `third-party`(다른 곳에서 받은 것)를 표시하고 공급자를 채웁니다. `third-party`는 버전도 적고, 납품하지 않는 항목은 지웁니다. 그런 다음 처음에 쓴 선언 파일과 함께 넘겨 다시 스캔합니다. 채운 파일만 넘기면 처음에 선언한 구성요소가 SBOM에서 빠집니다.

```bash
./scripts/bomlens.sh --project mydevice --version 1.0.0 --target /path/to/firmware.bin --firmware \
  --components sbom-declared.cdx.json \
  --components mydevice-filled.cdx.json \
  --conformance-profile skt-submission --generate-only
```

선언 파일 형식, 동작 중인 장비에서 파일시스템을 가져오는 방법, 확인 절차는 BomLens의 [리눅스 장비 SBOM 가이드](https://sktelecom.github.io/bomlens/ko/guides/linux-device/)를 참고하세요.

### 층별로 제출

층별 SBOM은 합치지 않고 그대로 제출합니다. SK텔레콤 시스템은 SBOM 문서 하나를 스캔 단위로 등록하고, 같은 제품 버전에 등록된 문서들을 합쳐 하나의 목록으로 봅니다. 층별로 포맷이 달라도 됩니다. 파일 이름은 층마다 접미어(`-os`, `-app`)를 붙여 구분하며, 규칙은 [제출 절차](../submission/#파일-이름-규칙)의 파일 이름 규칙 절을 따릅니다.

BomLens에서는 층 구분을 `--project` 값에 붙이는 접미어로 합니다. BomLens는 `{프로젝트 이름}_{버전}_bom.json`을 자동으로 만들므로, 두 층을 모두 만들 때는 `--project`를 층마다 다르게 주십시오(예: `myserver-os`, `myserver-app`). 같은 이름으로 두 번 실행하면 파일 이름이 같아져 나중에 실행한 쪽이 앞선 산출물을 덮어씁니다. cdxgen이나 Syft로 직접 만들 때도 출력 파일 이름을 같은 규칙(예: `myserver-app_1.0.0_bom.json`)으로 맞추시기 바랍니다.

최상위 컴포넌트 이름(CycloneDX는 `metadata.component.name`, SPDX는 JSON의 `name`, Tag-Value의 `DocumentName`)도 파일 이름 앞부분(`{이름}_{버전}`)과 같은 값으로 기재합니다. BomLens는 `--project`/`--version` 값을 이 필드에 자동으로 넣으므로 따로 손댈 필요가 없습니다. cdxgen, Trivy, 언어별 플러그인은 프로젝트 파일의 이름이나 스캔 경로를 넣으므로 위 예시처럼 `jq`로 고치고, Syft는 `--source-name`과 `--source-version`으로 지정합니다. 이 값이 제출 건 전체에서 고유해야 하는 식별자입니다. 자세한 내용은 [제출 요구사항](../requirements/#파일-이름과-일치)의 메타데이터 절을 참고하세요.

클러스터처럼 노드가 여럿인 제품을 어떤 단위로 묶어 내는지는 [제출 절차](../submission/)의 제출 단위 절을 참고하세요.

## 공통 주의사항

도구를 사용하기 전 아래 사항을 확인하시기 바랍니다.

- 전이적 의존성 포함 여부: 빌드(패키지 설치)가 완료된 상태에서 생성해야 전이적 의존성까지 포함됩니다. 의존성 누락은 반려 사유가 되며, 언어별 빌드 선행 명령은 [제출 요구사항](../requirements/)의 의존성 범위 절을 참고하세요.
- PURL 포함 여부: 생성된 SBOM에 모든 컴포넌트의 `purl` 필드가 포함되어 있는지 확인합니다. SK텔레콤 시스템은 PURL을 기반으로 취약점을 매핑합니다. 확인 명령과 재생성 절차는 [검증 체크리스트](../checklist/)를 참고하세요.
- 출력 포맷: CycloneDX JSON 형식을 권장합니다. (`-o cyclonedx-json` 또는 동등한 옵션 사용)
- 프로젝트 정보: 메타데이터에 납품 프로젝트의 이름과 버전이 정확히 기입되었는지 확인합니다.

## 관련 문서

- [제출 요구사항](../requirements/): SBOM에 포함되어야 할 필수 데이터 필드
- [검증 체크리스트](../checklist/): 제출 전 확인 사항
- [BomLens](../skt-scanner/): SK텔레콤이 제공하는 SBOM 생성 도구

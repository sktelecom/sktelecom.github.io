---
title: "SBOM 제출 요구사항"
linkTitle: "제출 요구사항"
weight: 1
type: docs
description: >
  SK텔레콤 정책에 따른 표준 SBOM 형식, 필수 포함 정보, PURL 식별자 규칙을 상세히 정의합니다.
---

## 1. 표준 데이터 형식

SK텔레콤은 글로벌 표준으로 자리 잡은 두 가지 형식을 모두 지원합니다. 공급사는 사용하는 도구가 지원하는 형식을 선택하여 제출할 수 있습니다.

| 형식 | 버전 | 권장 용도 | 파일 형식 |
|------|------|----------|-----------| 
| CycloneDX | v1.3, v1.4, v1.5, v1.6, v1.7 | 애플리케이션 보안, 취약점 관리 중심 | JSON (권장), XML |
| SPDX | v2.2, v2.3 | 라이선스 컴플라이언스 중심 | JSON, Tag-Value |

> 참고: 두 형식 모두 동등하게 인정되나, 내부 시스템 연동성을 위해 CycloneDX (JSON) 형식을 권장합니다.

## 요구 수준 요약

각 항목의 요구 수준입니다. 필수 항목이 누락되면 반려됩니다. 권장 항목은 없어도 반려되지 않지만 포함을 권합니다.

| 항목 | 수준 | 상세 |
|---|:---:|---|
| 표준 포맷과 버전 (CycloneDX 또는 SPDX) | 필수 | 1. 표준 데이터 형식 |
| 메타데이터 (생성 일시, 생성 도구, 최상위 컴포넌트) | 필수 | 2.1 메타데이터 |
| 컴포넌트 이름과 버전 | 필수 | 2.2 컴포넌트 정보 |
| 직접·전이적 의존성 포함 | 필수 | 2.3 의존성 범위 |
| PURL(Package URL, 소프트웨어 패키지를 표준 형식으로 가리키는 식별자. `pkg:` 형식, 규격에 정의된 타입, 네임스페이스 필수 타입은 생략 불가. 자체개발 구성요소, 공개 저장소에 없는 벤더 바이너리, 별도 파일이 없는 구성요소는 5절의 예외) | 필수 | 3. PURL 준수 |
| 개발 전용 의존성 | 권장 | 2.3 의존성 범위 |
| 라이선스 정보 | 권장 | 4. 샘플 문서 |
| 자체개발 구성요소 (공급사가 직접 만들어 배포하는 실행 파일, 라이브러리, 펌웨어, 압축 파일과 스캔으로 찾지 못하는 벤더 바이너리, 복사해 넣은 소스. 공급자, 라이선스, 해시 포함) | 권장 | 5. 자체개발 구성요소 |

합격 기준을 충족하는 [예시 SBOM 파일 (CycloneDX 1.6 JSON)](/samples/sbom-example-cyclonedx16.json)을 내려받아 구조를 비교해 보시기 바랍니다.

## 2. 필수 포함 정보

제출하는 SBOM 문서에는 다음 정보가 반드시 포함되어야 합니다. 정보가 누락되면 반려될 수 있습니다.

### 2.1 메타데이터 (Metadata)
문서 자체와 생성 도구에 대한 정보입니다.
*   Timestamp: 생성 일시 (ISO 8601 형식)
*   Tool Info: 생성 도구의 벤더, 이름, 버전 (예: `CycloneDX-Maven-Plugin v2.7.9`)
*   Component Info: 납품하는 최상위 소프트웨어의 명칭 및 버전

> **Component Info의 명칭 값은 장비·제품을 특정할 수 있는 고유한 값이어야 합니다.** 빈 값, `.`처럼 의미 없는 값, 생성 도구가 자동으로 채우는 고정 경로 값(예: `/scan`)은 다른 제출 건과 값이 겹쳐 등록이 거부됩니다. SK텔레콤은 이 값을 제출 건 전체에서 고유해야 하는 식별자로 취급합니다.

#### 파일 이름과 일치

여러 층(OS·애플리케이션 등)으로 나눠 제출하는 경우, 각 층의 최상위 컴포넌트 이름과 버전은 그 SBOM 파일 이름의 앞부분(`{이름}_{버전}`)과 같은 값이어야 합니다. 예를 들어 파일 이름이 `myserver-os_1.0.0_bom.json`이면 `metadata.component.name`(CycloneDX) 또는 SPDX 문서 이름(JSON은 `name`, Tag-Value는 `DocumentName`)은 `myserver-os`, 버전은 `1.0.0`이어야 합니다.

재제출할 때는 이 이름을 그대로 유지하시기 바랍니다. 이 이름이 스캔의 식별자이므로, 이름이 바뀌면 이전 제출분이 지워지지 않고 남아 이미 조치한 취약점이 계속 집계됩니다.

BomLens로 생성하면 `--project`와 `--version` 값이 이 필드에 자동으로 채워지므로 따로 손댈 필요가 없습니다. 파일 이름 규칙은 [제출 절차](../submission/#파일-이름-규칙)의 파일 이름 규칙 절을 참고하세요.

#### 생성 도구 명시 형식

생성 도구 정보는 형식에 따라 다음 필드에 기재해야 합니다.

*   **SPDX**: `creationInfo.creators` 필드에 `Tool:` 접두어로 도구명과 버전 기재
*   **CycloneDX**: 1.5 이상은 `metadata.tools.components`에 도구의 `name`과 `version`을 기재합니다. 1.4 이하에서 쓰던 `metadata.tools` 배열(`vendor`, `name`, `version`) 형식도 인정됩니다.

```json
// SPDX creationInfo 예시
"creationInfo": {
  "created": "2026-04-06T03:22:00Z",
  "creators": ["Tool: Syft-0.98.0", "Organization: VendorName"]
}
```

### 2.2 컴포넌트 정보 (Components)
소프트웨어를 구성하는 개별 라이브러리와 패키지 정보입니다. 공급사가 직접 만든 구성요소도 여기에 함께 적을 수 있습니다([5. 자체개발 구성요소](#5-자체개발-구성요소) 참고).
*   Name: 컴포넌트 이름 (예: `commons-lang3`)
*   Version: 컴포넌트 버전 (예: `3.12.0`), 필수. SPDX는 `versionInfo`, CycloneDX는 `version` 필드에 정확한 버전을 기재합니다. 버전이 없으면 취약점 매핑이 불가능합니다.
*   PURL (Package URL): [필수] 패키지 식별자

### 2.3 의존성 범위 (Dependency Scope)

> **중요: 전이적 의존성(Transitive Dependencies)을 반드시 포함해야 합니다.**

SK텔레콤은 제출된 SBOM을 기반으로 취약점을 분석합니다. 직접 의존성만 포함된 SBOM은 숨겨진 취약점을 놓칠 수 있으므로 반려될 수 있습니다.

| 의존성 종류 | 설명 | 포함 여부 |
|---|---|---|
| 직접 의존성 (Direct) | 프로젝트가 직접 선언한 라이브러리 | 필수 |
| 전이적 의존성 (Transitive) | 직접 의존성이 다시 의존하는 라이브러리 | 필수 |
| 개발 전용 의존성 (Dev-only) | 테스트, 빌드 도구 등 런타임 미포함 라이브러리 | 권장 포함 |

**전이적 의존성이란?**

예를 들어 프로젝트가 `library-A`를 직접 사용하고, `library-A`가 내부적으로 `library-B`를 사용하는 경우, `library-B`가 전이적 의존성입니다. `library-B`에 취약점이 있어도 SBOM에 포함되지 않으면 탐지할 수 없습니다.

**올바른 SBOM 생성을 위한 전제 조건**

전이적 의존성이 정확하게 포함되려면 빌드(또는 패키지 설치)가 완료된 상태에서 SBOM을 생성해야 합니다. 소스코드만 있는 상태에서는 전이적 의존성이 누락될 수 있습니다.

- Java (Maven): `mvn package` 또는 `mvn dependency:resolve` 실행 후 생성
- Java (Gradle): `./gradlew dependencies` 실행 후 생성
- Python: `pip install -r requirements.txt` (가상환경 활성화) 후 생성
- Node.js: `npm install` 또는 `yarn install` 실행 후 생성
- Go: `go mod download` 실행 후 생성

BomLens는 npm과 Maven 프로젝트라면 빌드하지 않은 상태에서도 의존성을 직접 해석합니다. 다만 납품물과 같은 버전이 기록되도록 lock 파일을 두거나 빌드를 마친 뒤 스캔하시기 바랍니다.

> 각 도구별 전이적 의존성 포함 방법은 [SBOM 생성 방법](../creation-guide/)을 참고하시기 바랍니다.

## 3. Package URL (PURL) 준수

PURL(Package URL)은 소프트웨어 패키지를 고유하게 식별하기 위한 표준 URL 형식입니다. SK텔레콤의 취약점 분석 시스템은 PURL을 기준으로 동작하므로, 모든 컴포넌트에 유효한 PURL이 포함되어야 합니다.

여기서 컴포넌트는 SBOM의 `components` 목록(개별 라이브러리·패키지)을 뜻하며, 최상위 제품 자체(SBOM 메타데이터의 컴포넌트 정보)에는 적용되지 않습니다. 공급자와 SHA-512 해시를 갖춘 자체개발 구성요소도 PURL 없이 제출할 수 있습니다([5. 자체개발 구성요소](#5-자체개발-구성요소) 참고). 공개 저장소에 없는 벤더 바이너리와 별도 파일이 없는 비공개 구성요소도 같은 절에 적은 정보를 갖추면 PURL 없이 제출할 수 있습니다.

이미지, 바이너리, 펌웨어를 스캔하면 `type`이 `file`인 항목(실행 파일, 설정 파일 같은 개별 파일)과 `operating-system`인 항목(배포판 자체, 예: `debian 12`)이 함께 기록될 수 있습니다. PURL 규격에는 파일 하나나 배포판 전체를 가리키는 타입이 없으므로, 이 두 종류의 항목은 PURL 요구에서 제외됩니다. 파일 항목은 해시로 식별합니다. 다만 그 파일 안에 들어 있는 패키지(예: 이미지 안의 jar, 바이너리에 링크된 라이브러리)는 별도 컴포넌트로 PURL을 갖춰야 합니다.

> **PURL은 반드시 `pkg:` 접두어로 시작하는 표준 형식이어야 합니다.** `name:version`, `org/repo:tag` 등 자유 텍스트는 허용되지 않으며, 이 경우 취약점 매핑이 불가능해 반려됩니다.

형식이 유효해 보여도 매칭에 실패하는 PURL이 있습니다. 아래 세 규칙은 스키마 검사로는 걸러지지 않으므로 특히 주의하시기 바랍니다.

### 3.1 규격에 정의된 타입

타입 자리에는 Package URL 규격이 정의한 타입만 쓸 수 있습니다. `maven`, `npm`, `pypi`, `rpm`처럼 생태계와 조회할 저장소를 특정하는 이름이며, 전체 목록은 규격 저장소의 [purl-types-index.json](https://github.com/package-url/purl-spec/blob/main/purl-types-index.json)에서 확인할 수 있습니다.

규격에 없는 이름을 임의로 넣으면(예: `pkg:applications/java@11.0.25`) 형식 검사는 통과하지만 어느 저장소를 조회해야 할지 판단할 수 없어 매칭이 실패합니다. 생태계를 특정하지 못하는 `pkg:generic/`도 같은 이유로 허용되지 않습니다.

### 3.2 네임스페이스가 필수인 타입

네임스페이스는 타입과 패키지 이름 사이의 자리입니다. 규격이 이 자리를 필수로 정한 타입은 다음과 같습니다.

`alpm` `apk` `bitbucket` `composer` `deb` `git` `github` `golang` `huggingface` `maven` `qpkg` `rpm` `swift` `virtual` `vscode-extension`

이 자리가 비면 형식은 유효해 보여도 패키지를 특정할 수 없어 매칭이 되지 않고 반려됩니다. 실제 접수에서 가장 많이 발견되는 유형은 다음 두 가지입니다.

*   **Maven**: groupId가 네임스페이스에 와야 합니다. `pkg:maven/org.slf4j/jcl-over-slf4j@2.0.15`가 올바른 형태이고, groupId와 artifactId를 점으로 이어 붙인 `pkg:maven/org.slf4j.jcl-over-slf4j@2.0.15`는 저장소에 존재하지 않는 좌표라 반려됩니다.
*   **OS 패키지(rpm, deb, apk)**: 배포판이 네임스페이스에 와야 합니다(`pkg:rpm/rhel/bind@9.11.36-16.el8_10.6`). Red Hat 계열은 `rhel`과 `redhat` 표기를 모두 인정합니다.

배포판 값은 반드시 이 위치(네임스페이스)에 있어야 인식됩니다. 물음표 뒤 쿼리 파라미터(예: `?distro=rhel-8.10`)에 넣는 것은 인정되지 않습니다. 이 값은 부가 정보로만 취급되어 매칭에 쓰이지 않으며, 네임스페이스가 비어 있으면 위와 똑같이 반려됩니다.

### 3.3 네임스페이스에 들어갈 값

네임스페이스에는 저장소가 실제로 쓰는 식별자를 그대로 넣어야 합니다. 사람이 읽는 회사 이름이나 URL은 식별자가 아닙니다. 생성 도구가 매니페스트의 벤더 문자열을 groupId 자리에 그대로 옮기면 `pkg:maven/The%2BApache%2BSoftware%2BFoundation/poi@5.4.1`이나 `pkg:maven/http%3A/www.jboss.org/jbossxts@1.1` 같은 형태가 되는데, 둘 다 저장소에 없는 좌표라 매칭되지 않습니다. Maven이라면 `pkg:maven/org.apache.poi/poi@5.4.1`처럼 실제 groupId를 기재해야 합니다.

### 3.4 언어별 PURL 예시

| 생태계 | PURL 형식 예시 |
| :--- | :--- |
| Java (Maven) | `pkg:maven/org.springframework/spring-core@5.3.20` |
| JavaScript (NPM) | `pkg:npm/express@4.18.2` |
| Python (PyPI) | `pkg:pypi/django@4.1.0` |
| Go | `pkg:golang/github.com/gin-gonic/gin@v1.8.1` |
| .NET (NuGet) | `pkg:nuget/Newtonsoft.Json@13.0.1` |
| Ruby (RubyGems) | `pkg:gem/rails@7.0.4` |
| GitHub (Actions·소스 호스팅) | `pkg:github/actions/checkout@v3` |
| OS 패키지 (RPM) | `pkg:rpm/centos/glibc@2.17-317.el7?arch=x86_64` |

### 3.5 올바른 / 잘못된 PURL 예시

| 잘못된 예 | 올바른 예 |
|---|---|
| `commons-lang3:3.12.0` | `pkg:maven/org.apache.commons/commons-lang3@3.12.0` |
| `actions/checkout:v3` | `pkg:github/actions/checkout@v3` |
| `lodash@4.17.21` | `pkg:npm/lodash@4.17.21` |
| `pkg:generic/foo@1.0` | (생태계에 맞는 타입으로 변경) |
| `pkg:applications/java@11.0.25` | (규격에 정의된 타입으로 변경) |
| `pkg:maven/org.slf4j.jcl-over-slf4j@2.0.15` | `pkg:maven/org.slf4j/jcl-over-slf4j@2.0.15` |
| `pkg:maven/The%2BApache%2BSoftware%2BFoundation/poi@5.4.1` | `pkg:maven/org.apache.poi/poi@5.4.1` |
| `pkg:rpm/bind@9.11.36-16.el8_10.6` | `pkg:rpm/rhel/bind@9.11.36-16.el8_10.6` |
| `pkg:rpm/bind@9.11.36-16.el8_10.6?distro=rhel-8.10` | `pkg:rpm/rhel/bind@9.11.36-16.el8_10.6` |

### 3.6 소스를 직접 포함한 라이브러리

패키지 관리자를 거치지 않고 라이브러리 소스를 프로젝트에 복사해 넣었거나, 복사한 뒤 수정해 사용하는 경우에도 PURL이 있어야 합니다. PURL이 없는 컴포넌트는 분석 결과에 나타나지 않아 점검에서 빠집니다. 오류 없이 접수되므로 제출한 쪽에서는 빠진 사실을 알기 어렵습니다.

소스를 가져온 원본 저장소를 기준으로 적습니다. GitHub에서 가져왔다면 `pkg:github/<소유자>/<저장소>@<버전>` 형식입니다. 버전은 가져온 원본의 태그를 적고, 태그가 없는 옛 버전은 해당 소스에 적힌 버전 번호를 적습니다.

*   **예시**: cJSON을 `DaveGamble` 소유 저장소의 `v1.7.18` 태그에서 가져왔다면 `pkg:github/DaveGamble/cJSON@v1.7.18`입니다.
*   **수정해서 사용한 경우**: PURL의 버전에는 가져온 원본의 버전을 적고, 수정한 사실은 컴포넌트의 설명(`description`)과 출처 계보(`pedigree`)에 적습니다. PURL 매칭은 저장소와 버전을 기준으로 하므로 수정 여부와 관계없이 같은 방식으로 동작합니다.
*   **철자**: 소유자와 저장소 이름이 한 글자라도 다르면 매칭되지 않습니다. 원본 저장소 주소와 대조해 확인하시기 바랍니다.
*   **원본을 알 수 없거나 분석 시스템에 없는 소스**: PURL을 적어도 매칭되지 않을 수 있습니다. 이 경우 원본 주소, 버전, 라이선스를 컴포넌트 설명에 함께 적어 주시기 바랍니다.

BomLens는 `--identify-vendored` 옵션으로 소스에 복사해 넣은 C/C++ 오픈소스를 찾아 줍니다. 이 옵션은 소스 내용이 아니라 파일 해시를 외부 서비스(OSSKB)로 보내 대조합니다. 찾은 결과의 이름, 버전, PURL이 원본과 맞는지 확인하고, 찾지 못한 것은 [선언 파일](#선언-파일-예시)에 적습니다. 자세한 내용은 BomLens의 [번들된 오픈소스 식별](https://sktelecom.github.io/bomlens/ko/guides/identify-vendored/)을 참고하세요.

소스를 어디서 가져왔는지는 제출하시는 쪽에서만 알 수 있으므로, PURL 값은 원본 저장소를 확인해 직접 정해 주시기 바랍니다.

> PURL에 대한 자세한 사양은 [Package URL 공식 스펙](https://github.com/package-url/purl-spec)을 참고하시기 바랍니다.

## 4. 샘플 문서

### CycloneDX 샘플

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

## 5. 자체개발 구성요소

소스코드 스캔은 패키지 매니저와 lock 파일로 들어온 오픈소스를 찾습니다. 공급사가 직접 빌드한 실행 파일이나 라이브러리, 칩 제조사가 준 바이너리, 패키지 매니저 없이 소스 트리에 복사해 넣은 코드는 찾지 못하므로 SBOM에서 빠집니다. SK텔레콤은 이런 구성요소도 SBOM에 적기를 권장합니다. 권장 항목이므로 없어도 반려되지 않습니다.

### 왜 권장하나요?

- 독일 연방정보보안청(BSI)의 기술 지침 BSI TR-03183-2 v2.1.0은 SBOM의 범위를 공급자나 제3자가 만들어 제품과 함께 전달하는 모든 소프트웨어 부분으로 정합니다(8.1.11). 실행 파일과 압축 파일은 구성요소로 적어야 합니다(3.2.1).
- EU 사이버 복원력법(CRA, Cyber Resilience Act) 부속서 I 제2부 1항은 제조사에게 최소한 최상위 의존성을 담은 SBOM을 작성하도록 요구합니다.
- 유럽 고객사 중에는 오픈소스뿐 아니라 공급사 자체 소프트웨어까지 담은 SBOM을 요구하는 곳이 있습니다. 같은 SBOM을 SK텔레콤 제출과 다른 고객사 제출에 함께 쓸 수 있습니다.

### 무엇을 적나요?

스캔이 찾지 못하는 구성요소만 적습니다. 패키지 매니저로 들어와 스캔이 이미 찾은 오픈소스는 다시 적지 않습니다.

- 직접 만들어 배포하는 산출물: 실행 파일, 라이브러리, 펌웨어 이미지, 압축 파일. 배포하는 파일마다 구성요소 하나로 적습니다.
- 벤더가 준 바이너리: 칩 제조사의 드라이버나 미리 빌드된 라이브러리
- 소스로 복사해 넣은 제3자 코드: HAL, RTOS처럼 패키지 매니저 없이 소스 트리에 넣은 코드

구성요소마다 이름, 버전, 공급자(이름과 함께 URL이나 이메일), 배포 라이선스를 적고, 파일로 배포되는 구성요소에는 SHA-512 해시를 함께 적습니다. 자체 라이선스처럼 SPDX License List에 없는 라이선스는 `LicenseRef-`로 시작하는 이름(예: `LicenseRef-ExampleCorp-Proprietary`)으로 적습니다.

자체개발 구성요소는 패키지 저장소에 올라가지 않으므로 PURL이 없습니다. 공급자와 SHA-512 해시가 있고 `bomlens:origin` 속성이 `first-party`인 자체개발 구성요소는 3절의 PURL 요구에서 제외됩니다. PURL은 비워 두고, `pkg:generic`도 적지 않습니다. 복사해 넣은 소스처럼 원본 저장소가 있는 구성요소에는 PURL이 계속 필요합니다.

공개 저장소에 없는 벤더 바이너리는 PURL을 비우고 공급자, 이름, 버전, SHA-512를 적고, `bomlens:origin` 속성을 `third-party`로 표시합니다. 하나라도 빠지면 적합성 검사에서 실패합니다. 다만 `library`나 `framework`에서 SHA-512만 빠지면 별도 파일이 없는 구성요소로 처리되어 경고로만 표시되므로, 파일로 납품하는 라이브러리는 해시가 있는지 직접 확인하시기 바랍니다. Yocto 빌드로 만든 SBOM은 SHA-256도 인정합니다. 저장소에 없는 좌표를 지어내거나 `pkg:generic`을 쓰지 마시기 바랍니다. 제출 메일 본문에는 그 구성요소의 이름과 PURL을 적을 수 없는 사유를 씁니다. 벤더가 전달한 것이라도 오픈소스에는 원본 저장소의 PURL을 적습니다.

칩 제조사 HAL처럼 실행 파일이나 펌웨어에 함께 컴파일되어 별도 파일이 없는 비공개 구성요소는 적을 SHA-512가 없습니다. 직접 만든 것이든 벤더가 준 것이든, `type`을 `library`나 `framework`로 하고 이름, 버전, 공급자, `bomlens:origin`을 적으면 PURL과 해시 없이 접수합니다. 이 경우에도 제출 메일 본문에 구성요소 이름과 PURL을 적을 수 없는 사유를 씁니다. 파일로 납품하는 구성요소에는 이 예외를 쓰지 않고 SHA-512를 적습니다. 애플리케이션이나 펌웨어처럼 파일로 배포되는 유형에는 SHA-512가 있어야 합니다.

BomLens 적합성 리포트는 이렇게 PURL 없이 인정한 구성요소를 경고 목록에 이름으로 보여 주며, 별도 파일이 없는 구성요소는 따로 묶어 표시합니다. 별도 파일이 없는 구성요소는 BomLens v1.19.2부터 인정하며, 이전 버전에서는 적합성 검사가 실패합니다. 모두 제출을 막는 항목이 아니며, 접수할 때 SK텔레콤이 목록을 확인합니다. 다른 도구로 SBOM을 만들었다면 해당 구성요소의 `properties`에 `bomlens:origin`을 직접 추가합니다. SPDX 2.x 형식에는 이 속성을 적을 수 없으므로 CycloneDX로 제출합니다.

### 선언 파일 예시

BomLens를 쓰면 스캔이 찾지 못하는 구성요소를 저장소의 `sbom-declared.cdx.json` 파일에 적어 둡니다. 내용은 `components`만 담은 CycloneDX 문서이며, 필드 이름은 CycloneDX 표준 그대로입니다. `bomlens:origin` 속성으로 직접 만든 구성요소(`first-party`)와 다른 곳에서 받은 구성요소(`third-party`)를 구분하고, `bomlens:artifact` 속성에 빌드 산출물 경로를 적습니다.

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

버전을 적지 않은 `first-party` 구성요소는 제품 버전(`--version`)을 씁니다. `third-party` 구성요소는 받은 버전을 반드시 적습니다. 실행 파일에 함께 컴파일된 cJSON이나 HAL처럼 별도 파일이 없는 구성요소는 `bomlens:artifact` 없이 적습니다. cJSON 같은 오픈소스에는 PURL을 적고, 비공개 구성요소는 PURL을 비웁니다.

### BomLens로 SBOM에 넣기

빌드를 먼저 실행해 선언 파일이 가리키는 산출물을 만든 뒤 스캔합니다. BomLens는 선언한 구성요소를 SBOM에 넣고, 빌드 산출물에서 SHA-512와 SHA-256 해시, 파일 이름, 실행 파일인지와 압축 파일인지를 읽어 채웁니다. 스캔 대상 루트에 `sbom-declared.cdx.json`이 있으면 옵션 없이 읽고, 다른 위치의 파일은 `--components`로 지정합니다(여러 파일이면 옵션을 반복).

```bash
make   # 선언 파일이 가리키는 빌드 산출물(예: out/bin/media-daemon)을 만든다

/path/to/scripts/bomlens.sh --project "MediaBox" --version "2.1.0" \
  --components sbom-declared.cdx.json \
  --conformance-profile skt-submission --generate-only
```

BSI TR-03183-2 기준 검사가 필요하면 다음 옵션을 더합니다. `--supplier`는 제품의 공급자를, `--sbom-author`는 SBOM 작성자를, `--license`는 제품의 배포 라이선스를 기록합니다. 기준을 충족하지 못하면 `--fail-on-conformance`가 CI 작업을 실패로 끝냅니다.

```bash
/path/to/scripts/bomlens.sh --project "MediaBox" --version "2.1.0" \
  --components sbom-declared.cdx.json \
  --generate-only \
  --conformance-profile bsi-tr-03183-2 --fail-on-conformance \
  --supplier "Example Corp <https://example.com>" \
  --sbom-author "Example Corp <sbom@example.com>" \
  --license Apache-2.0
```

선언 파일 규칙에 맞지 않는 파일(예: `bomlens:origin`이 없거나, 가리킨 빌드 산출물이 없는 경우)은 스캔이 거부하고 CI 작업이 실패합니다. 파일 형식과 거부 규칙, 플랫폼별 예시(Android, Zephyr, 베어메탈 펌웨어, Yocto), GitHub Actions 예시는 BomLens의 [자체 구성요소 선언](https://sktelecom.github.io/bomlens/ko/guides/declared-components/) 가이드를 참고하세요.

리눅스 배포판 위에 자체 프로그램을 올린 서버나 장비는 납품하는 펌웨어 이미지, 루트 파일시스템, 컨테이너 이미지를 스캔할 때 같은 선언 파일을 `--components`로 지정합니다. 이때 `bomlens:artifact`에는 납품 파일시스템 안의 경로를 적고, 해시는 제품에 실제로 들어가는 파일에서 읽습니다. 자세한 내용은 BomLens의 [리눅스 장비 SBOM 가이드](https://sktelecom.github.io/bomlens/ko/guides/linux-device/)를 참고하세요.

## 참고 자료

- [CycloneDX Specification](https://cyclonedx.org/specification/overview/)
- [SPDX Specification](https://spdx.github.io/spdx-spec/)
- [Package URL Specification](https://github.com/package-url/purl-spec)

## 관련 문서

- [공급사 가이드 홈](../)
- [BomLens](../skt-scanner/): SK텔레콤이 제공하는 SBOM 생성 도구
- [SBOM 생성 방법](../creation-guide/): cdxgen, Syft 등 오픈소스 도구 안내
- [검증 체크리스트](../checklist/): 제출 전 확인 사항과 검증 도구(BomLens 자동 검증, CycloneDX Validator) 안내
- [제출 절차](../submission/): 제출 방법 및 이메일 양식

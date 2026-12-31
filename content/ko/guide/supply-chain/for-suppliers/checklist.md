---
title: "SBOM 제출 전 검증 체크리스트"
linkTitle: "검증 체크리스트"
weight: 5
type: docs
description: >
  SBOM 제출 전 필수 확인 사항을 점검하여 반려를 방지합니다.
---

## 필수 점검 항목

아래 체크리스트를 통과하지 못한 SBOM은 시스템에서 자동으로 반려될 수 있습니다. 2~4번 항목은 아래 [검증 도구](#검증-도구)의 BomLens 자동 검증으로 한 번에 확인할 수 있습니다.

### 1. 파일 무결성
- [ ] 파일 확장자가 `.json`, `.xml`, `.spdx`(SPDX Tag-Value) 중 하나인가? (압축 파일 아님)
- [ ] 파일 크기가 1KB 이상이며, 내용이 비어있지 않은가?
- [ ] JSON 문법 오류가 없는가? (JSON 파일인 경우)

JSON 파일은 아래 명령으로 확인하시기 바랍니다. 오류 없이 종료되면 통과입니다.

```bash
jq empty sbom.json && echo "OK: valid JSON"
```

### 2. 필수 데이터 필드
- [ ] 형식 표시: CycloneDX는 `bomFormat` 값이 `CycloneDX`인가? SPDX는 `spdxVersion`(예: `SPDX-2.3`)이 있는가?
- [ ] 생성 정보: 생성 일시와 생성 도구(이름과 버전)가 기재되어 있는가? ([제출 요구사항](../requirements/)의 메타데이터 절 참고)
- [ ] Metadata: 최상위 컴포넌트(납품 프로젝트)의 이름과 버전이 정확한가?
- [ ] Components: 포함된 라이브러리 목록이 실제와 일치하는가?

### 3. 의존성 완전성 확인
전이적 의존성 누락은 가장 흔한 반려 사유입니다. 아래 항목을 반드시 확인하시기 바랍니다.
- [ ] 직접 의존성(프로젝트가 직접 선언한 라이브러리)이 모두 포함되어 있는가?
- [ ] 전이적 의존성(직접 의존성이 내부적으로 사용하는 라이브러리)이 포함되어 있는가?
- [ ] SBOM 생성 전 빌드(또는 패키지 설치)를 완료하였는가? (예: `npm install`, `mvn package`, `pip install`)
- [ ] 컴포넌트 수가 합리적인가? (직접 의존성만 몇 개인 프로젝트에서 총 컴포넌트 수가 10개 미만이라면 전이적 의존성이 누락되었을 가능성이 높음)
  생성 도구마다 개수가 다르면 빌드 대상과 의존성 범위가 같은지 먼저 확인합니다. 앱 자체나 잠금 파일(`package-lock.json` 등)을 별도 컴포넌트로 세었는지 살펴본 뒤 패키지 이름과 버전, 의존 관계를 대조합니다.
- [ ] Maven·Gradle 프로젝트를 Syft로만 스캔하지 않았는가? Syft는 `pom.xml`이나 빌드 스크립트의 직접 선언만 읽어 전이 의존성이 빠집니다. cdxgen이나 언어별 CycloneDX 플러그인을 사용하시기 바랍니다.
- [ ] npm 개발 의존성을 포함해야 하는데 빠지지 않았는가? Syft는 기본값으로 제외하므로 `SYFT_JAVASCRIPT_INCLUDE_DEV_DEPENDENCIES=true`를 지정해야 포함됩니다.
- [ ] 서버 납품인 경우 OS 패키지가 포함되어 있는가? 애플리케이션 소스만 스캔하면 설치된 rpm/dpkg 패키지가 통째로 빠집니다. 선언 파일과 함께 납품 파일시스템을 한 번 스캔했다면 SBOM 하나에 OS 패키지와 자체 프로그램이 모두 있는지 확인합니다. 절차는 [SBOM 생성 방법](../creation-guide/#서버-납품)의 서버 납품 절을 참고하세요.

### 4. 식별자 (PURL) 확인
SK텔레콤 시스템은 PURL로 취약점을 매핑합니다. 가장 중요한 항목입니다.
- [ ] 모든 컴포넌트(`components`) 객체 안에 `purl` 필드가 존재하는가? (`type`이 `file`, `operating-system`인 항목과, [제출 요구사항 5절](../requirements/#5-자체개발-구성요소)에서 PURL 없이 접수하는 구성요소는 제외)
- [ ] purl 보유 컴포넌트 수가 전체 컴포넌트 수와 일치(또는 근접)하는가?
- [ ] PURL 형식이 표준(`pkg:type/namespace/name@version`)을 따르는가?
- [ ] PURL 타입이 Package URL 규격에 정의된 것인가? 도구가 지어낸 타입(예: `pkg:applications/`)은 형식 검사를 통과해도 조회할 저장소를 특정할 수 없어 매칭에 실패합니다.
- [ ] 네임스페이스가 필수인 타입(`maven`, `golang`, `github`, `composer`, `swift`, `rpm`, `deb`, `apk` 등)에서 그 자리가 비어 있지 않은가? Maven이라면 groupId가 `pkg:maven/org.slf4j/jcl-over-slf4j@2.0.15`처럼 별도 자리에 있어야 하며, `pkg:maven/org.slf4j.jcl-over-slf4j@2.0.15`처럼 이름과 이어 붙으면 반려됩니다.
- [ ] 네임스페이스에 회사 이름이나 웹사이트 주소가 들어가지 않았는가? `pkg:maven/The%2BApache%2BSoftware%2BFoundation/poi@5.4.1`처럼 벤더 문자열이 groupId 자리에 들어가면 저장소에 없는 좌표가 됩니다.
- [ ] PURL 내에 특수문자 등이 올바르게 인코딩되었는가?
- [ ] PURL이 실제 설치된 것과 같은 배포판·버전을 가리키는가? 예를 들어 RHEL 서버인데 `pkg:deb/debian/...`으로 선언되어 있으면, 형식은 올바르므로 매칭은 성공하지만 실제와 무관한 컴포넌트의 취약점이 보고됩니다.
- [ ] rpm/deb/apk 패키지의 배포판이 네임스페이스(타입과 패키지 이름 사이)에 있는가? 물음표 뒤 쿼리 파라미터(`?distro=...`)에만 있으면 인식되지 않아 네임스페이스가 빈 것과 동일하게 반려됩니다.
- [ ] 바이너리 스캔에서 purl 없는 항목이 생기지 않았는가? Syft의 바이너리 카탈로거는 생태계를 특정하지 못한 항목을 purl 없이 남길 수 있습니다. 해당 항목은 제거하거나 실제 컴포넌트로 보완합니다.

아래 명령으로 purl 개수를 직접 확인하시기 바랍니다. 전체 컴포넌트 수와 purl 보유 수가 같아야 합니다. 제출 요구사항 5절에 따라 PURL 없이 적은 구성요소가 있으면 그 개수만큼 차이가 나는 것은 정상입니다.

```bash
# CycloneDX: 두 값이 같아야 한다
# type이 file, operating-system인 항목은 PURL 요구에서 제외되므로 세지 않는다
jq '[.components[] | select(.type != "file" and .type != "operating-system")] | length' sbom.json              # 전체 컴포넌트 수
jq '[.components[] | select(.type != "file" and .type != "operating-system") | select(.purl)] | length' sbom.json  # purl 보유 수

# SPDX: 전체 패키지 수와 purl(externalRef) 보유 패키지 수
jq '.packages | length' sbom.json
jq '[.packages[] | select(any(.externalRefs[]?; .referenceType == "purl"))] | length' sbom.json

# CycloneDX: 네임스페이스가 필수인 타입인데 그 자리가 빈 개수 (0이어야 한다)
#   rpm/deb/apk의 배포판 누락과 maven의 groupId 누락이 함께 잡힌다
jq '[.components[] | (.purl // "")
     | select(test("^pkg:(alpm|apk|bitbucket|composer|deb|git|github|golang|huggingface|maven|qpkg|rpm|swift|virtual|vscode-extension)/[^/@?#]+([@?#]|$)"))
    ] | length' sbom.json

# CycloneDX: 규격에 없는 타입을 쓴 경우 그 타입 이름을 출력한다 (아무것도 나오지 않아야 한다)
curl -sO https://raw.githubusercontent.com/package-url/purl-spec/main/purl-types-index.json
jq -r --slurpfile ok purl-types-index.json '
  [.components[] | (.purl // "") | select(startswith("pkg:")) | capture("^pkg:(?<t>[^/@?#]+)").t]
  | unique - $ok[0] | .[]' sbom.json
```

> purl 보유 수가 0이거나 전체 컴포넌트 수보다 현저히 적으면 제출하지 마십시오. 원인과 재생성 방법은 [자주 발생하는 반려 사유](../rejection-reasons/)를 참고하십시오.

## 검증 도구

### BomLens 자동 검증 (권장)

[BomLens](../skt-scanner/)의 SBOM 분석 기능은 위 체크리스트의 2~4번을 포함해 [제출 요구사항](../requirements/)을 자동으로 점검합니다. 제출 전에는 아래처럼 `--conformance-profile skt-submission`을 붙여 SK텔레콤 심사와 같은 기준(PURL 포함률 100%, `pkg:generic` 식별자 없음)으로 확인하시기 바랍니다.

```bash
./scripts/bomlens.sh --project my-app --version 1.0.0 \
  --analyze "./my-app_1.0.0_bom.json" \
  --conformance-profile skt-submission \
  --lang ko \
  --generate-only
```

실행하면 `my-app_1.0.0/` 폴더에 적합성 리포트(`my-app_1.0.0_conformance.html`)가 생성됩니다. 리포트가 자동으로 확인하는 항목은 다음과 같습니다.

| 검사 항목 | 체크리스트 대응 |
|-----------|-----------------|
| 스펙 버전 범위 (CycloneDX 1.3~1.7, SPDX 2.2~2.3) | 2. 필수 데이터 필드 |
| 생성 일시, 생성 도구, 최상위 컴포넌트 이름·버전 | 2. 필수 데이터 필드 |
| 모든 컴포넌트의 이름·버전 | 2. 필수 데이터 필드 |
| 직접·전이적 의존성 포함 여부 | 3. 의존성 완전성 확인 |
| PURL 보유율, 표준 형식(`pkg:type/name@version`), `pkg:generic` 금지, 규격에 정의된 타입, 네임스페이스 필수 타입의 네임스페이스 | 4. 식별자 (PURL) 확인 |
| 라이선스·해시 보유율 (권장 항목) | - |

결과가 fail이면 어떤 컴포넌트가 어느 항목에 미달하는지 목록으로 표시되므로, 해당 부분을 보완해 SBOM을 다시 생성한 뒤 재검증하면 됩니다. 웹 UI(`--ui` 실행 후 SBOM 업로드)에서도 같은 검증을 할 수 있으며, SBOM 업로드에는 이 기준이 기본값으로 적용됩니다. 웹 UI나 데스크톱 앱에서 직접 스캔할 때는 적합성 검사 기준을 SKT 제출 기준으로 바꾸시기 바랍니다.

BomLens로 SBOM을 생성했다면 생성할 때 같은 검사를 거친 적합성 리포트가 함께 만들어지므로, 그 리포트로 제출 전 점검을 할 수 있습니다. 생성 명령에 `--conformance-profile skt-submission`을 붙이면 SK텔레콤 심사 기준으로 확인됩니다. [자체개발 구성요소](../requirements/#5-자체개발-구성요소)를 선언한 SBOM을 `--analyze`로 다시 검사할 때도 `--conformance-profile skt-submission`을 붙이세요. 이 기준에서는 생성할 때와 같은 PURL 예외가 적용됩니다(BomLens v1.17.0 이상). 옵션을 빼거나 다른 기준을 지정하면 `--analyze`에서 예외가 적용되지 않아 이 구성요소가 PURL이 없는 것으로 표시됩니다.

BomLens가 만든 SBOM을 `--analyze`로 다시 검사하려면 `-o`로 다른 결과 폴더를 지정하세요(예: `-o check`). 생성할 때와 같은 결과 폴더, 같은 `--project`와 `--version`으로 실행하면 입력한 SBOM 파일이 이전 실행의 결과로 간주되어 삭제됩니다.

### CycloneDX Validator (스키마 검사)

*   CycloneDX Validator: [https://cyclonedx.github.io/cyclonedx-web-tool/](https://cyclonedx.github.io/cyclonedx-web-tool/) (페이지에서 Validate 메뉴 선택)

CycloneDX 파일이 표준 스키마에 맞는지 확인하는 온라인 도구입니다. JSON 문법과 형식 오류(체크리스트 1번)를 설치 없이 빠르게 확인할 때 유용합니다. 다만 스키마 검사만 수행하므로, 통과하더라도 2~4번(필수 필드, 의존성 완전성, PURL)을 충족한다는 뜻은 아닙니다. SPDX 파일은 이 도구로 검사할 수 없으므로, BomLens 자동 검증(`--analyze`는 SPDX도 받습니다)을 이용하세요.

## 관련 문서

- [자주 발생하는 반려 사유](../rejection-reasons/): 반려 사유별 원인과 해결 방법
- [제출 요구사항](../requirements/): 필수 데이터 필드 및 PURL 형식 상세 안내. 합격 기준을 충족하는 예시 SBOM 파일 포함
- [제출 절차](../submission/): 체크리스트 통과 후 제출 방법
- [BomLens](../skt-scanner/): 체크리스트 항목을 충족하는 SBOM을 생성하는 도구

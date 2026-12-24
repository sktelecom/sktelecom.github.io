---
title: "BomLens"
linkTitle: "BomLens로 생성하기"
weight: 3
type: docs
description: >
  BomLens로 SK텔레콤 정책에 맞는 SBOM을 생성하는 방법을 안내합니다.
---

## BomLens

BomLens는 공급사가 Docker 환경에서 SK텔레콤 정책에 맞는 산출물을 생성할 수 있는 오픈소스 도구입니다. 로컬에 언어별 도구를 따로 설치하지 않아도 여러 언어를 분석해 CycloneDX(JSON) 산출물을 만듭니다.

이 페이지는 제출과 관련된 산출물과 제출 전 점검만 다룹니다. 설치, 실행 방법, 전체 옵션, 웹 UI 등 사용법은 아래 BomLens 문서가 정본입니다. 이 가이드는 BomLens v1.17.0 이상을 기준으로 하므로 [최신 릴리스](https://github.com/sktelecom/bomlens/releases/latest)를 사용하시기 바랍니다.

> [github.com/sktelecom/bomlens](https://github.com/sktelecom/bomlens)
>
> 버그 제보, 기능 제안, Pull Request 기여를 환영합니다.

## 생성되는 산출물

실행하면 다음 산출물이 `{프로젝트}_{버전}/` 하위 폴더에 기본으로 생성됩니다. 제출하는 파일은 이름이 `_bom.json`으로 끝나는 SBOM 하나이고, 나머지는 자체 점검에 쓰는 자료입니다. `--all`을 붙이면 SPDX 2.3 사본도 만듭니다. `--no-report`를 붙이면 고지문, 보안 보고서, 오픈소스위험분석보고서가 생기지 않으므로 제출용 스캔에는 붙이지 마시기 바랍니다.

| 산출물 | 파일 | 용도 |
|--------|------|------|
| SBOM | `{프로젝트}_{버전}_bom.json` | CycloneDX 1.6 구성요소 명세 (제출하는 파일) |
| 오픈소스 고지문 | `{프로젝트}_{버전}_NOTICE.{txt,html}` | 라이선스 의무 이행을 위한 고지문 |
| 보안 보고서 | `{프로젝트}_{버전}_security.{json,md,html}` | 알려진 취약점 목록. 납품 전 취약점 점검에 사용 |
| 오픈소스위험분석보고서 | `{프로젝트}_{버전}_risk-report.{md,html}` | 라이선스와 취약점 위험 집계 |
| 적합성 리포트 | `{프로젝트}_{버전}_conformance.{json,md,html}` | 제출 품질 기준 충족 여부와 누락 항목 |

적합성 리포트는 BomLens가 제출된 SBOM에 적용하는 것과 같은 검사의 결과이므로, 제출 전 점검에 그대로 쓸 수 있습니다. 생성 명령에 `--conformance-profile skt-submission`을 붙이면 SK텔레콤 심사 기준(PURL 포함률 100%, `pkg:generic` 없음)으로 확인됩니다. 이 옵션이 없으면 더 느슨한 기본 기준으로 판정하므로 제출용 스캔에는 항상 붙이시기 바랍니다. 데스크톱 앱과 웹 UI에서는 스캔 설정의 출력 형식에서 적합성 검사 기준을 SKT 제출 기준으로 바꿉니다([직접 만든 SBOM을 제출할 때](https://sktelecom.github.io/bomlens/ko/guides/supplier-sbom/)).

```bash
# --target에 스캔할 소스 폴더를 지정한다. 생략하면 현재 폴더를 스캔한다
./scripts/bomlens.sh --project myserver --version 1.0.0 \
  --target /path/to/app-source \
  --conformance-profile skt-submission --generate-only
```

Windows에서는 `./scripts/bomlens.sh`를 `scripts\bomlens.bat`로 바꿔 한 줄로 실행합니다(Git Bash 필요).

```bat
scripts\bomlens.bat --project myserver --version 1.0.0 --target C:\work\app-source --conformance-profile skt-submission --generate-only
```

실행이 끝나면 마지막에 나오는 `Components:` 개수가 예상한 규모인지 확인합니다. 0개이거나 너무 적으면 `--target`이 잘못되었을 수 있습니다. 구성요소가 하나도 없으면 제출 기준 적합성 검사는 실패합니다. 일부만 찾은 경우에는 통과할 수 있으므로 판정과 함께 개수도 확인하시기 바랍니다.

통과 여부는 생성할 때 함께 만들어진 적합성 리포트나 웹 UI의 적합성 검사 화면에서 확인하면 되며, 다시 검사할 필요는 없습니다. 이미 만들어진 SBOM을 `--analyze`로 다시 검사할 때는 `-o`로 다른 결과 폴더를 지정하세요. 같은 결과 폴더와 같은 `--project`, `--version`으로 실행하면 입력한 SBOM 파일이 이전 실행의 결과로 간주되어 삭제됩니다. 자체개발 구성요소를 선언한 경우의 주의사항은 [검증 체크리스트](../checklist/#bomlens-자동-검증-권장)를 참고하세요.

```bash
./scripts/bomlens.sh --analyze myserver_1.0.0/myserver_1.0.0_bom.json --project myserver --version 1.0.0 \
  --conformance-profile skt-submission -o check --generate-only
```

## 시작하기

BomLens는 Docker 위에서 동작하므로 Docker 엔진 20.10 이상이 필요합니다. 설치와 첫 SBOM 생성은 [시작하기](https://sktelecom.github.io/bomlens/ko/start/first-scan/)를, 명령줄이 익숙하지 않다면 설치형 앱과 웹 UI를 안내하는 [명령줄 없이 시작하기](https://sktelecom.github.io/bomlens/ko/start/no-cli/)를 따릅니다. 제출 전까지는 `--generate-only` 옵션으로 로컬에 파일만 생성하기를 권장합니다.

## 더 알아보기

도구 사용법의 정본은 저장소 문서입니다.

| 주제 | 문서 |
|------|------|
| 설치, 첫 SBOM, 웹 UI | [시작하기](https://sktelecom.github.io/bomlens/ko/start/first-scan/) |
| 전체 옵션, 언어별, CI/CD | [CLI 레퍼런스](https://sktelecom.github.io/bomlens/ko/reference/cli/) |
| 입력 형태별 시나리오 | [입력 시나리오](https://sktelecom.github.io/bomlens/ko/guides/by-input/) |
| 고지문·보안 보고서 | [리포트 가이드](https://sktelecom.github.io/bomlens/ko/guides/reports/) |
| 서버(OS + 애플리케이션) 납품 | [서버 납품 가이드](https://sktelecom.github.io/bomlens/ko/guides/server-delivery/) |
| 리눅스 서버와 장비(배포판 + 자체 프로그램) 납품 | [리눅스 장비 SBOM 가이드](https://sktelecom.github.io/bomlens/ko/guides/linux-device/) |

## 다음 단계

SBOM을 생성한 뒤 [검증 체크리스트](../checklist/)로 파일을 확인하고 [제출 절차](../submission/)에 따라 제출합니다. 필수 데이터 필드는 [제출 요구사항](../requirements/), SKT 도구 대신 cdxgen, Syft 등을 직접 쓰는 방법은 [SBOM 생성 방법](../creation-guide/)을 참고하세요.

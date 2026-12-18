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

이 페이지는 제출과 관련된 산출물과 제출 전 점검만 다룹니다. 설치, 실행 방법, 전체 옵션, 웹 UI 등 사용법은 아래 BomLens 문서가 정본입니다.

> [github.com/sktelecom/bomlens](https://github.com/sktelecom/bomlens)
>
> 버그 제보, 기능 제안, Pull Request 기여를 환영합니다.

## 생성되는 산출물

실행하면 다음 산출물이 `{프로젝트}_{버전}/` 하위 폴더에 생성됩니다. SBOM, 오픈소스위험분석보고서, 적합성 리포트는 기본으로 생성되고, 오픈소스 고지문은 `--notice`를 붙여야 생성됩니다. `--all`은 `--notice`, `--security`(보안 리포트), `--spdx`(SPDX 2.3 사본)를 한 번에 켭니다. 오픈소스위험분석보고서는 `--no-report`로 끌 수 있으며, 적합성 리포트는 항상 생성됩니다(현재 끄는 옵션 없음).

| 산출물 | 파일 | 용도 |
|--------|------|------|
| SBOM | `{프로젝트}_{버전}_bom.json` | CycloneDX 1.6 구성요소 명세 (납품 기준 산출물) |
| 오픈소스 고지문 | `{프로젝트}_{버전}_NOTICE.{txt,html}` | 라이선스 의무 이행을 위한 고지문 |
| 오픈소스위험분석보고서 | `{프로젝트}_{버전}_risk-report.{md,html}` | 라이선스와 취약점 위험 집계 |
| 적합성 리포트 | `{프로젝트}_{버전}_conformance.{json,md,html}` | 제출 품질 기준 충족 여부와 누락 항목 |

적합성 리포트는 BomLens가 제출된 SBOM에 적용하는 것과 같은 검사의 결과이므로, 제출 전 점검에 그대로 쓸 수 있습니다. 생성 명령에 `--conformance-profile skt-submission`을 붙이면 SK텔레콤 심사 기준(PURL 포함률 100%, `pkg:generic` 없음)으로 확인됩니다.

`bomlens.sh`는 `scan-sbom.sh`의 새 이름입니다. 압축본에 `bomlens.sh`가 없으면 같은 옵션으로 `scan-sbom.sh`를 실행하세요 ([CLI 레퍼런스](https://sktelecom.github.io/bomlens/ko/reference/cli/)).

```bash
./scripts/bomlens.sh --project myserver --version 1.0.0 --conformance-profile skt-submission --generate-only
```

웹 UI의 통과/실패 판정 화면은 이미 만들어진 SBOM을 `--analyze`로 넣었을 때 나타납니다. 이때는 `-o`로 다른 결과 폴더를 지정하세요. 같은 결과 폴더와 같은 `--project`, `--version`으로 실행하면 입력한 SBOM 파일이 이전 실행의 결과로 간주되어 삭제됩니다. 자체개발 구성요소를 선언한 경우의 주의사항은 [검증 체크리스트](../checklist/#bomlens-자동-검증-권장)를 참고하세요.

```bash
./scripts/bomlens.sh --analyze myserver_1.0.0/myserver_1.0.0_bom.json --project myserver --version 1.0.0 -o check --generate-only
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
| 리눅스 장비(배포판 + 자체 프로그램) 납품 | [리눅스 장비 SBOM 가이드](https://sktelecom.github.io/bomlens/ko/guides/linux-device/) |

## 다음 단계

SBOM을 생성한 뒤 [검증 체크리스트](../checklist/)로 파일을 확인하고 [제출 절차](../submission/)에 따라 제출합니다. 필수 데이터 필드는 [제출 요구사항](../requirements/), SKT 도구 대신 cdxgen, Syft 등을 직접 쓰는 방법은 [SBOM 생성 방법](../creation-guide/)을 참고하세요.

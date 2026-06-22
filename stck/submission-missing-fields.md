# 제출 전 확인 필요 항목

이 문서는 이력서와 포트폴리오에 임시로 넣어 둔 기간, 역할 범위, 제출 대상에 따라 확인해야 할 항목을 모은 체크리스트입니다.

## 기간 확인

| 항목 | 현재 문서에 넣은 값 | 확인할 것 |
| --- | --- | --- |
| 회사명 표기 | 네이버클라우드, 티맥스클라우드, 티맥스데이터 | 정식 법인명과 영문 표기 필요 여부 확인 |
| 학력 | 2011.02-2015.08 | 학위명/전공 표기 확정 |
| 네이버클라우드 / MLOpsSystem | 2020.05-현재, 6년2개월 | 현재 재직 중 |
| 티맥스클라우드 / 데이터플랫폼 | 2018.04-2019.06, 1년3개월 | 프로젝트/조직명 표기 확인 |
| 티맥스데이터 / IaaS | 2015.08-2018.03, 2년8개월 | 프로젝트/조직명 표기 확인 |
| Kubernetes Operator 기반 MLOps 플랫폼 | 2020.05-현재 중, 세부 기간 확인 필요 | 실제 Operator/Workspace/Project/Zone 설계 기간 확인 |
| TensorFlow 기반 OCR/Vision 모델 서비스 | 2017.04-2022.07, 세부 기간 확인 필요 | OCR/Vision 모델 서비스 종료/전환 시점 확인 |
| HyperCLOVA X serving optimization | 2022.08-2023.11 timeline 확인됨 | 본인 담당 기간과 담당 범위 확인 |
| 인퍼런스 로그/토큰/과금 | 2020.05-현재 중, 세부 기간 확인 필요 | 실제 개발 기간 확인 |
| 모델 운영 관리 / CLOps | 2022.01-2023.12, 세부 기간 확인 필요 | 모니터링/헬스체크/파이프라인 담당 기간 확인 |
| E2E 테스트 시스템 | 2026.01-2026.04, 세부 기간 확인 필요 | 리팩터링 시작월과 운영 전환월 확인 |
| Istio / Kubeflow 운영 | 2020.05-현재 중, 세부 기간 확인 필요 | 설치/업그레이드/운영 기간 분리 여부 확인 |
| SDN / NFV 개발 | 2018.04-2019.06 | DPDK/SW L4LB 상세 프로젝트 기간과 회사 경력 기간 정합성 확인 |
| 데이터 플랫폼 개발 | 2015.08-2018.03 | 데이터 관리 워크플로우 실행 엔진 개발 범위 확인 |
| MWM BP Solver | 2014.06-2014.12 | 확정 가능 |
| SDN L2 Cloud Network | 2015.08-2018.03 중, 세부 기간 확인 필요 | 실제 프로젝트 기간 확인 |

## 역할 범위 확인

- `모델 throughput 50배 이상 개선`은 hcserve와 queue 도입을 포함한 serving 개선 성과로 표현할 것
  - 본인 담당 범위는 Executor 연동, healthcheck, 요청 상태·결과 처리 일부, request batching 일부 연동으로 한정
- `Continuous batching 기반 모델 서빙 서버 개발`에서 본인이 직접 구현한 범위와 협업 범위를 분리할 것
- `MLX Operator Workspace/Project/Zone/Auth` 설계가 실제 구현 범위인지, 설계/운영/개선 참여 범위인지 확인할 것
- `E2E Claude Diagnostic`이 실제 운영에 들어간 기능인지 PoC/개선안인지 확인할 것

## 제출 대상별 정리

### 사내 제출

- 내부 레포명, 클러스터명, 사내 도메인, 팀명 유지 가능
- 단, 민감한 URL, 계정, 비밀번호, 내부 대시보드 주소는 제거 권장

### 외부 제출

- `knv3r`, `kpb4r`, `mlx.navercorp.com`, 내부 registry/domain, 내부 repo URL은 익명화
- `CLOps`, `HyperCLOVA X`, `MLX` 등 공개 가능한 명칭만 남길지 확인
- `Slack/PagerDuty`, `Claude Diagnostic` 등 도구명 공개 가능 여부 확인
- references PDF를 그대로 제출해도 되는지 확인

## 문서 상태

- 제출용 이력서: [llm-systems-resume-submission.md](/Users/user/code/prop/stck/llm-systems-resume-submission.md)
- 제출용 포트폴리오: [llm-systems-portfolio.md](/Users/user/code/prop/stck/llm-systems-portfolio.md)
- 이력서 준비 문서: [llm-systems-resume-prep.md](/Users/user/code/prop/stck/llm-systems-resume-prep.md)
- 포트폴리오 준비 문서: [llm-systems-portfolio-prep.md](/Users/user/code/prop/stck/llm-systems-portfolio-prep.md)

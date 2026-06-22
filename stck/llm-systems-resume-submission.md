# 장다현 이력서

## 기본 정보

- 이름: 장다현
- 총 경력: 10년+
- 학력: Electrical Engineering / Computer division

## 학력

- 2011.02 - 2015.08 | Electrical Engineering / Computer division | 학점 3.49/4.30
- 졸업논문: [Why Is HTTP Adaptive Streaming So Hard?](https://dl.acm.org/doi/abs/10.1145/2797022.2797031), ACM APSys 2015, 공저자

## 경력 사항

| 회사명 | 팀/조직 | 근무 기간 | 주요 담당 업무 |
| --- | --- | --- | --- |
| 네이버클라우드 | MLOpsSystem | 2020.05 - 현재 | Kubernetes Operator 기반 MLOps 플랫폼 개발, 모델 서버 및 서빙 런타임 개발, 인퍼런스 로그/토큰 사용량/과금, 헬스체크·모니터링·E2E 테스트, Istio/Kubeflow 운영 |
| 티맥스데이터 | 데이터 플랫폼팀 | 2018.04 - 2019.06 | 데이터 관리 워크플로우 실행 엔진 개발 |
| 티맥스클라우드 | 클라우드인프라팀 | 2015.08 - 2018.03 | SDN L2 소프트웨어 스위치 라우팅 룰 개발, NFV 고성능 패킷 처리 구조 및 데이터 플레인 로직 개발 |

## 프로필 요약

Kubernetes 기반 MLOps 플랫폼과 모델 서빙 인프라를 개발해 온 엔지니어입니다. 모델 배포·추론 운영에 필요한 인증/인가, 비동기 인퍼런스 연동, 로그·사용량 집계, 모니터링·과금·E2E 테스트 시스템을 주로 다뤘습니다.

## 핵심 역량

- Kubernetes Operator 기반 MLOps 플랫폼 설계 및 개발
- LLM/딥러닝 모델 서빙 인프라 및 인퍼런스 API server 개발
- OCR/Vision 모델 관리, 학습, 배치/온라인 추론 서비스 백엔드 개발
- Rust 기반 LLM 모델 서빙 API Server 개발
- continuous batching 기반 모델 엔진 연동, 요청 검증, stream/non-stream 응답 처리, 상태 확인, 운영 지표 조회 경로 개발
- Kubeflow, Istio 기반 ML 플랫폼 설치·운영·버전 업그레이드
- Workspace/Project 기반 MLOps control plane 리소스 모델링
- Workspace에 할당된 자원을 하위 Project들이 나눠 쓰는 리소스 모델링
- APIKey, ServiceAccount, 인증/인가, 프로젝트별 접근 제어 구현
- 인퍼런스 로그 적재, 토큰 사용량 telemetry 집계, 사용량 기반 과금 시스템 개발
- 모델 운영 관리: telemetry 수집, 모니터링, 프로젝트별 대시보드, 헬스 체크, 알림 라우팅, 장애 감지 시스템 개발
- Prometheus/VictoriaMetrics/Grafana 기반 telemetry 수집과 프로젝트별 지표 격리 설계
- Argo Workflows, Kubeflow Pipelines 기반 ML 파이프라인 운영 연계
- 사내 E2E 테스트, 장애 모니터링, 릴리즈 검증 자동화
- Chainsaw, Argo Workflows, Argo CD, Kustomize 기반 E2E synthetic probe 및 6개 클러스터 GitOps 배포 경험
- failure category 자동 분류, Grafana/Slack/PagerDuty 알림, 온콜 진단 체계 구축 경험

## 기술 경험

### Backend / Model Serving 경험

- Python 비동기 서버 개발
- OCR/Vision 모델 관리, 학습, 배치/온라인 추론 서비스 백엔드 개발
- 모델 서버 패키징 및 배포 구조 설계
- Rust 기반 모델 서빙 API/router 계층 개발
- Continuous batching 기반 모델 실행 엔진을 API/router 계층에서 연동
- 비동기 queue 기반 추론 처리에서 Executor/healthcheck 연동 개발
- 비동기 추론 요청 처리 및 지연 인퍼런스 구조 연동 경험
- 모델 추론 요청 처리, streaming response, logging, token usage 집계
- 모델 패키지 난독화 및 보호 기능 적용

### MLOps / Kubernetes 경험

- Kubernetes Operator, CRD, Controller, Webhook
- Workspace / Project 기반 리소스 모델 설계
- Workspace 하위 Project 구조 및 Workspace 기준 리소스 할당 구조 경험
- RBAC, Role, ServiceAccount, APIKey 기반 인증/인가 및 project isolation
- Kubeflow 설치 및 운영
- Istio 기반 ingress, routing, authorization policy 운영
- Kustomize/manifest 관리 및 버전 업그레이드
- E2E 테스트 및 장애 모니터링 시스템 구축
- Chainsaw YAML 기반 E2E 테스트 시나리오 작성 및 Argo Workflows CronWorkflow 운영
- Argo CD ApplicationSet, Kustomize overlay, SealedSecrets 기반 멀티클러스터 테스트 배포
- cluster-admin / cluster-member 컨텍스트 분리 기반 RBAC 회귀 검증

### Observability / Operations

- 모델 serving telemetry 수집 및 운영 데이터화
- 인퍼런스 로그 적재
- 토큰 사용량 및 리소스 사용량 집계
- 프로젝트별 워크로드 헬스체크
- node-exporter, dcgm-exporter, kube-state-metrics, custom exporter 기반 모니터링 지표 수집
- 프로젝트별 Prometheus/Grafana 제공 및 지표 격리
- VictoriaMetrics 기반 중앙 지표 저장소 전환/운영 연계 경험
- 장애 감지, 알림, E2E 테스트 결과 모니터링
- Grafana alert webhook 기반 알림 가공 및 메일/메신저 채널 전달 구조
- E2E failure category, e2e-report, chainsaw log, failure context 기반 장애 진단 체계
- Prometheus 기반 지표, Grafana dashboard, Slack webhook, PagerDuty 기반 반복 실패 알림
- synthetic probe 기반 Cilium CNI, Istio xDS, admission webhook 부담 신호 감지
- 사용량 기반 과금 시스템 개발

### Systems / Networking 경험

- DPDK 기반 SW L4LB 개발 경험
- connection tracking, Maglev consistent hash 기반 routing 구조 개발 경험
- 저지연·고처리량 데이터 플레인에서 queue, memory, routing 병목을 다룬 경험

## 주요 프로젝트

### Kubernetes Operator 기반 MLOps 플랫폼 개발 (2020.05 - 현재)

Kubernetes Operator 기반으로 Workspace와 Project를 구조화하고, 사용자와 프로젝트별 권한을 세분화한 MLOps 플랫폼을 개발했습니다. 하나의 Workspace 안에 여러 Project가 속하고, Workspace에 할당된 자원을 하위 Project들이 나눠 쓰는 구조로 리소스 모델을 설계했습니다. 플랫폼 사용자가 모델 학습·배포·추론 리소스를 안전하게 생성하고 운영할 수 있도록 인증/인가, RBAC, APIKey, ServiceAccount 기반 접근 제어를 구현했습니다.

주요 업무:

- Kubernetes Operator 기반 MLOps 플랫폼의 Workspace/Project 리소스 모델 설계 및 구현
- Workspace는 테넌트/조직/리소스 할당 경계, Project는 Workspace 하위의 워크로드/권한/과금 경계로 분리해 리소스 모델링
- 사용자·프로젝트별 Role/RBAC 구조화 및 인증/인가 시스템 개발
- APIKey, ServiceAccount 기반 접근 제어 및 권한 모델 구현
- Principal Mapper 이후 service 권한 판단 경로와 principal/project header 기반 Istio 정책 평가 경로로 분리되는 구조 설계
- 비동기 지연 인퍼런스 기능의 Executor/상태 처리 연동
- 프로젝트별 워크로드 헬스체크, 모니터링, 대시보드 제공
- 프로젝트별 모니터링, 헬스체크, E2E 테스트, Istio/Kubeflow 운영 시스템과 연계

### 사내 E2E 테스트 및 장애 모니터링 시스템 (2026.01 - 2026.04)

MLOps 플랫폼의 주요 기능을 지속적으로 검증하는 사내 E2E 테스트와 장애 모니터링 시스템을 개발하고, 이를 6개 클러스터에 GitOps로 배포되는 synthetic probe 및 온콜 진단 체계로 확장했습니다.

주요 업무:

- Chainsaw 기반 E2E 테스트를 general/serving/storage/data/failure 프로파일로 구성하고 Argo Workflows CronWorkflow로 주기 실행
- Argo CD ApplicationSet과 Kustomize overlay로 사내망/Naver Cloud Platform 6개 클러스터에 E2E 테스트 시스템 배포
- flaky 테스트 안정화를 위해 단발 assertion을 연속 성공 기준으로 전환
- cluster-admin/cluster-member 컨텍스트를 분리해 RBAC 회귀 감지
- e2e-report, chainsaw log, failure context 기반 failure category 자동 분류와 Grafana/Slack/PagerDuty 알림 라우팅을 구성해 반복 장애의 1차 진단 비용 감소

### Rust 기반 LLM 모델 서빙 API Server 개발 (2022.08 - 2023.11)

사내 LLM 모델 서빙 런타임의 Rust 기반 router 컴포넌트를 개발했습니다. 담당 범위는 continuous batching 기반 모델 엔진 실행 경로를 외부 API로 노출하는 API server/router 계층이었습니다. 모델 실행 엔진이나 엔진 내부 스케줄링 자체가 아니라, 외부 REST API와 내부 엔진 사이에서 요청 검증, 엔진 선택, gRPC 스트림 중계, healthcheck, 운영 지표 노출을 담당했습니다.

주요 업무:

- Rust 기반 텍스트 생성, feature 생성, tokenization, 모델 정보 조회, 상태 확인, 운영 지표 조회 API 개발
- tokenizer 기반 입력 검증, max input length, max total tokens, stop sequence 제한 처리
- 요청 queue, 전체/엔진별 동시 처리 한도, 과부하 응답 처리
- continuous batching 기반 모델 엔진과 gRPC로 통신하는 엔진별 client 경로 연동
- 엔진별 상태와 처리 예상 시간을 수집해 요청 대상 엔진 선택
- streaming 응답은 스트리밍 이벤트로, non-streaming 응답은 JSON 응답으로 변환
- client 연결 종료 또는 streaming 응답 전달 실패 시 엔진 요청 취소 처리
- 요청 대기, 추론 처리, 첫 토큰 응답, 사용량, 엔진 지연 등 운영 telemetry 노출

### 모델 운영 관리: Telemetry / Alert / 로그·사용량·과금 (2022.01 - 현재)

모델 배포 이후 운영에 필요한 telemetry 수집, 프로젝트별 대시보드, 엔드포인트 헬스 체크, 알림 라우팅, 인퍼런스 로그, 토큰 사용량 집계, 사용량 기반 과금 시스템을 개발·운영했습니다.

주요 업무:

- node-exporter, dcgm-exporter, kube-state-metrics, platform custom exporter, executor metrics 기반 telemetry 수집 구조 개발
- 프로젝트별 Prometheus/Grafana 제공 및 지표 격리 구조 개발
- 모델 endpoint health check 설정을 기반으로 주기 요청을 수행하고 응답 telemetry를 생성하는 구조 개발
- non-2xx 응답 등 비정상 상태를 Grafana alert와 알림 라우팅 컴포넌트로 연결해 사용자 채널로 전달
- 인퍼런스 로그 적재 및 토큰 사용량 telemetry 집계 기능 개발
- 사용량 기반 과금 시스템 개발
- Argo Workflows와 Kubeflow Pipelines를 멀티테넌트 MLOps 구조에 맞게 통합하는 운영 구조 설계

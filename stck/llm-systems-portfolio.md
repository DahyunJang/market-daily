# 장다현 포트폴리오

## 프로젝트 목차

| 프로젝트 | 기간 | 핵심 키워드 |
| --- | --- | --- |
| Kubernetes Operator 기반 MLOps 플랫폼 | 2020.05 - 현재 | 리소스 구조화, 인증/인가, Workspace, Project |
| 사내 E2E 테스트 및 장애 모니터링 시스템 | 2026.01 - 2026.04 | Chainsaw, Argo Workflows, GitOps, failure category, synthetic probe |
| Rust 기반 LLM 모델 서빙 API Server 개발 | 2022.08 - 2023.11 | Rust, HTTP API server, gRPC, continuous batching, 모델 엔진 연동, request routing, telemetry |
| 모델 운영 관리: Telemetry / Alert / 로그·사용량·과금 | 2022.01 - 현재 | Telemetry, health check, alert routing, inference log, token usage, billing |

## Kubernetes Operator 기반 MLOps 플랫폼

프로젝트 기간: 2020.05 - 현재

### 목표

Kubeflow, Knative/KServe 기반 ML 플랫폼 위에 사내 MLOps 플랫폼 기능을 제공하는 Kubernetes Operator를 개발했습니다. Kubeflow의 기본 multi-tenancy만으로는 조직/프로젝트 단위 권한, 프로젝트별 모니터링, 외부 트래픽 라우팅, 표준 machine type, APIKey 기반 접근 제어를 충분히 제공하기 어려웠기 때문에, 플랫폼 리소스 구조화와 인증/인가 설계를 분리해 control plane을 구성했습니다.

### Workspace / Project 구조화

Workspace와 Project를 각각 다른 책임을 가진 플랫폼 리소스로 정의했습니다. 하나의 Workspace 안에 여러 Project가 속하며, Workspace에 할당된 자원을 하위 Project들이 나눠 쓰는 구조로 모델링했습니다. Workspace는 조직, 사용자 소속, 리소스 할당을 묶는 상위 단위로 두고, Project는 워크로드·권한·과금의 경계로 두었습니다.

- Workspace: 사용자, 그룹, 여러 Project, 리소스 할당을 묶는 테넌트 경계
- Project: Workspace에 속하며, 모델 학습, 서빙, 파이프라인, 로그, 사용량, 과금이 귀속되는 작업 단위
- Workspace에 할당된 자원을 하위 Project들이 quota와 권한 정책에 따라 나눠 사용
- Project 생성 시 namespace, quota, RoleBinding, ServiceAccount, Secret, endpoint, monitoring 리소스가 Operator reconciliation으로 생성되도록 설계

```mermaid
flowchart LR
    Workspace["Workspace<br/>조직 / 멤버 / 리소스 할당"] --> Project["Project<br/>워크로드 / 권한 / 과금"]
    Project --> Resources["Namespace / RBAC / Quota"]
```

### 인증 및 인가 설계

사용자 계정, APIKey, ServiceAccount 요청이 서로 다른 경로로 들어오더라도 같은 workspace/project role 모델로 평가되도록 인증/인가 흐름을 정리했습니다. Principal Mapper가 요청 주체를 정규화한 뒤, service 권한 판단 경로와 header 기반 Istio 정책 평가 경로로 나뉘도록 설계했습니다.

- API Gateway에서 사용자/APIKey/ServiceAccount 요청을 수신하고 인증 컨텍스트를 전달
- Principal Mapper가 APIKey와 ServiceAccount를 플랫폼 요청 주체(principal)로 정규화
- Service 호출 경로에서는 Platform API Server가 요청 action, resource, workspace/project context를 구성하고 Policy Decision Service가 권한을 평가
- Istio 정책 경로에서는 principal/project header를 보강해 Istio AuthorizationPolicy에서 평가되도록 연결

```mermaid
flowchart LR
    Request["User / APIKey / ServiceAccount"] --> Gateway["API Gateway<br/>인증 context 전달"]
    Gateway --> Mapper["Principal Mapper<br/>요청 주체 정규화"]
    Mapper --> API["Platform API Server<br/>권한 판단 context 구성"]
    Mapper --> Header["Header Enrichment<br/>principal / project"]
    API --> PDP["Policy Decision Service<br/>role 평가"]
    PDP --> Service["Backend Service<br/>요청 처리"]
    Header --> Istio["Istio AuthorizationPolicy<br/>헤더 기반 평가"]
    Istio --> Service
```

### 담당 업무

#### 구조화

- Workspace/Project 리소스 모델 설계 및 구현
- Workspace는 테넌트/조직/리소스 할당 경계, Project는 Workspace 하위의 워크로드/권한/과금 경계로 분리
- Workspace에 할당된 자원을 Project별 quota와 권한 정책으로 나눠 쓰는 구조 설계
- namespace, quota, RoleBinding, ServiceAccount, Secret, network policy 기반 project isolation 구조 설계
- 프로젝트별 워크로드 헬스체크, 모니터링, 대시보드, 과금 기능을 Project 리소스 모델과 연결

#### 인증 및 인가

- 사용자·프로젝트별 Role/RBAC 구조화
- APIKey, ServiceAccount, workspace/project role 기반 권한 모델 설계
- Principal Mapper 기반 APIKey/ServiceAccount 요청 주체 정규화 구조 연계
- Policy Decision Service 기반 workspace/project role 평가 흐름 연계
- Principal Mapper 이후 service 권한 판단 경로와 principal/project header 기반 Istio 정책 평가 경로로 분리되는 구조 설계
- Istio, Kubeflow 설치, 매니페스트 관리 및 버전 업그레이드

### 효과

- Kubeflow/KServe 위에서 부족했던 조직/프로젝트 단위 multi-tenancy를 Workspace/Project 리소스 모델로 보완
- 프로젝트 생성 시 namespace, quota, RBAC, ServiceAccount, Secret, endpoint, monitoring 리소스가 Operator reconciliation으로 일관되게 수렴
- 사용자 계정, APIKey, ServiceAccount 요청을 동일한 workspace/project role 구조로 연결
- API 서버의 서비스 권한 판단과 header 기반 Istio 정책 평가 경로를 분리해 애플리케이션 권한과 네트워크 정책 평가 책임을 명확히 나눔
- 모델 추론 운영에 필요한 인증/인가, 리소스 할당, 모니터링, 사용량 집계, 과금 경로를 하나의 control plane 안에서 다룰 수 있게 함

## 사내 E2E 테스트 및 장애 모니터링 시스템

프로젝트 기간: 2026.01 - 2026.04

### 목표

MLOps 플랫폼의 핵심 사용자 경로를 주기적으로 검증하는 E2E 테스트 시스템을 만들고, 이를 기능 회귀 테스트를 넘어 클러스터 health signal을 감지하는 synthetic probe로 확장했습니다. 테스트는 6개 클러스터에 배포되며, Chainsaw YAML 테스트를 Argo Workflows CronWorkflow로 실행하고, 실패 원인을 category로 구조화해 Grafana/Slack/PagerDuty 알림으로 연결했습니다.

### 문제

- Kubernetes, Istio, Kubeflow, 모델 서버, 인증/인가, 스토리지, 모니터링 변경이 서로 영향을 주는 구조
- busy cluster에서 컨트롤러 수렴 지연과 정책 전파 지연으로 flaky 테스트 발생
- 클러스터별 registry, storage, network, artifact repository 차이로 인한 테스트 이식성 문제
- 관리자 작업과 실제 사용자 권한 작업이 테스트 안에서 섞이면 RBAC 회귀를 잡기 어려움
- 실패 시 full log를 수동 분석해야 해 온콜 1차 진단 비용이 큼
- 긴급한 서비스 로직 장애와 인프라 수렴 지연 신호를 구분해야 함

### 아키텍처

```mermaid
flowchart LR
    GitOps["GitOps 배포"] --> Cron["Argo CronWorkflow"]
    Cron --> Test["Chainsaw E2E"]
    Test --> Category["Failure Category"]
    Category --> Alert["Grafana / Slack / PagerDuty"]
```

### 담당 업무

- Chainsaw 기반 E2E 테스트를 general/serving/storage/data/failure 프로파일로 구성
- Argo Workflows CronWorkflow와 WorkflowTemplate 기반 주기 실행 구조 개발
- Argo CD ApplicationSet, Kustomize overlay, SealedSecrets 기반 6개 클러스터 GitOps 배포 구조 정비
- cluster-admin / cluster-member 컨텍스트를 분리해 관리자 작업과 사용자 작업을 구분
- 단발 assertion을 Ready 연속 성공 기준으로 전환해 flaky 테스트 안정화
- 클러스터별 storage, registry, network 차이에 맞는 overlay와 test-dirs 구성 정비
- e2e-report, chainsaw log, failure context 기반 failure category 자동 분류
- E2E 실행 결과를 테스트 범위, 대상 클러스터, 실행 프로파일, 성공/실패 여부, 실패 유형 기준으로 집계하는 지표 구성
- Grafana dashboard와 Slack/PagerDuty 알림 라우팅 구성
- 온콜 가이드를 정리해 Argo UI, main log, artifact, suspend/retry 흐름을 문서화

### 효과

- 배포 직후 serving, pipeline, storage, auth, RBAC 등 주요 사용자 경로의 기능 회귀를 black-box로 검증
- 단발성 flake를 줄이고, 반복 실패를 category 기반 운영 이벤트로 수집
- 일정 시간 안에 같은 테스트 범위, 클러스터, 실패 유형이 반복되는지 감지해 단발 노이즈와 반복 장애를 분리
- 긴급한 기능 실패와 응답 지연은 PagerDuty로, 인프라 수렴 지연과 환경 문제는 Slack 중심으로 라우팅
- Cilium CNI 지연, Istio xDS 전파 지연, admission webhook 문제, image pull 문제, scheduler lag 같은 인프라 신호를 사용자 신고 전에 감지할 수 있는 synthetic monitoring 역할로 확장

## Rust 기반 LLM 모델 서빙 API Server 개발

프로젝트 기간: 2022.08 - 2023.11

### 목표

사내 LLM 모델 서빙 런타임의 Rust 기반 router 컴포넌트를 개발했습니다. 이 컴포넌트는 continuous batching 기반 모델 엔진 실행 경로를 외부 API로 노출하는 API server/router입니다. 모델 실행 엔진이나 엔진 내부 스케줄링 자체가 아니라, 외부 REST API와 내부 엔진 사이에서 요청을 검증하고, 엔진 상태를 기준으로 요청을 분배하며, gRPC 스트림 응답을 클라이언트 응답 형식으로 중계하는 역할을 담당합니다.

### 문제

- 외부 API는 텍스트 생성, feature 생성, tokenization, 모델 정보 조회, 상태 확인, 운영 지표 조회 기능을 제공해야 함
- 내부 모델 실행과 continuous batching은 모델 엔진 스케줄러와 vLLM 기반 실행 엔진이 담당하며, router는 gRPC 기반으로 추론 요청, 상태 확인, 요청 취소를 중계해야 함
- 여러 엔진이 동시에 떠 있는 구조에서 엔진별 처리 상태와 동시 처리 한도를 기준으로 요청을 분배해야 함
- continuous batching 기반 생성 요청에서 streaming/non-streaming 응답, 입력 검증 오류, 과부하, 생성 실패, client 연결 종료를 일관된 API 응답으로 처리해야 함
- 운영 관점에서 요청 대기, 추론 지연, 첫 토큰 응답 시간, 사용량, 엔진 처리 지연을 telemetry로 노출해야 함

### 아키텍처

```mermaid
flowchart LR
    Client["Client"] --> Router["Rust HTTP API Router<br/>request validation"]
    Router --> Queue["Request Queue<br/>concurrency control"]
    Queue --> Select["Engine Selection<br/>status / capacity"]
    Select --> Engine["Model Engine<br/>continuous batching"]
    Engine --> Response["Streaming / JSON Response"]
```

운영 지표와 분산 추적은 요청 처리 흐름과 분리된 telemetry 경로로 수집·노출했습니다.

### 담당 업무

- Rust 기반 LLM 모델 서빙 HTTP API server 개발
- 텍스트 생성, feature 생성, tokenization, 모델 정보 조회, 상태 확인, 운영 지표 조회 API 구성
- tokenizer 기반 입력 검증, max input length, max total tokens, stop sequence 제한 처리
- 요청 queue와 전체/엔진별 동시 처리 한도 처리
- continuous batching 기반 모델 엔진과 gRPC로 통신하는 엔진별 client 경로 연동
- 엔진별 상태와 처리 예상 시간을 수집해 요청 대상 엔진 선택
- streaming 응답은 스트리밍 이벤트로, non-streaming 응답은 최종 JSON 응답으로 변환
- client 연결 종료 또는 streaming 응답 전달 실패 시 엔진 요청 취소 처리
- 요청 처리 시간, 대기 시간, 첫 토큰 응답 시간, 추론 시간, 생성 토큰 수, 엔진 처리 지연, cache 활용률 지표 노출

### 효과

- continuous batching 기반 모델 실행 경로를 REST/streaming API로 안정적으로 노출
- 외부 REST API와 내부 모델 실행 엔진 사이의 책임 경계를 분리해 모델 실행부 교체와 API 운영을 독립적으로 다룰 수 있게 함
- 엔진 상태와 엔진별 동시 처리 한도를 반영해 요청을 분배하고, 처리 가능한 엔진이 없을 때는 과부하 응답으로 빠르게 실패 처리
- streaming/non-streaming 응답, 입력 검증, 과부하, 생성 실패, 요청 취소 흐름을 같은 router 계층에서 일관되게 처리
- healthcheck와 readiness를 단순 프로세스 상태가 아니라 모델 엔진 상태와 probe 응답 기준으로 판단
- 요청 대기, 추론 처리, 첫 토큰 응답, 사용량, 엔진 지연 지표를 노출해 모델 serving API server의 병목과 지연 구간을 관찰할 수 있게 함

## 모델 운영 관리: Telemetry / Alert / 로그·사용량·과금

프로젝트 기간: 2022.01 - 현재

### 목표

모델 배포 이후 운영에 필요한 telemetry 수집과 활용 기능을 두 축으로 개발했습니다. 첫 번째는 엔드포인트 헬스체크, 런타임/인프라 지표 수집, Grafana alert, 알림 라우팅 컴포넌트를 이용한 장애 감지와 사용자 알림입니다. 두 번째는 인퍼런스 로그, 토큰 사용량, 프로젝트별 사용량, 과금 데이터를 수집하는 운영 데이터 파이프라인입니다.

### Healthcheck / Alert

모델 pod가 Ready 상태여도 실제 endpoint가 사용자 요청에 정상 응답하지 못하는 경우가 있어, pod 상태가 아니라 실제 요청/응답 기준의 healthcheck telemetry가 필요했습니다. 또한 운영자가 보는 중앙 지표와 사용자가 보는 프로젝트별 지표를 분리하고, non-2xx 응답이나 healthcheck 실패를 사용자 채널로 전달해야 했습니다.

- endpoint healthcheck 설정을 기준으로 주기 요청 실행
- healthcheck 응답 상태, 지연 시간, 실패 여부를 운영 지표로 노출
- node-exporter, dcgm-exporter, kube-state-metrics, platform custom exporter, executor metrics를 중앙 지표 저장소로 수집
- VictoriaMetrics 기반 중앙 지표 저장소와 프로젝트별 Prometheus/Grafana 제공 구조 연계
- 프로젝트별로 운영 지표가 분리되어 조회되도록 격리 구조 구성
- Grafana alert webhook을 알림 라우팅 컴포넌트에서 사용자별 메일/메신저 채널 형식으로 가공

```mermaid
flowchart LR
    Spec["Healthcheck Spec"] --> Check["Endpoint Check"]
    Check --> Metric["Health Telemetry"]
    Metric --> Grafana["Project Grafana"]
    Grafana --> Router["Alert Router"]
    Router --> Channel["Mail / Messenger"]
```

### 로그 수집 / 사용량 / 과금

추론 요청이 증가하면서 요청 로그, 토큰 사용량, 프로젝트별 usage를 telemetry 데이터로 수집해 대시보드와 과금 데이터로 연결해야 했습니다. 과금 데이터는 특정 기간의 운영 지표와 메타데이터를 기준으로 수집하고, 파일 저장과 object storage 업로드, backfill, 실패 workflow 재실행이 가능한 구조가 필요했습니다.

- 인퍼런스 요청/응답 로그 적재 구조 개발
- 토큰 사용량과 프로젝트별 usage 집계 기능 개발
- 로그와 사용량 telemetry를 프로젝트별 대시보드와 과금 데이터로 연결
- 기간 단위 billing metadata 수집, 파일 저장, object storage bucket 업로드 workflow 연계
- billing backfill, 과금 식별자 보정, 실패 workflow 재실행 흐름 운영
- Argo Workflow/CronWorkflow 기반으로 일 단위 수집과 재처리 흐름 구성

```mermaid
flowchart LR
    Runtime["Inference Runtime"] --> Collect["Log / Usage Telemetry"]
    Collect --> Dashboard["Project Dashboard"]
    Collect --> Billing["Billing Workflow"]
    Billing --> Storage["Object Storage"]
    Backfill["Backfill / Retry"] --> Billing
```

### 담당 업무

#### Healthcheck / Alert

- 모델 endpoint healthcheck 설정 기반 주기 요청 및 응답 telemetry 생성
- Healthcheck 리소스 기반 상태 조회와 운영 지표 노출 흐름 연계
- non-2xx 응답 등 비정상 상태를 Grafana alert와 알림 라우팅 컴포넌트로 연결
- node-exporter, dcgm-exporter, kube-state-metrics, platform custom exporter, executor metrics 기반 지표 수집 구조 개발
- VictoriaMetrics 기반 중앙 지표 저장소 구조 적용
- 프로젝트별 Prometheus/Grafana 제공 및 지표 격리 구조 개발

#### 로그 수집 / 사용량 / 과금

- 인퍼런스 로그 적재 구조 개발
- 토큰 사용량 telemetry 집계 기능 개발
- 프로젝트별 사용량 기반 과금 시스템 개발
- 기간 단위 billing metadata 수집, 파일 저장, object storage 업로드 workflow 연계
- billing backfill, 과금 식별자 보정, 실패 workflow 재실행 흐름 운영
- Argo Workflows와 Kubeflow Pipelines를 멀티테넌트 MLOps 환경에 맞게 제공하는 ML pipeline 운영 구조 개발

### 효과

- 모델 endpoint의 실제 요청/응답 기준 healthcheck를 제공해 pod readiness만으로는 알 수 없는 서비스 상태를 확인
- 중앙 운영 지표와 프로젝트별 관측 UI를 분리해 운영자와 사용자 관점을 함께 제공
- 프로젝트별 지표 격리를 구성해 사용자가 자신의 프로젝트 지표만 볼 수 있게 함
- 알림 라우팅 컴포넌트로 Grafana webhook을 사용자별 메일/메신저 채널에 맞게 가공
- 인퍼런스 로그와 토큰 사용량 telemetry를 프로젝트별 대시보드와 과금 데이터로 연결
- daily/backfill workflow를 통해 누락 데이터 보정과 재수집이 가능하게 함

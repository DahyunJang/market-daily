# LLM Systems / MLOps Platform Portfolio

## 프로젝트 목차

| No | 프로젝트 | 기간 | 핵심 키워드 |
| --- | --- | --- | --- |
| 1 | Kubernetes Operator 기반 MLOps 플랫폼 | 2020.05 - 현재 | 리소스 구조화, 인증/인가, Workspace, Project, Zone |
| 2 | 사내 E2E 테스트 및 장애 모니터링 시스템 | 2026.01 - 2026.04 | Chainsaw, Argo Workflows, GitOps, failure category, synthetic probe |
| 3 | hcserve Continuous Batching 기반 모델 서빙 서버 연동 개발 | 2022.08 - 2023.11 | Python async server, continuous batching, KV cache, healthcheck |
| 4 | 모델 운영 관리: Alert / 로그·사용량·과금 | 2022.01 - 현재 | Health check, alert routing, inference log, token usage, billing |

## Project 1. Kubernetes Operator 기반 MLOps 플랫폼

프로젝트 기간: 2020.05 - 현재

### 목표

Kubeflow, Knative/KServe 기반 ML 플랫폼 위에 사내 MLOps 플랫폼 기능을 제공하는 Kubernetes Operator를 개발했습니다. Kubeflow의 기본 multi-tenancy만으로는 조직/프로젝트 단위 권한, 프로젝트별 모니터링, 외부 트래픽 라우팅, 표준 machine type, APIKey 기반 접근 제어를 충분히 제공하기 어려웠기 때문에, 플랫폼 리소스 구조화와 인증/인가 설계를 분리해 control plane을 구성했습니다.

### Workspace / Project / Zone 구조화

Workspace, Project, Zone을 각각 다른 책임을 가진 플랫폼 리소스로 정의했습니다. Workspace는 조직과 사용자 소속의 경계, Project는 워크로드·권한·과금의 경계, Zone은 실제 배포 위치와 클러스터 자원의 경계로 두었습니다.

- Workspace: 사용자, 그룹, 프로젝트 소속을 묶는 테넌트 경계
- Project: 모델 학습, 서빙, 파이프라인, 로그, 사용량, 과금이 귀속되는 작업 단위
- Zone: 클러스터, 네트워크, registry, storage, ingress, GPU pool을 묶은 배포 위치
- Project 생성 시 namespace, quota, RoleBinding, ServiceAccount, Secret, endpoint, monitoring 리소스가 Operator reconciliation으로 생성되도록 설계
- Zone allowlist와 placement 상태를 분리해 프로젝트가 허용된 배포 위치에만 워크로드를 생성하도록 제어
- Zone별 endpoint, quota usage, health status를 Project status로 모아 API와 UI에서 조회 가능한 구조로 연결

### 인증 및 인가 설계

사용자 계정, APIKey, ServiceAccount 요청이 서로 다른 경로로 들어오더라도 같은 workspace/project role 모델로 평가되도록 인증/인가 흐름을 정리했습니다. API 서버는 서비스 권한을 판단하고, Operator는 판단 결과가 Kubernetes/Istio 정책 리소스로 적용되도록 생성 책임을 가졌습니다.

- 사용자, APIKey, ServiceAccount를 요청 주체(principal)로 정규화하고 workspace/project role에 연결
- APIKey는 외부 자동화와 SDK/CLI 접근 경로, ServiceAccount는 클러스터 내부 워크로드 실행 경로로 분리
- workspace role과 project role을 기준으로 API action, 모델 registry 접근, project resource 접근 범위를 판단
- API 서버의 권한 판단 결과를 Kubernetes RBAC, ServiceAccount, Secret, Istio AuthorizationPolicy 리소스로 생성
- 모델 메타데이터 서비스, 모델 레지스트리, API gateway, APIKey 요청 주체 변환 계층 등 권한 판단이 필요한 주변 서비스가 동일한 요청 주체와 project role 모델을 사용하도록 연계
- 플랫폼 정책 판단과 클러스터 정책 리소스 적용 책임을 분리해 권한 정책 변경과 리소스 reconcile 흐름을 독립적으로 관리

### 아키텍처

```mermaid
flowchart LR
    User["User / SDK / CLI"] --> Gateway["Istio / API Gateway"]
    Workload["ServiceAccount / Runtime"] --> Gateway
    Gateway --> Principal["Request Principal Resolution<br/>User / APIKey / ServiceAccount"]
    Principal --> Authz["Authorization<br/>Workspace Role / Project Role"]
    Authz --> API["Platform API Server"]
    API --> CRDs["Workspace / Project / Zone CRDs"]
    CRDs --> Operator["Platform Operator"]
    Operator --> Namespace["Namespace / Quota"]
    Operator --> RBAC["RoleBinding / ServiceAccount / Secret"]
    Operator --> Network["Istio Policy / Endpoint"]
    Operator --> Monitoring["Project Monitoring"]
    Network --> Runtime["Training / Serving Runtime"]
    Runtime --> Status["Endpoint / Health / Usage Status"]
    Status --> API
```

### 담당 업무

#### 구조화

- Workspace/Project/Zone 리소스 모델 설계 및 구현
- Workspace는 테넌트/조직 경계, Project는 워크로드/권한/과금 경계, Zone은 클러스터 배포 경계로 분리
- namespace, quota, RoleBinding, ServiceAccount, Secret, network policy 기반 project isolation 구조 설계
- Zone별 namespace, endpoint, quota usage, health status를 분리해 관리하는 placement 구조 설계
- 프로젝트별 워크로드 헬스체크, 모니터링, 대시보드, 과금 기능을 Project 리소스 모델과 연결

#### 인증 및 인가

- 사용자·프로젝트별 Role/RBAC 구조화
- APIKey, ServiceAccount, workspace/project role 기반 권한 모델 설계
- APIKey를 사용자/서비스 요청 주체로 변환하는 계층과 정책 판단 계층 연계
- 플랫폼 API 서버의 authorization 결과를 Operator가 Kubernetes RBAC, ServiceAccount, Secret, Istio policy로 적용하는 구조 설계
- Istio, Kubeflow 설치, 매니페스트 관리 및 버전 업그레이드

### 효과

- Kubeflow/KServe 위에서 부족했던 조직/프로젝트 단위 multi-tenancy를 Workspace/Project/Zone 리소스 모델로 보완
- 프로젝트 생성 시 namespace, quota, RBAC, ServiceAccount, Secret, endpoint, monitoring 리소스가 Operator reconciliation으로 일관되게 수렴
- 사용자 계정, APIKey, ServiceAccount 요청을 동일한 workspace/project role 구조로 연결
- API 서버의 서비스 권한 판단과 Kubernetes/Istio 정책 리소스 생성을 분리해 정책 판단과 클러스터 적용 책임을 명확히 나눔
- 모델 추론 운영에 필요한 인증/인가, 배포 위치, 모니터링, 사용량 집계, 과금 경로를 하나의 control plane 안에서 다룰 수 있게 함

## Project 2. 사내 E2E 테스트 및 장애 모니터링 시스템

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
    Repo["mlx-e2e-test Repo"] --> CI["GitHub Actions<br/>kustomize build / apply"]
    CI --> ArgoCD["Argo CD ApplicationSet"]
    ArgoCD --> Clusters["6 Target Clusters"]
    Clusters --> Cron["Argo Workflows CronWorkflow<br/>30m schedule"]
    Cron --> Master["Master Workflow"]
    Master --> Profiles["general / serving / storage / data / failure"]
    Profiles --> Chainsaw["Chainsaw YAML Tests"]
    Chainsaw --> Artifacts["Report / Full Log / Failure Context"]
    Artifacts --> Categorizer["failure_category"]
    Categorizer --> Metric["argo_workflows_e2e_test_result_total"]
    Metric --> Grafana["Grafana Dashboard"]
    Grafana --> Alert["Slack / PagerDuty"]
```

### 담당 업무

- Chainsaw 기반 E2E 테스트를 general/serving/storage/data/failure 프로파일로 구성
- Argo Workflows CronWorkflow와 WorkflowTemplate 기반 주기 실행 구조 개발
- Argo CD ApplicationSet, Kustomize overlay, SealedSecrets 기반 6개 클러스터 GitOps 배포 구조 정비
- cluster-admin / cluster-member 컨텍스트를 분리해 관리자 작업과 사용자 작업을 구분
- 단발 assertion을 Ready 연속 성공 기준으로 전환해 flaky 테스트 안정화
- 클러스터별 storage, registry, network 차이에 맞는 overlay와 test-dirs 구성 정비
- e2e-report, chainsaw log, failure context 기반 failure category 자동 분류
- `argo_workflows_e2e_test_result_total` metric에 test_dir, cluster, profile, result, failure_category label 구성
- Grafana dashboard와 Slack/PagerDuty 알림 라우팅 구성
- 온콜 가이드를 정리해 Argo UI, main log, artifact, suspend/retry 흐름을 문서화

### 효과

- 배포 직후 serving, pipeline, storage, auth, RBAC 등 주요 사용자 경로의 기능 회귀를 black-box로 검증
- 단발성 flake를 줄이고, 반복 실패를 category 기반 운영 이벤트로 수집
- 90분 window에서 동일 `(test_dir, cluster, failure_category)` 반복 실패를 감지해 단발 노이즈와 반복 장애를 분리
- `assertion`, `validation`, `timeout`, `api_timeout` 계열은 PagerDuty로, `convergence`, `image_pull`, `scheduling`, `storage`, `rbac`, `webhook` 계열은 Slack 중심으로 라우팅
- Cilium CNI 지연, Istio xDS 전파 지연, admission webhook 문제, image pull 문제, scheduler lag 같은 인프라 신호를 사용자 신고 전에 감지할 수 있는 synthetic monitoring 역할로 확장

## Project 3. hcserve Continuous Batching 기반 모델 서빙 서버 연동 개발

프로젝트 기간: 2022.08 - 2023.11

### 목표

LLM 요청의 입력 길이와 생성 길이가 제각각인 환경에서 GPU를 효율적으로 사용하기 위해 도입된 hcserve continuous batching 서버를 플랫폼 실행 경로에 연결했습니다. 담당 범위는 모델 서버 전체 최적화가 아니라 Python 기반 비동기 모델 서버, Executor 연동, 모델 서버 healthcheck, 요청 상태·결과 처리, 로그·사용량 처리 경로였습니다.

### 문제

- LLM 요청은 요청별 입력 길이와 생성 길이가 달라 고정 batch 방식만으로 GPU 활용률을 높이기 어려움
- 기존 dynamic batching은 batch 내 모든 요청이 끝날 때까지 다음 batch가 시작되기 어려워 빈 slot이 생김
- 요청이 완료되거나 취소되었을 때 batch와 KV cache에서 즉시 제거해야 불필요한 decode 연산과 메모리 사용을 줄일 수 있음
- KV cache 용량이 batch admission과 decode loop의 핵심 제약 조건으로 동작
- 모델 서버 상태, 요청 처리 상태, 결과 전달, 로그/사용량 처리가 서빙 런타임과 안정적으로 연결되어야 함
- REST API/router 계층과 모델 엔진 계층이 gRPC로 분리되어 있어 경계 인터페이스가 명확해야 함

### 아키텍처

```mermaid
flowchart LR
    Client["Client"] --> Router["API / Router"]
    Router --> Executor["Executor"]
    Executor --> Health["Model Server Healthcheck"]
    Health --> Server["Python Async Model Server"]
    Server --> Scheduler["hcserve Scheduler"]
    Scheduler --> Prefill["Prefill"]
    Prefill --> KV["KV Cache"]
    KV --> Decode["Decode Loop"]
    Decode --> Filter["Filter Completed / Cancelled"]
    Filter --> KV
    Filter --> Result["Result / Status Update"]
    Result --> Logs["Inference Log / Usage"]
```

### 담당 업무

- Python 기반 비동기 모델 서버의 요청 처리 경로 개발
- hcserve continuous batching 기반 모델 서빙 서버와 플랫폼 실행 경로 연동
- Executor와 모델 서버 사이의 요청 처리 가능 상태 확인 및 요청 처리 경로 연동
- 모델 서버 healthcheck 및 요청 처리 상태 확인 경로 개발
- 요청 결과 전달, 상태 업데이트, 로그/사용량 처리 경로 개발
- prefill/decode/filter 흐름 기반 continuous batching 처리 구조 분석 및 운영 경로 연동
- KV cache 가용량 기반 batch 편입 조건과 요청 완료·취소 처리 흐름 검증
- 모델 추론 요청, 응답, 로그, 토큰 사용량 처리 구조 개발

### 효과

- 요청 완료 시 즉시 결과를 반환하고 빈 batch slot에 신규 요청을 편입하는 continuous batching 구조를 운영 경로에 연결
- prefill과 decode loop를 분리하고, KV cache에 등록된 요청만 반복 decode하는 처리 흐름을 모델 서버 운영 경로와 연결
- 완료/취소된 요청을 filter 단계에서 제거해 불필요한 연산과 KV cache 점유를 줄이는 흐름 검증
- KV cache capacity를 scheduler 입력으로 사용해 GPU memory 제약 안에서 batch admission을 조절하는 구조를 다룸
- 전체 serving 개선 과제는 queue 기반 요청 처리와 hcserve 도입을 포함해 throughput과 GPU 사용 효율을 크게 개선했으며, 담당 범위는 hcserve와 맞물리는 Executor 연동, healthcheck, 상태·결과 처리, 로그·사용량 경로로 한정

## Project 4. 모델 운영 관리: Alert / 로그·사용량·과금

프로젝트 기간: 2022.01 - 현재

### 목표

모델 배포 이후 운영에 필요한 기능을 두 축으로 개발했습니다. 첫 번째는 엔드포인트 헬스체크, 지표 수집, Grafana alert, 알림 라우팅 컴포넌트를 이용한 장애 감지와 사용자 알림입니다. 두 번째는 인퍼런스 로그, 토큰 사용량, 프로젝트별 사용량, 과금 데이터를 수집하는 운영 데이터 파이프라인입니다.

### Healthcheck / Alert

모델 pod가 Ready 상태여도 실제 endpoint가 사용자 요청에 정상 응답하지 못하는 경우가 있어, pod 상태가 아니라 실제 요청/응답 기준의 healthcheck가 필요했습니다. 또한 운영자가 보는 중앙 지표와 사용자가 보는 프로젝트별 지표를 분리하고, non-2xx 응답이나 healthcheck 실패를 사용자 채널로 전달해야 했습니다.

- endpoint healthcheck 명세(method, path, body, period)를 기준으로 주기 요청 실행
- healthcheck 응답 코드, latency, 실패 상태를 Prometheus metric으로 노출
- node-exporter, dcgm-exporter, kube-state-metrics, platform custom exporter, executor metrics를 중앙 지표 저장소로 수집
- VictoriaMetrics 기반 중앙 지표 저장소와 프로젝트별 Prometheus/Grafana 제공 구조 연계
- federation/filtering 기반으로 프로젝트별 metric isolation 구성
- Grafana alert webhook을 알림 라우팅 컴포넌트에서 사용자별 메일/메신저 채널 형식으로 가공

```mermaid
flowchart LR
    Spec["Health Check Spec"] --> Checker["Health Checker"]
    Checker --> Endpoint["Model Endpoint"]
    Endpoint --> HMetric["Health Metrics"]
    Runtime["Runtime / Executor Metrics"] --> VM["VictoriaMetrics"]
    Node["node-exporter / dcgm-exporter"] --> VM
    KSM["kube-state-metrics"] --> VM
    HMetric --> VM
    VM --> Fed["Project Prometheus<br/>Federation / Filtering"]
    Fed --> Grafana["Project Grafana"]
    Grafana --> Alert["Grafana Alert"]
    Alert --> Sidecar["Alert Router"]
    Sidecar --> Channel["Mail / Messenger"]
```

### 로그 수집 / 사용량 / 과금

추론 요청이 증가하면서 요청 로그, 토큰 사용량, 프로젝트별 usage를 대시보드와 과금 데이터로 연결해야 했습니다. 과금 데이터는 특정 기간의 metric과 metadata를 기준으로 수집하고, 파일 저장과 object storage 업로드, backfill, 실패 workflow 재실행이 가능한 구조가 필요했습니다.

- 인퍼런스 요청/응답 로그 적재 구조 개발
- 토큰 사용량과 프로젝트별 usage 집계 기능 개발
- 로그와 사용량 데이터를 프로젝트별 대시보드와 과금 데이터로 연결
- 기간 단위 billing metadata 수집, 파일 저장, object storage bucket 업로드 workflow 연계
- billing backfill, 과금 식별자 보정, 실패 workflow 재실행 흐름 운영
- Argo Workflow/CronWorkflow 기반으로 일 단위 수집과 재처리 흐름 구성

```mermaid
flowchart LR
    Runtime["Inference Runtime"] --> LogCollector["Inference Log Collector"]
    Runtime --> UsageCollector["Token / Usage Collector"]
    LogCollector --> LogStorage["Log Storage"]
    UsageCollector --> UsageDB["Usage DB"]
    LogStorage --> Dashboard["Project Dashboard"]
    UsageDB --> Dashboard
    UsageDB --> Billing["Billing Workflow"]
    Billing --> File["Billing Metadata File"]
    File --> ObjectStorage["Object Storage Bucket"]
    Cron["Argo CronWorkflow"] --> Billing
    Backfill["Backfill / Retry"] --> Billing
```

### 담당 업무

#### Healthcheck / Alert

- 모델 endpoint healthcheck 명세 기반 주기 요청 및 응답 지표 생성
- Healthcheck custom resource 기반 상태 조회와 Prometheus metric 노출 흐름 연계
- non-2xx 응답 등 비정상 상태를 Grafana alert와 알림 라우팅 컴포넌트로 연결
- node-exporter, dcgm-exporter, kube-state-metrics, platform custom exporter, executor metrics 기반 지표 수집 구조 개발
- VictoriaMetrics 기반 중앙 지표 저장소 구조 적용
- 프로젝트별 Prometheus/Grafana 제공 및 federation/filtering 기반 metric isolation 구조 개발

#### 로그 수집 / 사용량 / 과금

- 인퍼런스 로그 적재 구조 개발
- 토큰 사용량 집계 기능 개발
- 프로젝트별 사용량 기반 과금 시스템 개발
- 기간 단위 billing metadata 수집, 파일 저장, object storage 업로드 workflow 연계
- billing backfill, 과금 식별자 보정, 실패 workflow 재실행 흐름 운영
- Argo Workflows와 Kubeflow Pipelines를 멀티테넌트 MLOps 환경에 맞게 제공하는 ML pipeline 운영 구조 개발

### 효과

- 모델 endpoint의 실제 요청/응답 기준 healthcheck를 제공해 pod readiness만으로는 알 수 없는 서비스 상태를 확인
- 중앙 운영 지표와 프로젝트별 관측 UI를 분리해 운영자와 사용자 관점을 함께 제공
- federation/filtering으로 프로젝트별 metric isolation을 구성해 사용자가 자신의 프로젝트 지표만 볼 수 있게 함
- 알림 라우팅 컴포넌트로 Grafana webhook을 사용자별 메일/메신저 채널에 맞게 가공
- 인퍼런스 로그와 토큰 사용량을 프로젝트별 대시보드와 과금 데이터로 연결
- daily/backfill workflow를 통해 누락 데이터 보정과 재수집이 가능하게 함

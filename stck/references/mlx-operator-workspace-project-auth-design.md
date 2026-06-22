# MLX Operator Workspace / Project / Auth Design

## Purpose

이 문서는 MLX Operator의 `Workspace`, `Project` 리소스 모델과 인증/인가 구조를 포트폴리오와 면접 설명용으로 정리한 설계 문서입니다.

핵심 목표는 Kubernetes 클러스터 위에서 ML 워크로드를 안전하게 운영하기 위해 사용자/조직 단위의 테넌시, Workspace 기준 리소스 할당, 프로젝트 단위의 리소스 격리, APIKey/RBAC/ServiceAccount 기반 접근 제어를 하나의 control plane 모델로 연결하는 것입니다.

## Design Goals

- 조직/팀/사용자 단위로 ML 리소스를 격리한다.
- 프로젝트별로 모델 배포, 파이프라인, 스토리지, 모니터링, 과금 단위를 나눈다.
- 사용자 요청, APIKey 요청, in-cluster ServiceAccount 요청을 동일한 권한 모델로 해석한다.
- Principal Mapper 이후 service 권한 판단 경로와 header 기반 Istio 정책 평가 경로를 분리한다.
- Operator가 선언형 리소스를 reconcile하여 namespace, RoleBinding, ServiceAccount, Secret, quota, network policy, monitoring 리소스를 일관되게 생성한다.

## Domain Model

### Workspace

`Workspace`는 조직, 팀, 서비스 그룹에 가까운 상위 테넌트 경계입니다. 사용자 멤버십, 관리자, 리소스 할당 단위, 기본 quota, 프로젝트 생성 정책을 관리합니다.

Workspace는 여러 Project를 가질 수 있고, Project는 Workspace의 멤버십과 정책을 상속받습니다. Workspace에 할당된 자원은 하위 Project들이 quota와 권한 정책에 따라 나눠 사용합니다.

대표 속성:

- workspace display name
- owner / admin users
- member groups
- resource allocation unit
- default resource quota
- default storage policy
- billing or cost center tag
- project creation policy

### Project

`Project`는 Workspace 하위에서 실제 ML 워크로드를 배포하고 운영하는 기본 단위입니다. 모델 서버, notebook, pipeline, APIKey, ServiceAccount, dashboard, inference log, billing metric은 Project 기준으로 묶입니다.

Project는 Workspace 하위에 생성되며, namespace, endpoint, network policy 같은 런타임 리소스는 Project 기준으로 생성됩니다. 사용자는 Project라는 논리 단위로 모델 학습, 서빙, 파이프라인, 로그, 과금 데이터를 다룹니다.

대표 속성:

- parent workspace
- project admins / members / viewers
- namespace naming policy
- resource quota / limit range
- APIKey policy
- service account policy
- network exposure policy
- monitoring and billing labels

## Resource Relationship

```mermaid
flowchart TD
    Workspace["Workspace<br/>tenant / resource allocation"]
    Project["Project<br/>workload / auth / billing"]
    Allocation["Workspace Resource Pool"]
    Runtime["Workloads<br/>serving / pipeline / notebook"]
    Policy["Policy<br/>RBAC / APIKey / ServiceAccount"]
    Observability["Monitoring / Logs / Billing"]

    Workspace --> Project
    Workspace --> Policy
    Workspace --> Allocation
    Allocation --> Project
    Project --> Runtime
    Project --> Policy
    Runtime --> Observability
    Policy --> Runtime
```

## Example CRD Shapes

```yaml
apiVersion: mlx.navercorp.com/v1
kind: Workspace
metadata:
  name: hyperclova-platform
spec:
  admins:
    - user:owner@example.com
  memberGroups:
    - mlx-platform
  resourceAllocation:
    unit: workspace
  defaultQuota:
    cpu: "100"
    memory: 512Gi
    gpu: "8"
  billingTag: hyperclova
```

```yaml
apiVersion: mlx.navercorp.com/v1
kind: Project
metadata:
  name: summarization-prod
  labels:
    mlx.navercorp.com/workspace: hyperclova-platform
spec:
  workspaceRef: hyperclova-platform
  namespace: mlx-hyperclova-summarization-prod
  admins:
    - user:service-owner@example.com
  members:
    - group:summarization-dev
  apiKeys:
    enabled: true
    scopes:
      - inference.invoke
      - inference.read
  serviceAccounts:
    - name: pipeline-runner
      scopes:
        - pipeline.run
        - model.read
```

## Reconciliation Flow

```mermaid
sequenceDiagram
    participant User
    participant API as MLX API Server
    participant Auth as AuthN/AuthZ
    participant Service as Backend Service
    participant Istio as Istio AuthorizationPolicy
    participant Operator as MLX Operator
    participant K8s as Target Kubernetes Cluster
    participant Gateway as Istio/API Gateway

    User->>API: Create Project(workspace, members)
    API->>Auth: Validate identity and workspace role
    Auth-->>API: allow / deny
    API->>API: Validate workspace resource allocation and quota
    API->>Operator: Persist desired Project state
    Operator->>K8s: Create namespace, quota, roles, rolebindings
    Operator->>K8s: Create service accounts, secrets, network policy
    API->>Service: Forward allowed request
    API->>Gateway: Enrich principal/project headers
    Gateway->>Istio: Evaluate header-based policy
    Operator-->>API: Update Project status and conditions
    API-->>User: Project Ready / Failed with reason
```

## Authentication

MLX의 인증 주체는 크게 세 가지입니다.

- User identity
  - SSO/OIDC 또는 사내 인증 시스템에서 온 사용자 계정
  - workspace admin, project admin, project member 같은 역할로 매핑

- APIKey
  - 외부 client나 서비스가 inference endpoint 또는 platform API를 호출할 때 사용하는 credential
  - project에 종속되며 scope와 만료, revoke 상태를 가진다

- ServiceAccount
  - Kubernetes 내부 workload, pipeline runner, controller가 사용하는 identity
  - namespace와 RoleBinding으로 권한이 제한된다

## Authorization Model

인가 판단은 두 단계로 나뉩니다.

1. Platform-level authorization
   - MLX API Server에서 Workspace/Project 정책을 기준으로 요청을 판단
   - 예: 사용자가 이 Workspace에 Project를 만들 수 있는가, 이 Project에 APIKey를 만들 수 있는가

2. Runtime-level authorization
   - Principal Mapper 이후 요청은 service 권한 판단 경로와 header 기반 Istio AuthorizationPolicy 평가 경로로 분기
   - 예: project member는 해당 project의 inference endpoint를 호출할 수 있지만 다른 Project endpoint에는 접근할 수 없음

대표 역할:

| Role | Scope | Permission |
| --- | --- | --- |
| workspace-admin | Workspace | workspace 설정, 멤버 관리, resource allocation 관리, project 생성/삭제 |
| workspace-member | Workspace | workspace 조회, 허용된 범위의 project 생성 또는 참여 |
| project-admin | Project | project 설정, 멤버 관리, APIKey 발급, workload 배포 |
| project-developer | Project | model deployment, pipeline run, log/metric 조회 |
| project-viewer | Project | read-only 조회 |
| api-key-principal | Project / Endpoint | scope에 허용된 inference 호출 또는 조회 |
| service-account-principal | Namespace / Project | pipeline, controller, workload 자동화 |

## Policy Evaluation

요청은 다음 순서로 평가합니다.

1. Identity 확인
2. Workspace membership 확인
3. Project role 확인
4. Verb/resource 권한 확인
5. Workspace resource allocation과 quota 확인
6. APIKey scope 또는 ServiceAccount scope 확인
7. Audit, log, billing tag 기록

```mermaid
flowchart LR
    Request["Request"] --> Identity["Identity<br/>User / APIKey / ServiceAccount"]
    Identity --> WorkspaceRole["Workspace Role"]
    WorkspaceRole --> ProjectRole["Project Role"]
    ProjectRole --> Verb["Verb / Resource Check"]
    Verb --> Quota["Workspace Allocation / Quota"]
    Quota --> Materialize["Kubernetes / Istio Policy"]
    Materialize --> Audit["Audit / Log / Billing Tags"]
```

## Isolation Strategy

Project 격리는 Kubernetes namespace와 platform metadata를 함께 사용합니다.

- namespace per project placement
- Role / RoleBinding per project role
- ServiceAccount per workload class
- Secret per project credential
- ResourceQuota / LimitRange per project
- NetworkPolicy or Istio AuthorizationPolicy per project
- Prometheus/Grafana metric filtering by workspace/project labels
- inference log and billing tags by workspace/project/model

핵심은 사용자가 보는 논리 단위는 `Project`이고, 리소스 할당은 Workspace 기준으로 관리한다는 점입니다. namespace, RBAC, network policy, service account, gateway policy 같은 런타임 격리는 Project 격리 모델로 설명해야 합니다.

## Workspace Resource Allocation

Workspace는 조직/사용자 멤버십과 프로젝트 생성 정책뿐 아니라 리소스 할당 단위를 함께 관리합니다. 이력서/포트폴리오에서는 세부 리소스 종류를 나열하지 않고 "Workspace 기준 리소스 할당 단위"로만 표현하는 것이 실제 범위에 맞습니다.

## Failure Modes

- workspace membership이 없어서 요청 거부
- project role은 있지만 해당 verb/resource 권한이 없음
- project quota 초과
- namespace 생성 실패
- RoleBinding 또는 ServiceAccount reconcile 실패
- APIKey 만료 또는 revoke
- Istio authorization policy와 platform policy 불일치
- metric/log/billing label 누락

## Interview Positioning

이 설계는 LLM serving platform의 control plane 경험으로 설명하기 좋습니다.

- LLM serving은 모델 서버만 띄우는 문제가 아니라 tenant, project, auth, quota, endpoint, monitoring, billing을 함께 다루는 문제입니다.
- Workspace/Project 모델은 사용자 조직/리소스 할당 단위와 워크로드 운영 단위를 분리합니다.
- APIKey/RBAC/ServiceAccount를 조합하면 사용자 요청, 외부 client 요청, in-cluster automation 요청을 하나의 권한 모델로 설명할 수 있습니다.
- Principal Mapper 이후 service 권한 판단 경로와 header 기반 Istio 정책 평가 경로를 분리한 구조는 MLOps platform control plane의 핵심입니다.

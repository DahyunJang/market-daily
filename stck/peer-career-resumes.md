# Remote PR 기반 경력기술서 초안

대상:
- Karl Gylleus (`karl-gylleus`)
- 서한배 (`hanbae-seo`)
- 김병훈 (`byounghoon-kim`)

작성 기준:
- `oss.navercorp.com` author 기준 PR search 결과
- 조회일: 2026-06-17
- PR title, repo 분포, 최근 PR, 대표 PR 본문에서 확인 가능한 내용 기반
- 실제 직무 범위, 공식 직책, 운영 성과 수치는 별도 검증 필요
- `byounghoon-kim`은 병합 PR 검색이 1000개 limit에 걸려 "최소 1000개 병합 PR"로 표기

---

## 1. Karl Gylleus

### 프로필 요약

비동기 모델 실행계층, 큐 기반 inference, model registry, API/proto contract, runtime telemetry, storage semantics에 강점을 가진 플랫폼 백엔드 엔지니어입니다. CLOps의 async serving path, executor, model registry, vector/object storage, NATS 기반 큐 처리와 rate limit/auth middleware를 중심으로 다수의 플랫폼 코어 기능을 설계하고 구현했습니다.

단순 API 기능 추가보다 실행 경로의 병목과 실패 모드를 구조적으로 다루는 작업이 많습니다. 동적 worker, request buffer, queue-based auth/rate limit, OpenTelemetry trace propagation, Redis TTL/cluster client, upload lifecycle metadata처럼 런타임 동작과 운영 관측성을 함께 고려한 변경이 특징입니다.

### PR 기반 작업 범위

| 구분 | 수 |
|---|---:|
| 병합 PR | 956 |
| 열린 PR | 7 |
| 주요 활동 연도 | 2020-2024 |

상위 repo:

| Repo | 병합 PR |
|---|---:|
| `CLOps/clops` | 395 |
| `CLOps/model-registry` | 84 |
| `flova-aigw/aigw` | 77 |
| `CLOps/proto` | 47 |
| `mlops/hcserve` | 27 |
| `CLOps/executor` | 12 |

### 주요 프로젝트

#### Async Executor / Queue Runtime

- `CLOps/executor`에서 async request 처리 PoC, Dockerfile, OpenTelemetry tracing, dynamic workers, request buffer, stats API, request/access logging을 구현했습니다.
- 정적 worker 모델을 요청 유입에 따라 worker를 spawn하는 구조로 바꾸고, `requestBuffer` queue를 통해 NATS consumer와 local request path를 연결했습니다.
- NATS header를 통해 tracing context를 전파해 queue를 거친 요청도 executor replica 간 동일 trace로 이어질 수 있게 했습니다.
- async worker restart, batch message keep-alive loop, priority queue refactor, queue stats, heartbeat tracking, error metrics 등 async serving path 운영 기능을 확장했습니다.

#### Queue-Based Auth / Rate Limit

- provider에 queue별 access policy를 둘 수 있게 하고, rate limit rule에 queue constraint를 추가했습니다.
- AsyncAPI middleware에서 target queue와 client HTTP header parsing을 수행하도록 구조를 이동해 auth/rate-limit 단계가 queue 정보를 사용할 수 있게 했습니다.
- authentication service와 Fragma 호출에 queue name을 전달해 queue별 인증/제한 정책을 적용할 수 있게 했습니다.

#### Model Registry / Artifact API

- model version에 `uploadDone` lifecycle metadata를 추가해 finalize upload 이후 후속 처리를 client가 판단할 수 있게 했습니다.
- model-registry-v1에서 S3 upload, file download API, configuration file support, tracing/metrics를 구현했습니다.
- server request metric을 Prometheus로 노출하고, handler별 tracing span을 추가해 registry 요청 경로의 관측성을 높였습니다.

#### CVS / Storage Semantics

- upload request에 TTL을 추가하고, Redis storage는 `SETEX`, memory storage는 TTL 지원 cache로 구현해 양쪽 backend에서 expiry semantics를 맞췄습니다.
- Redis single/cluster/sentinel client를 추상화하고 connection pooling을 추가했습니다.
- download error panic, empty Redis result의 `key not found` 처리 같은 storage error path도 함께 개선했습니다.

### 이력서용 Bullet

- Designed async inference executor features including dynamic workers, request buffering, queue-backed dispatch, and fallback local queue handling.
- Implemented OpenTelemetry tracing across async gRPC and NATS queue boundaries, preserving trace context through message headers.
- Added queue-based authentication and rate limiting by moving queue extraction into middleware and propagating queue metadata to auth and Fragma services.
- Extended model registry APIs with upload lifecycle metadata, S3 upload, file download, configuration support, tracing, and Prometheus metrics.
- Implemented TTL-based object expiry and Redis single/cluster/sentinel client abstraction with connection pooling for storage backends.
- Maintained API/proto contracts for async stats, queue filters, heartbeat events, result sequence IDs, and executor v1 APIs.

### 대표 PR

- https://oss.navercorp.com/CLOps/executor/pull/3
- https://oss.navercorp.com/CLOps/executor/pull/4
- https://oss.navercorp.com/CLOps/clops/pull/2193
- https://oss.navercorp.com/CLOps/model-registry/pull/197
- https://oss.navercorp.com/CLOps/model-registry-v1/pull/6
- https://oss.navercorp.com/CLOps/cvs/pull/12
- https://oss.navercorp.com/CLOps/cvs/pull/20

---

## 2. 서한배

### 프로필 요약

ML/LLM serving infrastructure, hcserve, vLLM, Kubeflow/KServe 기반 서빙 플랫폼, accelerator/GPU 환경, GitOps manifest 운영에 강점을 가진 MLOps 플랫폼 엔지니어입니다. CLOps와 MLX 전환기에 걸쳐 serving runtime 안정화, Kubeflow manifest 운영, pipeline/APIKey 문서화, Gaudi/GPU 관련 인프라, cluster overlay와 release manifest를 폭넓게 다뤘습니다.

작업 분포상 application-level feature보다 "서빙 엔진이 실제 클러스터에서 안정적으로 뜨고 요청을 처리하게 만드는" 쪽의 운영형 플랫폼 작업이 많습니다. 특히 `mlops/hcserve`, `mlops/vllm-common`, `mlops/kubeflow-manifests`, `CLOps/clops`에서 모델 서빙, image/registry path, OAuth2 proxy, egress gateway, MinIO/Pipeline, GitOps release 관련 변경이 반복적으로 확인됩니다.

### PR 기반 작업 범위

| 구분 | 수 |
|---|---:|
| 병합 PR | 359 |
| 열린 PR | 5 |
| 주요 활동 연도 | 2022-2026 |

상위 repo:

| Repo | 병합 PR |
|---|---:|
| `CLOps/clops` | 98 |
| `mlops/hcserve` | 70 |
| `mlops/vllm-common` | 24 |
| `mlops/kubeflow-manifests` | 17 |
| `CLOps/clops-environments-n3r-dev` | 17 |
| `CLOps/clops-environments-dev` | 18 |
| `CLOps/clops-environments-beta` | 14 |

### 주요 프로젝트

#### hcserve / LLM Serving Runtime

- `mlops/hcserve`에서 tokenizer `skip_special_tokens`, engine container registry path, repo secret, custom all-reduce 옵션 등 serving runtime 동작과 배포 설정을 조정했습니다.
- `Model-Acceleration/vllm`에서는 streaming response에서 unset field를 포함하도록 수정하는 등 vLLM 호환성 관련 작업을 수행했습니다.
- `mlops/vllm-common`과 관련 serving repo에서 LLM serving 공통 구성을 다뤘습니다.

#### Kubeflow / MLX Serving Infrastructure

- `mlops/kubeflow-manifests`에서 oauth2-proxy image, logout redirect URL, MinIO PVC, egress gateway, pipeline promoted image, Jupyter image reference 제거 등 운영 manifest를 개선했습니다.
- pipeline SDK external usage guide, pipeline guide, APIKey guide, GitOps guide를 추가해 사용자가 MLX/Kubeflow 기능을 외부에서 사용할 수 있게 문서화했습니다.
- user ArgoCD deployment용 role/rolebinding, n3r ServiceAccount를 통한 secret 생성 방지 등 platform RBAC와 보안 경계도 다뤘습니다.

#### Accelerator / GPU / Scheduler Infrastructure

- Gaudi exporter와 Gaudi 관련 blueprint 설정을 추가했습니다.
- 개인/조직 repo로 `MachineLevelScheduler`, `Model-References`, `SFT_trainer`, `RM_trainer`, `pytorch-launcher`, vLLM fork 등이 확인되어 모델 학습/서빙/스케줄링 계층에 대한 작업 맥락이 강합니다.
- `Model-Acceleration/effiagent`에서 Llama 3 manual prompting 지원 수정이 확인됩니다.

#### GitOps / Cluster Environments

- CLOps/MLX environment repo에서 kubeconfig, mesh certificate, cluster overlay, ArgoCD application, release manifest를 지속적으로 정리했습니다.
- `mlops/blueprint`와 `CLOps/clops-environments-*`에 release와 cluster-specific 설정을 반영했습니다.

### 이력서용 Bullet

- Stabilized ML/LLM serving runtime behavior across hcserve, vLLM, and Kubeflow deployments, including tokenizer options, engine image paths, registry secrets, and streaming response compatibility.
- Maintained Kubeflow/MLX manifests for OAuth2 proxy, egress gateway, MinIO, pipeline images, Jupyter image policy, and cluster overlays.
- Added platform guides for GitOps, APIKey usage, and Pipeline SDK external access, bridging cluster operations and user-facing ML workflows.
- Improved serving platform RBAC and security boundaries by adding deployment roles and preventing unsafe secret creation paths.
- Contributed accelerator and scheduler infrastructure work around Gaudi, vLLM, MachineLevelScheduler, and model-serving reference stacks.

### 대표 PR

- https://oss.navercorp.com/mlops/hcserve/pull/272
- https://oss.navercorp.com/mlops/hcserve/pull/271
- https://oss.navercorp.com/mlops/hcserve/pull/266
- https://oss.navercorp.com/Model-Acceleration/vllm/pull/326
- https://oss.navercorp.com/mlops/kubeflow-manifests/pull/63
- https://oss.navercorp.com/mlops/kubeflow-manifests/pull/77
- https://oss.navercorp.com/mlops/mlx-operator/pull/141
- https://oss.navercorp.com/mlops/mlx-docs/pull/212
- https://oss.navercorp.com/mlops/mlx-docs/pull/213

---

## 3. 김병훈

### 프로필 요약

MLOps product surface, web console, profile/workspace management, model registry productization, SDK/CLI, deployment automation, documentation에 강점을 가진 풀스택 성향의 플랫폼 엔지니어입니다. CLOps 시기에는 dashboard, Dplo/MDS, model registry를 다뤘고, MLX 시기에는 `mlx-profiles-web-app`, `mlx-model-registry`, `mlx-cli`, `mlx-sdk`, `kubeflow-manifests`, `mlxp-*` 계열 repo에서 사용자-facing 기능과 운영 배포를 넓게 담당한 흔적이 확인됩니다.

작업 특징은 platform core보다는 사용자가 직접 만지는 UI/API/SDK와 운영자가 배포·릴리즈하는 productization layer에 가깝습니다. model registry의 버전/파일/헬스체크/테스트/문서, profile web app의 private zone·GPU usage·project node management, SDK/CLI reference, NCP/Kubeflow overlay와 release action이 주요 축입니다.

### PR 기반 작업 범위

| 구분 | 수 |
|---|---:|
| 병합 PR | 최소 1000 |
| 열린 PR | 17 |
| 주요 활동 연도 | 2020-2026 |

주의:
- `gh search --limit 1000` 결과가 상한에 도달해 실제 병합 PR 수는 1000개 이상일 수 있습니다.

상위 repo:

| Repo | 병합 PR 검색 결과 내 수 |
|---|---:|
| `CLOps/clops` | 328 |
| `CLOps/dashboard2` | 122 |
| `flova-aigw/dplo` | 74 |
| `mlops/mlx-profiles-web-app` | 37 |
| `mlops/hcserve` | 32 |
| `flova-aigw/mds` | 30 |
| `mlops/mlx-model-registry` | 25 |
| `CLOps/model-registry` | 20 |
| `mlops/mlx-docs` | 18 |

### 주요 프로젝트

#### MLX Profile / Workspace / Console UI

- `mlops/mlx-profiles-web-app`에서 workspace private zone, GPU usage API, project node management API, account list, user search, XSRF option, long-name UI alignment, Flask request context 오류 등을 개선했습니다.
- private zone node management의 checkbox 상태 불일치, null/empty nodes 처리, test zone 처리 등 사용자-facing 상태 관리 버그를 수정했습니다.
- Poetry에서 uv로 migration하고 unit test/lint action을 추가하는 등 web app 개발 환경과 CI도 정리했습니다.

#### MLX Model Registry Productization

- `mlops/mlx-model-registry`에서 version size calculation, versions API totalCount, delete version 오류, S3/DB secret, NCloud storage path/credential, health probes, health check failure handling, debug log level, runtime base image upgrade 등을 개선했습니다.
- hurl 기반 E2E suite와 unit tests를 확장하고 coverage를 높였으며, README와 compose/make target을 정리했습니다.
- SDK/CLI 문서와 reference를 추가하고, `mlx-cli-model-registry`, `mlx-sdk`, `mlx-cli` 관련 repo에서 client-facing 사용성을 개선했습니다.

#### MLX Deployment / Production Overlay

- `mlxp-console-api`, `mlxp-console-web`, `mlxp-builder-web`, `mlx-production-app` 등에서 kpb4b/kpb4r deployment overlay와 release config를 추가했습니다.
- `kubeflow-manifests`에서 oauth2-proxy logout redirect, docker.io image reference 제거, default replica 조정, storageclass filter, central dashboard destination 등을 수정했습니다.
- image mirroring push action, release action, broken image tag action, draft/DoNotMerge skip rule 등 운영 automation을 개선했습니다.

#### Legacy CLOps / Flova Product Surface

- CLOps dashboard, dashboard2, Dplo/MDS, model-registry, CVS, authenticator 등 다수의 user-facing repo에서 기능 개선과 운영 버그 수정이 확인됩니다.
- public/개인 repo로 `node-pod-usage`, `hello-kfp-pipeline`, `hcserve-timeline-inspector`, `platform` 등 실험/도구성 프로젝트가 확인됩니다.

### 이력서용 Bullet

- Built and maintained user-facing MLOps product surfaces across profiles, workspace/private-zone management, GPU usage APIs, project node APIs, and MLX console deployment overlays.
- Productized MLX model registry with version/file size correctness, health probes, S3/DB secret wiring, storage credential updates, runtime base image upgrades, tests, and documentation.
- Improved model registry SDK/CLI usability through reference docs, missing dependency fixes, uv migration, Makefile targets, README refresh, and E2E hurl suites.
- Managed production deployment overlays for kpb4b/kpb4r and related MLX console/builder apps, including release actions, image mirroring, namespace fixes, and manifest promotion.
- Fixed Kubeflow and platform integration issues around oauth2-proxy, image references, storage class filtering, central dashboard routing, replicas, and account/profile headers.
- Contributed broadly to legacy CLOps dashboards, Dplo/MDS, model registry, CVS, and authenticator product surfaces.

### 대표 PR

- https://oss.navercorp.com/mlops/mlx-profiles-web-app/pull/119
- https://oss.navercorp.com/mlops/mlx-profiles-web-app/pull/90
- https://oss.navercorp.com/mlops/mlx-profiles-web-app/pull/48
- https://oss.navercorp.com/mlops/mlx-model-registry/pull/60
- https://oss.navercorp.com/mlops/mlx-model-registry/pull/53
- https://oss.navercorp.com/mlops/mlx-model-registry/pull/46
- https://oss.navercorp.com/mlops/mlx-docs/pull/292
- https://oss.navercorp.com/mlops/mlx-cli-model-registry/pull/25
- https://oss.navercorp.com/mlops/kubeflow-manifests/pull/257
- https://oss.navercorp.com/mlops/kubeflow/pull/23

---

## 비교 요약

| 사람 | 강점 축 | 대표 키워드 |
|---|---|---|
| Karl Gylleus | 비동기 실행계층과 backend runtime | executor, queue, NATS, tracing, model registry, storage TTL, proto |
| 서한배 | ML/LLM serving infra와 cluster 운영 | hcserve, vLLM, Kubeflow, pipeline, Gaudi, GitOps, manifests |
| 김병훈 | user-facing product surface와 productization | profiles web, model registry, SDK/CLI, docs, deployment overlay, dashboard |

면접용 한 줄:

- Karl: "비동기 inference runtime과 model registry/storage contract를 설계한 backend platform engineer"
- 서한배: "LLM/ML serving runtime과 Kubeflow 기반 배포 인프라를 안정화한 MLOps infrastructure engineer"
- 김병훈: "MLOps 제품의 UI/API/SDK/운영 배포면을 productization한 full-stack platform engineer"

## PR Title 기반 주제 분포

| 주제 | Karl | 서한배 | 김병훈 |
|---|---:|---:|---:|
| serving/runtime/hcserve/aigw | 321 | 112 | 190 |
| model-registry/artifact/data | 163 | 31 | 190 |
| frontend/dashboard/console | 72 | 35 | 268 |
| auth/permission/apikey | 81 | 30 | 56 |
| k8s/operator/manifest | 113 | 126 | 84 |
| observability/log/metric | 112 | 23 | 175 |
| api/proto/sdk/cli | 255 | 16 | 168 |
| queue/async/scheduler | 290 | 17 | 7 |
| docs/tutorial/runbook | 51 | 29 | 100 |

해석:
- Karl은 `queue/async`, `api/proto`, `serving runtime` 비중이 높습니다.
- 서한배는 `k8s/operator/manifest`, `serving runtime`, `hcserve/vLLM` 비중이 높습니다.
- 김병훈은 `frontend/dashboard/console`, `model-registry`, `observability`, `SDK/CLI/docs` 비중이 높습니다.

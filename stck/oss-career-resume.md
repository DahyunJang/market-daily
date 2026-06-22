# Remote OSS 기반 경력기술서 초안

## 프로필 요약

Kubernetes 기반 AI/MLOps 플랫폼, 모델 서빙 런타임, 인증/인가, 관측성, E2E 테스트 자동화를 중심으로 플랫폼을 설계하고 운영해 온 엔지니어입니다. 2020년 Flova AIGW/MDS 모델 서빙 런타임 개선을 시작으로, CLOps 플랫폼의 리소스 모니터링·권한·Keycloak/OIDC 전환을 거쳐, 2025-2026년에는 MLX 플랫폼의 Kubernetes Operator, APIKey 권한 모델, accountmapper, Policy Decision Point(PDP), E2E 검증 체계와 Grafana 알람까지 확장했습니다.

remote PR 기준으로 2020-2026년 사이 `oss.navercorp.com`에서 확인된 작성 PR은 닫힌 PR 1004개, 병합 PR 813개, 열린 PR 9개입니다. 주요 작업은 `CLOps/*`, `mlops/*`, `flova-aigw/*`, `maas/*` 조직 repo에 분포하며, public GitHub에는 개인 프로젝트 `market-daily`와 여러 OSS fork가 확인됩니다.

## 핵심 역량

- Kubernetes platform engineering: CRD, controller, admission webhook, RBAC, Kustomize/ArgoCD, Istio AuthorizationPolicy
- AI serving platform: model serving runtime, batch/multi predict, inference gateway, KServe/InferenceService, model registry 연동
- 인증/인가: Keycloak/OIDC, RequestAuthentication, APIKey, accountmapper, PDP, RBAC/permission management, fail-closed authorization
- MLOps 운영 자동화: E2E test harness, Chainsaw, GitHub Actions, release workflow, cluster overlay 관리
- 관측성: Prometheus metric, Grafana dashboard, alert rule, PagerDuty/Slack routing, healthcheck/resource monitoring
- Backend/API: Go, Python, FastAPI/Flask, Kubernetes client, OpenAPI/Swagger, CLI, gRPC/protobuf
- 품질 관리: 단위 테스트, E2E smoke test, manifest validation, migration/rollback gate, 운영 runbook 작성

## 대표 프로젝트 및 기여

### 1. MLX 인증/인가 플랫폼 및 Kubernetes Operator 고도화

- 기간: 2025.01 - 2026.06
- 주요 repo: `mlops/mlx-operator`, `mlops/kubeflow-manifests`, `mlops/mdm-server`, `mlops/mlx-model-registry`, `mlops/mlx-profiles-web-app`
- 대표 PR: `mlops/mlx-operator#12`, `#661`, `#681-#686`, `#692`, `#694`

`mlx-operator` 초기 구조부터 Account, Project, Workspace, APIKey, accountmapper, OperatorConfig controller와 webhook을 확장했습니다. MLX 인증 연동을 위해 accountmapper(authserver)를 추가하고, 계정 토큰을 Kubernetes ServiceAccount 기반 인증 흐름으로 매핑하는 서버·미들웨어·metric·tracing·manifest·RBAC 계층을 구현했습니다.

2026년에는 APIKey 시스템을 재설계해 Account/Workspace/Project APIKey를 분리하고, `mlx-wrk_`, `mlx-prj_` prefix와 authType별 permission matrix를 도입했습니다. Project APIKey에 대해 InferenceService, Dataset, Model, KubeflowPipeline 등 리소스별 scope를 정의하고, webhook validation과 CRD schema를 통해 잘못된 권한 조합을 admission 단계에서 차단했습니다.

Project APIKey가 `/pipeline` 경로를 사용할 때 명시적 KubeflowPipeline writer permission을 확인한 뒤 project writer SystemAccount SA로 Authorization header를 swap하도록 accountmapper를 설계했습니다. Workspace APIKey는 pipeline 접근을 거부하고, legacy Account APIKey 경로는 호환성을 유지해 마이그레이션 중단면을 줄였습니다.

각 컴포넌트가 자체적으로 APIKey와 Project CR을 조회하던 권한 판단을 중앙화하기 위해 PDP를 설계했습니다. `POST /v1/decide` 기반 HTTP 서비스, in-process evaluator, Go HTTP client, APIKey/Project informer cache, name matching rule, membership scope config, health check, RBAC, deployment, AuthorizationPolicy를 구성했습니다. PDP는 fail-closed 원칙으로 설계했고, `/v1/decide`가 permission oracle이 되지 않도록 호출자를 제한하는 Istio AuthorizationPolicy도 추가했습니다.

마이그레이션 안정성을 위해 legacy `a-{account}` namespace 방식과 신규 `mlx-accounts/{account}` SA 방식을 dual-write gate로 운영할 수 있게 했습니다. 잘못된 gate 조합은 startup에서 실패하도록 만들어 계정 reconcile이 아무 리소스도 만들지 않는 위험한 상태를 차단했습니다.

### 2. MLX E2E 테스트, 운영 검증, 관측성 체계 구축

- 기간: 2026.03 - 2026.05
- 주요 repo: `mlops/mlx-e2e-test`, `mlops/mlx-grafana`, `mlops/mlx-ops`, `mlops/gateway-manifests`
- 대표 PR: `mlops/mlx-e2e-test#43-#53`, `#76-#80`, `#107`, `#115`, `mlops/mlx-grafana#92`, `#95-#105`

MLX 플랫폼의 serving, storage, notebook, management, failure scenario를 검증하는 E2E 테스트 체계를 정리했습니다. runner RBAC, ServiceAccount kubeconfig bootstrap, release workflow, workflow_dispatch 기반 image versioning, deploy overlay sync, ArgoCD autosync 전략을 구성해 테스트 실행과 배포 흐름을 안정화했습니다.

기존 bash 중심의 polling/diagnostic helper를 Chainsaw native primitive(`delete`, `error`, `assert timeout`, `describe`, `get`, `podLogs`, `events`) 중심으로 재작성했습니다. HTTP/gRPC/WebSocket serving, default predictor access policy, RBD/JuiceFS/C3S storage, notebook, intentional OOM failure 등 11개 테스트를 재구성했고, knv3d 환경에서 주요 케이스를 실제 실행해 검증했습니다.

E2E 결과 metric인 `e2e_test_result_total`을 기반으로 Grafana 대시보드와 alert rule을 추가했습니다. success rate, active alerts, repeated failure count, failure by test, failure category distribution을 시각화하고, 동일 test/category 실패가 반복될 때 PagerDuty와 Slack으로 분리 라우팅되도록 설계했습니다. image_pull, scheduling, storage 같은 인프라성 실패는 PagerDuty에서 제외해 온콜 노이즈를 낮추는 기준을 만들었습니다.

### 3. CLOps v1 인증 체계와 Keycloak/OIDC 전환

- 기간: 2024.09 - 2024.12
- 주요 repo: `CLOps/clops-v1`, `CLOps/clops-manifests-v1`, `CLOps/clops-environments-v1-dev`, `CLOps/install-operator`, `mlops/kubeflow-manifests`
- 대표 PR: `CLOps/clops-v1#198-#238`, `CLOps/clops-v1#234`, `CLOps/clops-manifests-v1#19-#38`

CLOps v1에서 Keycloak 기반 인증 체계로 전환하는 작업을 주도했습니다. Keycloak realm/client 설정, SAML/LDAP 전환, OIDC config, RequestAuthentication, authserver overlay, environment별 manifest를 정리했습니다.

기존 apiserver가 JWKS를 장시간 고정해 token parsing 실패가 발생하던 문제를 해결하기 위해, apiserver 내부 JWT parsing 의존을 제거하고 Istio RequestAuthentication이 제공하는 account/email header를 사용하도록 수정했습니다. 이 변경으로 JWKS rotation에 대한 운영 취약성을 낮추고, 인증 처리를 mesh/auth layer와 application layer로 분리했습니다.

authserver와 apiserver의 request authentication, unauthorized/error logging, permission config, secret update role, template expansion, manifest sync를 반복 개선했습니다. Istio 1.22.5 upgrade, DestinationRule, RequestAuthentication, keycloak manifest 구조 변경도 함께 수행했습니다.

### 4. CLOps 권한 관리, Authenticator, 운영 로그/환경 관리

- 기간: 2023.01 - 2023.12
- 주요 repo: `CLOps/clops`, `CLOps/authenticator`, `CLOps/clops-environments-*`, `CLOps/clops-manifests`, `CLOps/dashboard2`, `CLOps/billing`
- 대표 PR: `CLOps/authenticator#126`, `#128-#133`, `CLOps/clops#2097-#2098`, `#2157-#2176`

Authenticator에 `/management` path access review를 추가하고, permission management API를 위한 init permission, component access key, auth-dashboard, apiserver/authserver 환경 설정을 정리했습니다. permission config mount, model-registry path, auth manager permission, service/role/subject match API 테스트 요청도 함께 갱신했습니다.

CLOps apiserver와 authserver의 permission init config, auth-dashboard, model-registry webhook, access review, management API 권한 설정을 환경별 repo까지 연결했습니다. 운영 중 권한 누락이나 잘못된 mount path로 인한 장애를 줄이기 위해 config directory/file mount 방식을 정리하고 잘못된 file path를 skip하는 방어 로직도 추가했습니다.

로그 쪽에서는 async mode log에 response object field를 추가하고, input/output length가 없거나 0일 때 nil 처리하는 등 운영 분석에 필요한 응답 맥락을 보강했습니다. Loggiss endpoint 전환과 environment manifest 반영도 함께 수행했습니다.

### 5. CLOps metric, resource monitoring, Grafana/alerting 개선

- 기간: 2022.07 - 2023.12
- 주요 repo: `CLOps/clops`, `CLOps/resource-monitoring`, `CLOps/dashboard`, `CLOps/dashboard2`, `CLOps/grafana`, `CLOps/billing`
- 대표 PR: `CLOps/clops#1511`, `CLOps/clops#1563`, `CLOps/resource-monitoring#8-#14`

Grafana unified alerting을 사용하기 위해 Metric CR과 metric operator를 확장했습니다. `metric.grafana.version` 필드를 추가해 기존 Grafana v8 사용자는 강제 upgrade하지 않고, 필요 시 v9를 선택할 수 있게 했습니다. Grafana v9의 strict CORS 정책을 우회하기 위해 nginx proxy 리소스를 추가하고, dashboard embedding 경로가 동작하도록 desired resource를 재구성했습니다.

CLOpsDeployment에 model metric 설정을 추가해 사용자가 모델 서버의 metric port/path를 노출할 수 있게 했습니다. 해당 설정을 기반으로 PodMonitor를 생성해 project Prometheus가 모델 서버 metric을 수집하도록 controller와 CRD를 확장했습니다.

resource monitoring에서는 Prometheus query, notice mail format, existence metric, failure policy, GitHub Action 연계를 개선했습니다. dashboard metric path, healthcheck create/update page, experiment/public providers page, sanitized text input 등 운영 화면과 알람 품질도 함께 다듬었습니다.

### 6. Flova AIGW/MDS 모델 서빙 런타임 개선

- 기간: 2020.06 - 2022.09
- 주요 repo: `flova-aigw/mds`, `flova-aigw/dplo`, `flova-aigw/clova-ocr-api`, `flova-aigw/active-learning`
- 대표 PR: `flova-aigw/mds#5`, `#9`, `#26`, `#68`, `#108`, `#211`, `#221`, `#245`, `#254`

MDS 모델 서빙 런타임에서 PyTorch runtime refactor, Dockerfile 구조화, request context, API key/request_id handling, config merge, archive symlink handling, custom Swagger JSON, FastAPI/Flask app layer, multipart response, file/multi file data path를 개선했습니다.

성능과 사용성을 위해 batch request와 multi predict 기능을 구현했습니다. `batch=y` 요청에서 `batch_timeout` 동안 `batch_size`만큼 요청을 모아 predict하도록 queue/event wait 기반 batch path를 추가했고, 여러 data를 한 번에 여러 predict 대상으로 전달할 수 있도록 `pre -> predict -> post -> confidence` 호출 흐름과 context 변환을 정리했습니다.

Dplo 연동에서는 `getLog`/`print-log`, custom registry config, queue status URL, service info update, model summary, weight=0 filter 등을 개선했습니다. Clova OCR API와 active-learning repo에서는 config submodule, YAML obfuscation, benchmark script, Sentry, callback 등 운영 보조 기능을 추가했습니다.

### 7. AutoML, model registry, CLI/SDK 개선

- 기간: 2021.08 - 2022.09
- 주요 repo: `maas/automl`, `CLOps/model-registry`, `CLOps/clops`
- 대표 PR: `maas/automl#39-#121`, `CLOps/model-registry#77`, `#82`, `CLOps/clops#607`, `#626`

AutoML CLI와 server data model을 개선했습니다. experiment list 명령에서 table 형태로 더 많은 정보를 출력하도록 proto, converter, command, tests를 갱신했고, trial 생성 시 output에 trial count를 표기하도록 데이터 구조와 migration 방향을 잡았습니다.

실험 설정 검증, experiment list command, budget select, trials JSON pretty print, path config, Dockerfile conda env, test deps 등을 추가했습니다. Model registry에는 download count API와 인증 config 업데이트, SDK retry issue 해결을 반영했습니다.

### 8. 개인/public GitHub 작업

- public GitHub 계정: `DahyunJang`
- source repo: `DahyunJang/market-daily`
- fork repo: `nats-server`, `keycloak`, `khaiii`, `pytorch-bert-crf-ner`, `tensorflow-bert-ner`, `pipeline`, `ray`, `revive-adserver`, `dask-kafka`

`market-daily`에서는 Yahoo Finance RSS와 yfinance 가격 데이터를 바탕으로 매일 아침 시장 브리핑을 생성하는 Python CLI를 구현했습니다. 주요 지수, 선물, 환율, VIX, 금, Bitcoin, 한국 국채 ETF 프록시를 수집하고, Fed/CPI/전쟁/관세/BOJ/에너지/은행권 스트레스 이벤트 탐지, 유사 과거 사례 비교, OpenAI 기반 LLM 브리핑, Notion 출판, 단위 테스트를 구성했습니다.

## 이력서용 압축 Bullet

- Kubernetes 기반 MLX 플랫폼에서 Account/Project/Workspace/APIKey CRD, controller, webhook, accountmapper를 구현하고, APIKey authType 및 permission matrix를 설계해 ML 리소스별 세분화된 권한 모델을 구축했습니다.
- Project APIKey의 `/pipeline` 접근을 KubeflowPipeline writer permission과 project writer SystemAccount SA swap으로 제한해 KFP 접근 권한을 명시적 grant 기반으로 전환했습니다.
- 각 서비스에 흩어져 있던 APIKey/Project 권한 판단을 중앙 PDP HTTP 서비스로 통합하고, informer cache 기반 evaluator, Go client, Istio caller restriction, fail-closed 정책을 설계했습니다.
- MLX E2E 테스트를 Chainsaw native primitive 기반으로 재작성하고, serving/storage/notebook/failure scenario를 포괄하는 테스트 하네스와 release/deploy workflow를 안정화했습니다.
- Prometheus metric 기반 Grafana 대시보드와 반복 실패 알람을 구축해 E2E 실패를 success rate, failure category, repeated failure count 기준으로 분석하고 PagerDuty/Slack 라우팅 정책을 분리했습니다.
- CLOps v1 인증 체계를 Keycloak/OIDC, RequestAuthentication, auth header 기반으로 전환해 애플리케이션 내부 JWT parsing 의존과 JWKS rotation 리스크를 줄였습니다.
- Authenticator management API에 access review와 permission init 체계를 추가하고, auth-dashboard, apiserver, model-registry, environment manifest까지 권한 설정을 연결했습니다.
- CLOps Metric CR과 controller를 확장해 Grafana v8/v9 선택, unified alerting, nginx proxy, model metric PodMonitor 생성을 지원했습니다.
- MDS 모델 서빙 런타임에서 batch request, multi predict, FastAPI/Flask app layer, request context, multipart response, custom Swagger, Docker packaging을 개선했습니다.
- AutoML CLI에서 experiment list, output/trial count, path config, tests, migration 방향을 개선하고 model registry download count/API retry 문제를 해결했습니다.

## 작업 범위 요약

### oss.navercorp.com PR 기준

| 구분 | 수 |
|---|---:|
| 닫힌 PR | 1004 |
| 병합 PR | 813 |
| 열린 PR | 9 |
| 개인 계정 소유 repo | 14 |

### 병합 PR 상위 repo

| Repo | 병합 PR |
|---|---:|
| `CLOps/clops` | 139 |
| `CLOps/clops-v1` | 71 |
| `flova-aigw/mds` | 71 |
| `mlops/mlx-operator` | 61 |
| `mlops/mlx-e2e-test` | 45 |
| `CLOps/crong` | 30 |
| `mlops/hcserve` | 29 |
| `CLOps/authenticator` | 28 |
| `CLOps/clops-environments-v1-dev` | 23 |
| `CLOps/dashboard2` | 22 |

### 연도별 병합 PR

| 연도 | 병합 PR | 주요 축 |
|---|---:|---|
| 2020 | 37 | Flova AIGW/MDS 모델 서빙 런타임, OCR/active-learning 운영 보조 |
| 2021 | 84 | MDS multi predict, AutoML CLI, model registry, CLOps 초기 운영 |
| 2022 | 102 | CLOps metric/resource monitoring, Grafana upgrade, dashboard/healthcheck |
| 2023 | 252 | CLOps auth/permission, authenticator, logging, environment 운영 |
| 2024 | 185 | CLOps v1, Keycloak/OIDC, Istio RequestAuthentication, manifests |
| 2025 | 33 | MLX operator 초기 Account/APIKey/accountmapper 구조 |
| 2026 | 120 | MLX APIKey/PDP/authz, E2E 테스트, Grafana 알람, Kubeflow/Istio 운영 |

### 주제별 PR title 기반 분류

| 주제 | 관련 병합 PR 수 |
|---|---:|
| auth / Keycloak / APIKey / PDP / RBAC | 225 |
| observability / logging / metrics / alert | 191 |
| serving runtime / gateway / Istio | 152 |
| operator / CRD / controller / manifest | 152 |
| E2E / CI / test / release | 123 |
| billing / resource / quota / cost | 43 |
| docs / guides | 40 |
| AutoML / model registry | 38 |

## 대표 근거 링크

- MLX accountmapper 초기 구현: https://oss.navercorp.com/mlops/mlx-operator/pull/12
- MLX APIKey `/pipeline` writer SA swap: https://oss.navercorp.com/mlops/mlx-operator/pull/686
- MLX PDP 중앙 authz 서비스: https://oss.navercorp.com/mlops/mlx-operator/pull/692
- MLX E2E Chainsaw 재작성: https://oss.navercorp.com/mlops/mlx-e2e-test/pull/107
- MLX E2E Grafana dashboard/alert: https://oss.navercorp.com/mlops/mlx-grafana/pull/92
- CLOps v1 RequestAuthentication 전환: https://oss.navercorp.com/CLOps/clops-v1/pull/234
- CLOps Authenticator access review: https://oss.navercorp.com/CLOps/authenticator/pull/126
- CLOps Grafana metric upgrade: https://oss.navercorp.com/CLOps/clops/pull/1511
- CLOpsDeployment model metric: https://oss.navercorp.com/CLOps/clops/pull/1563
- MDS batch request: https://oss.navercorp.com/flova-aigw/mds/pull/26
- MDS multi predict: https://oss.navercorp.com/flova-aigw/mds/pull/211
- AutoML experiment list: https://oss.navercorp.com/maas/automl/pull/106
- public GitHub market-daily: https://github.com/DahyunJang/market-daily

## 작성 근거와 한계

- 사내 remote 기준: `oss.navercorp.com` 계정 `dahyun-jang`, GitHub Enterprise PR search와 repo list
- public remote 기준: GitHub 계정 `DahyunJang`, public repos API
- 수치 기준: 2026-06-17 조회 시점의 PR search 결과
- "병합 PR 수"는 작성자 기준 PR search 결과이며, 실제 릴리즈 반영 여부나 운영 영향도는 repo별 배포 이력까지 별도 확인해야 합니다.
- 정량 성과 지표(장애 감소율, TPS 개선율, 온콜 감소율 등)는 remote PR만으로 검증되지 않아 넣지 않았습니다.

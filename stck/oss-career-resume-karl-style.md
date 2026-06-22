# Karl Gylleus PR 기준 경력기술서 버전

## 작성 방향

이 버전은 `karl-gylleus`의 PR에서 보이는 엔지니어링 기준을 참고해 작성했습니다. Karl의 PR은 대체로 비동기 실행계층, 큐/워커 모델, API/proto contract, storage semantics, tracing/metrics, rate limit/auth 같은 플랫폼 코어 기능을 짧고 직접적인 bullet로 설명합니다.

따라서 이 문서는 기존의 포괄적인 연도별 이력보다, "어떤 플랫폼 문제를 어떤 설계로 풀었는가"를 더 전면에 둡니다. Karl의 작업을 내 작업으로 주장하지 않고, PR 작성 스타일과 기술 강조점을 벤치마크로 삼아 내 remote 작업을 재구성한 버전입니다.

## 프로필 요약

Kubernetes 기반 MLOps 플랫폼에서 인증/인가, APIKey 권한 모델, operator/controller, E2E 검증, 관측성, 모델 서빙 운영을 구현해 온 플랫폼 엔지니어입니다. 주요 작업은 MLX와 CLOps의 control plane, authz path, serving gateway, test harness, Grafana/alerting, model serving runtime 개선에 집중되어 있습니다.

가장 강한 축은 사용자의 요청이 실제 ML workload까지 도달하기 전후의 경로를 안전하게 만드는 것입니다. APIKey를 어떤 principal로 해석할지, 어떤 리소스 권한으로 제한할지, 어떤 ServiceAccount로 downstream을 호출할지, 실패와 지연을 어떻게 관측할지, 배포 전후에 어떤 E2E로 검증할지를 하나의 플랫폼 설계 문제로 다뤄왔습니다.

## Core Engineering Themes

- Authz path design: Account/Workspace/Project APIKey, accountmapper, PDP, ServiceAccount token swap, Istio AuthorizationPolicy
- Kubernetes control plane: CRD schema, admission webhook, controller reconciliation, RBAC, Kustomize/ArgoCD overlays
- Serving reliability: KServe/InferenceService, predictor access policy, gateway authz, Kubeflow Pipeline access, model serving runtime
- Test and release safety: Chainsaw E2E, GitHub Actions, release workflow, smoke test matrix, cluster overlay validation
- Observability: OpenTelemetry-oriented logging context, Prometheus metrics, Grafana dashboards, PagerDuty/Slack alert routing
- API and contract hygiene: authType-specific permission matrix, name matching rules, Markdown/runbook contracts, client/server auth boundary

## Representative Work

### 1. MLX APIKey Authorization and accountmapper

Problem:
MLX needed to support multiple APIKey scopes without letting a broad credential silently become a privileged downstream identity. Workspace, Project, and legacy Account APIKeys had different semantics, but they shared parts of the ingress and downstream request path.

Design:
- Split APIKey identity into Account, Workspace, and Project auth types.
- Use explicit token prefixes such as `mlx-wrk_` and `mlx-prj_` to route principal handling.
- Validate permission combinations at admission time through CRD schema and webhook logic.
- Treat `/pipeline` as a special downstream path that requires KubeflowPipeline writer permission.
- Swap Project APIKey requests to the project writer SystemAccount SA only after permission checks pass.
- Keep legacy Account APIKey behavior compatible during migration.

Implementation highlights:
- Implemented accountmapper routing for Workspace deny, Project permission gate, and legacy Account compatibility.
- Added Project APIKey lookup helpers and race-safe NotFound behavior.
- Added tests for KubeflowPipeline permission checks, malformed token handling, and principal parsing.
- Suppressed conflicting downstream identity headers for Project/Workspace keys to avoid polluting `kubeflow-userid` semantics.
- Added gateway-side stripping of client-supplied `x-mlx-principal` headers to prevent spoofing.

Resume bullet:
Designed and implemented scoped APIKey authorization for MLX, separating Account/Workspace/Project principals and enforcing KubeflowPipeline access through explicit Project permission plus SystemAccount token swap.

### 2. Central PDP for Server-Side Authorization

Problem:
Authorization decisions were spreading across components. Each server could end up reimplementing Kubernetes APIKey/Project lookup and resource matching rules, making the system harder to audit and easier to diverge.

Design:
- Introduce a central Policy Decision Point that answers `(principal, action, resource) -> ALLOW/DENY`.
- Keep PDP as a pure decision service with no TokenRequest side effects.
- Make callers responsible for decomposing their request context into action/resource.
- Use fail-closed behavior when the decision service is unavailable or the principal is invalid.
- Keep public/visibility resource overrides outside PDP so the decision layer remains grant-focused.

Implementation highlights:
- Built `pkg/pdp` with evaluator, types, config loader, HTTP server, HTTP client, and name matching logic.
- Backed evaluation with informer-cache access to APIKey and Project CRs.
- Added Dockerfile, deployment manifests, ServiceAccount, RBAC, ConfigMap, Service, and AuthorizationPolicy.
- Restricted `/v1/decide` callers to trusted namespaces to avoid creating a permission oracle.
- Added developer README and ADR explaining why PDP exists and why visibility checks stay at callers.

Resume bullet:
Built a central PDP for MLX authorization, consolidating APIKey and project permission evaluation behind a fail-closed HTTP decision service with Kubernetes informer cache and Istio caller restrictions.

### 3. MLX E2E Harness and Failure Observability

Problem:
MLX platform changes touched multiple clusters and components, but E2E tests were too script-heavy and difficult to diagnose. Failures needed to be classified, monitored, and routed without paging on every infrastructure flake.

Design:
- Replace fragile bash polling with declarative Chainsaw primitives where possible.
- Keep only protocol probes and catch macros as scripts.
- Classify failures by category so alerting can separate product regressions from infra noise.
- Build dashboards around repeated failure behavior rather than one-off failures.

Implementation highlights:
- Rewrote 11 E2E scenarios using Chainsaw native primitives.
- Covered HTTP/gRPC/WebSocket serving, default predictor access policy, storage, notebook, and intentional OOM failure.
- Added runner RBAC, local admin-kubeconfig bootstrap, release workflow, and deployment overlay synchronization.
- Added `e2e_test_result_total` dashboard panels for success rate, active alerts, repeated failure count, failure by test, and failure category distribution.
- Split repeated failure alerts so product failures can page while image pull, scheduling, and storage issues can stay Slack-only.

Resume bullet:
Rebuilt the MLX E2E test harness around Chainsaw and Prometheus/Grafana, improving diagnosis for serving, storage, notebook, and failure scenarios while separating actionable regressions from infra noise.

### 4. CLOps Keycloak/OIDC and RequestAuthentication Migration

Problem:
CLOps v1 carried application-side JWT parsing logic that assumed JWKS stability. Long-running services could fail token parsing when keys rotated, and auth behavior was tightly coupled to application code.

Design:
- Move JWT verification responsibility to Istio RequestAuthentication.
- Make apiserver consume trusted request auth headers rather than parsing tokens directly.
- Keep Keycloak realm/client and environment manifests explicit.
- Update authserver/apiserver configs together with environment overlays.

Implementation highlights:
- Removed internal token parsing from apiserver request paths.
- Added account/email header handling from RequestAuthentication.
- Updated Keycloak realm config, SAML/LDAP transition, authserver overlay, and environment manifests.
- Improved unauthorized/error logs and permission config handling during the migration.

Resume bullet:
Migrated CLOps v1 authentication toward Keycloak/OIDC and Istio RequestAuthentication, reducing application-side JWT parsing risk and separating mesh-level identity verification from business APIs.

### 5. CLOps Permission Management and Authenticator

Problem:
Permission management APIs required consistent component access keys, init permission config, and access review behavior across authserver, apiserver, auth-dashboard, and model-registry paths.

Design:
- Add access review to management APIs.
- Move component access permissions into explicit init config.
- Keep environment-level permission config synchronized with service behavior.
- Make config mount behavior predictable to reduce operational mistakes.

Implementation highlights:
- Added management API access review.
- Added permission-manager init permissions.
- Updated service, role, subject, search, and match API test requests.
- Fixed config path handling and skipped bad paths defensively.
- Connected auth-dashboard and model-registry permission paths through environment manifests.

Resume bullet:
Implemented CLOps permission-management access review and init-permission wiring across authenticator, apiserver, auth-dashboard, and model-registry integration paths.

### 6. Metric, Dashboard, and Alerting Control Plane

Problem:
CLOps needed to support Grafana unified alerting without forcing every existing metric instance to upgrade at once. MLX later needed E2E result visibility and noise-aware alert routing.

Design:
- Add explicit version selection to metric CRs.
- Keep backward compatibility for existing Grafana v8 deployments.
- Introduce proxy resources where Grafana v9 CORS behavior affects dashboard embedding.
- Alert on repeated failure patterns instead of isolated failures.

Implementation highlights:
- Added `metric.grafana.version` and v8/v9 rendering paths.
- Added nginx proxy desired resources for Grafana v9 dashboard embedding.
- Added model metric config on CLOpsDeployment and PodMonitor generation.
- Built MLX E2E Grafana dashboard and alert rules around repeated failure count.

Resume bullet:
Extended observability control planes for CLOps and MLX, adding Grafana version migration support, model metric scraping, E2E result dashboards, and category-aware alert routing.

### 7. Model Serving Runtime and Batch/Multi Predict

Problem:
Model serving paths needed better request batching, multi-input prediction, runtime packaging, and request context handling.

Design:
- Preserve the handler call order while allowing one request to expand into multiple prediction contexts.
- Batch requests by timeout and size where the model supports it.
- Keep request metadata and response metadata explicit enough for debugging latency and context behavior.

Implementation highlights:
- Added MDS batch request support with queue/event wait behavior.
- Added multi predict support through `pre -> predict -> post -> confidence`.
- Improved FastAPI/Flask app layers, request context, multipart response, Dockerfile structure, custom Swagger JSON, API key/request_id handling, and file/multi-file paths.

Resume bullet:
Improved the MDS model serving runtime with batch request and multi-predict support, while restructuring request context, app layers, packaging, and response handling.

### 8. AutoML and Model Registry API Contracts

Problem:
Experiment and model registry APIs needed clearer client-facing metadata, better CLI output, and safer follow-up processing after upload/finalize flows.

Design:
- Make CLI outputs useful for operators without requiring raw object inspection.
- Reflect important lifecycle states in API responses.
- Keep proto/API/client contracts aligned with backend behavior.

Implementation highlights:
- Added AutoML experiment list output improvements, trial count output, proto updates, converter changes, and tests.
- Added model registry download count API and SDK retry fixes.
- Added model version `uploadDone` style lifecycle metadata in related model registry work.

Resume bullet:
Improved AutoML and model registry API contracts by adding operator-friendly CLI output, lifecycle metadata, proto/client updates, and retry/download-count behavior.

## Interview-Ready Version

- I work mostly at the boundary between platform control plane and runtime execution path.
- My recent work is authz-heavy: APIKey semantics, principal mapping, ServiceAccount swap, PDP, Istio AuthorizationPolicy, and fail-closed behavior.
- I prefer explicit contracts: authType-specific permission matrix, CRD/webhook validation, name matching rules, and runbooks that say what was actually verified.
- For reliability, I build E2E and observability together. A test that fails without classification is not enough; it needs category, metric, dashboard, and alert routing.
- For migration work, I avoid big-bang switches. I use dual-write gates, compatibility paths, and startup validation to make invalid states fail loudly.

## Strong Resume Bullets

- Designed scoped APIKey authorization for MLX, separating Account, Workspace, and Project principals and enforcing KubeflowPipeline access through explicit Project permission plus writer SystemAccount token swap.
- Built a central PDP service for MLX authorization decisions, including evaluator, HTTP API, client, name matching, Kubernetes informer-cache lookups, deployment manifests, RBAC, and Istio caller restriction.
- Hardened APIKey security by requiring provisioned key phase, pruning stale AuthorizationPolicies, enforcing writer scope for KubeflowPipeline swap, and stripping spoofable principal headers at the gateway.
- Rebuilt MLX E2E tests around Chainsaw primitives and added Prometheus/Grafana dashboards plus PagerDuty/Slack alert routing based on repeated failure categories.
- Migrated CLOps v1 authentication from application-side JWT parsing toward Keycloak/OIDC and Istio RequestAuthentication headers to reduce JWKS rotation risk.
- Added CLOps permission-management access review and init-permission wiring across authenticator, apiserver, auth-dashboard, model-registry, and environment manifests.
- Extended CLOps metric control plane with Grafana v8/v9 selection, unified alerting support, nginx proxy resources, and model metric PodMonitor generation.
- Improved MDS model serving runtime with batch request and multi-predict support, including request context, app layer, multipart response, Docker packaging, and custom Swagger handling.
- Improved AutoML and model registry API/client contracts through experiment list output, proto/converter updates, lifecycle metadata, download count API, and retry behavior.

## Karl PR Benchmark Notes

Karl Gylleus PR 기준으로 본 주요 패턴:

- `CLOps/executor#3`: OpenTelemetry tracing, NATS header context propagation, Jaeger local validation
- `CLOps/executor#4`: dynamic workers, request buffer, grouping terminology, max worker control
- `CLOps/clops#2193`: queue-based auth/rate limit, provider queue policy, middleware-level queue extraction
- `CLOps/model-registry#197`: model version upload lifecycle metadata
- `CLOps/model-registry-v1#6`: tracing and Prometheus metrics for server requests
- `CLOps/cvs#12`: TTL-based storage expiry across Redis and memory storage
- `CLOps/cvs#20`: Redis connection pooling, cluster/sentinel client abstraction

이 버전은 위 PR들의 기술적 톤을 참고해 내 작업을 runtime path, API contract, authz boundary, telemetry, migration safety 중심으로 재배치했습니다.

## Evidence Summary

- 내 PR 기준: `oss.navercorp.com` 계정 `dahyun-jang`, 병합 PR 813개
- Karl 기준: `oss.navercorp.com` 계정 `karl-gylleus`, 닫힌 PR 982개, 병합 PR 956개
- Karl PR 상위 repo: `CLOps/clops`, `CLOps/model-registry`, `flova-aigw/aigw`, `CLOps/proto`, `mlops/hcserve`, `CLOps/executor`
- 작성 시점: 2026-06-17 조회 결과

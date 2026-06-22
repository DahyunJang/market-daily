# References

## Graduation paper: HTTP adaptive streaming

- Paper: [Why Is HTTP Adaptive Streaming So Hard?](https://dl.acm.org/doi/abs/10.1145/2797022.2797031)
- DOI: [10.1145/2797022.2797031](https://doi.org/10.1145/2797022.2797031)
- Venue: ACM APSys 2015, Proceedings of the 6th Asia-Pacific Workshop on Systems
- Authors: Sangwook Bae, Dahyun Jang, KyoungSoo Park
- Key topics:
  - HTTP Adaptive Streaming, Adaptive Bitrate(ABR), DASH 계열 비디오 스트리밍
  - chunk duration이 bitrate adaptation logic에 미치는 영향
  - advertised quality와 실제 encoding rate 차이로 인한 client-side quality selection 오류
  - TCP/HTTP 의존성으로 인한 rapidly-changing bandwidth 대응 한계
  - controlled experiment 기반 기존 adaptive streaming scheme의 bandwidth utilization 문제 분석
  - bandwidth, player buffer, media chunk 특성을 함께 고려하는 rate adaptation 필요성
- Korean summary:
  - HTTP adaptive streaming은 콘텐츠를 chunk 단위로 나누고, 클라이언트가 네트워크 상태에 맞춰 다음 chunk의 품질을 선택하는 방식입니다. HTTP/CDN 인프라를 그대로 쓸 수 있어 배포는 쉽지만, chunk 단위 전송이라는 구조 때문에 실제 대역폭 변화에 빠르고 안정적으로 적응하기 어렵습니다.
  - 이 논문은 적응형 스트리밍이 어려운 이유를 세 가지로 정리합니다. 첫째, chunk duration 선택이 품질 전환의 민감도와 안정성에 직접 영향을 줍니다. 둘째, 표시된 품질 수준과 실제 인코딩 bitrate가 다르면 클라이언트의 선택 로직이 잘못된 판단을 할 수 있습니다. 셋째, TCP/HTTP 위에서 chunk를 순차 다운로드하는 구조는 급격한 bandwidth 변화에 대응하기 어렵고 대역폭 활용률을 떨어뜨릴 수 있습니다.
  - 결론적으로 단순히 최근 다운로드 속도나 버퍼 길이만 보는 adaptation으로는 안정적인 QoE를 만들기 어렵고, chunk 특성, 실제 encoding rate, 네트워크 변화, buffer 상태를 함께 보는 더 정교한 rate adaptation logic이 필요하다는 점을 제시합니다.
- Career relevance:
  - 초기 연구 주제는 비디오 스트리밍이지만, "변동하는 시스템 상태를 관찰해 요청 처리 품질과 처리율을 동적으로 조절한다"는 점에서 LLM serving의 queueing, batching, capacity-aware scheduling, latency/throughput trade-off 문제와 연결됩니다.
  - 현재 이력서에서는 연구 경험 자체를 크게 부각하기보다, 네트워크/서빙 시스템의 adaptive scheduling 문제를 일찍 다뤄본 배경으로 짧게 언급하는 것이 적절합니다.

## MLX Operator workspace/project auth design

- File: [mlx-operator-workspace-project-auth-design.md](/Users/user/code/prop/stck/references/mlx-operator-workspace-project-auth-design.md)
- Title: MLX Operator Workspace / Project / Auth Design
- Key topics:
  - Workspace / Project 기반 MLOps control plane 리소스 모델
  - Workspace는 테넌트/조직/리소스 할당 경계, Project는 워크로드/권한/과금 경계로 분리
  - User, APIKey, ServiceAccount 인증 주체와 workspace/project role 기반 인가 모델
  - MLX API Server의 platform-level authorization과 Operator의 Kubernetes/Istio policy materialization 분리
  - namespace, RoleBinding, ServiceAccount, Secret, ResourceQuota, NetworkPolicy 기반 project isolation

## HyperCLOVA X serving optimization

- File: [hyperclova-x-serving-queue-continuous-batching.pdf](/Users/user/code/prop/stck/references/hyperclova-x-serving-queue-continuous-batching.pdf)
- Title: HyperCLOVA X 무지출 챌린지: GPU 50배 아껴쓰는 서빙 기술
- Key topics:
  - AsyncAPI, NATS JetStream, Subject, key/value store 기반 queue API
  - CLOpsDeployment Executor 기반 요청 fetch, 결과 전달, 상태 추적
  - LoRA weight / batch key 기반 request batching
  - real-time / batch 타입 priority queue와 weighted round robin 처리
  - hcserve continuous batching, prefill/decode/filter, KV cache capacity 기반 scheduling
  - Efficient MHA, KV cache memory management, INT8 KV cache, Multi LoRA optimization

## MLX E2E test system

- File: [mlx-e2e-test-share.pdf](/Users/user/code/prop/stck/references/mlx-e2e-test-share.pdf)
- Title: MLX E2E 테스트 공유
- Key topics:
  - Chainsaw YAML 기반 E2E assertion DSL과 테스트 디렉토리 구조
  - Argo Workflows CronWorkflow, WorkflowTemplate, profile별 병렬 테스트 실행
  - Argo CD ApplicationSet, Kustomize overlay, SealedSecrets 기반 6개 클러스터 GitOps 배포
  - general / serving / storage / data / failure 프로파일 구성
  - flaky 안정화를 위한 consecutive success 기준과 cluster-admin / cluster-member 권한 분리
  - e2e-report, chainsaw log, failure context 기반 failure category 자동 분류
  - Prometheus/Grafana metric, Slack webhook, PagerDuty 기반 반복 실패 알림
  - synthetic probe로 Cilium CNI, Istio xDS, admission webhook 부담 신호 감지

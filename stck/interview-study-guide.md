# Interview Study Guide

대상 포지션:

- Machine Learning Infrastructure Engineer
- MLOps Platform Engineer
- LLM Serving / Inference Systems Engineer
- Large-scale Ad Serving ML Infrastructure Engineer

핵심 포지셔닝:

> Kubernetes 기반 MLOps 플랫폼과 모델 서빙 런타임을 개발하며, 모델 배포·인퍼런스·모니터링·과금·E2E 검증·장애 대응을 end-to-end로 다뤄온 ML Infrastructure Engineer입니다. LLM 모델 연구 자체보다는, 대규모 모델이 실제 서비스에서 안정적으로 실행되도록 하는 serving system, platform control plane, observability, reliability에 강점이 있습니다.

---

## 1. 자기소개 / 경력 설명

### 예상 질문

- 자기소개를 해주세요.
- 최근에 어떤 일을 했나요?
- 본인의 강점은 무엇인가요?
- 왜 이 포지션에 적합하다고 생각하나요?
- LLM 학습/추론 시스템 포지션인데, 본인의 경험과 어떻게 연결되나요?

### 답변 방향

강조할 것:

- Kubernetes 기반 MLOps 플랫폼
- 모델 serving runtime
- 큐 기반 비동기 인퍼런스
- Continuous batching
- 워크스페이스/프로젝트 기반 권한 모델
- 인퍼런스 로그, 토큰 사용량, 과금
- E2E 테스트, 장애 모니터링
- NFV 기반 고성능 시스템 경험

조심할 것:

- LLM pre-training을 직접 했다고 말하지 않기
- CUDA/Triton kernel 최적화 경험을 과장하지 않기
- 데이터 플랫폼/SDN은 오래된 경력이라 상세 구현보다 기반 경험으로 설명하기

### 1분 자기소개 예시

저는 Kubernetes 기반 MLOps 플랫폼과 모델 서빙 런타임을 개발해 온 ML Infrastructure Engineer입니다. 최근에는 워크스페이스/프로젝트 기반 리소스 모델, 사용자별 RBAC, APIKey 기반 인증/인가, 큐 기반 비동기 인퍼런스, 인퍼런스 로그와 토큰 사용량 집계, 과금, 모니터링, E2E 테스트 시스템을 개발했습니다.

Python 기반 비동기 모델 서버와 continuous batching 서버도 개발했기 때문에, LLM serving에서 중요한 queueing, batching, throughput/latency trade-off를 시스템 관점에서 이해하고 있습니다. 또한 초기 경력에서 NFV 기반 고성능 로드밸런서를 개발하며 Huge Page, Ring Buffer, Maglev Hash 같은 저지연·고처리량 시스템 경험을 쌓았습니다. 이 경험을 바탕으로 대규모 ML serving 시스템의 reliability, scalability, performance 문제를 다루는 역할에 강점이 있습니다.

---

## 2. Kubernetes / MLOps Platform

### 예상 질문

- Kubernetes Operator를 왜 사용했나요?
- CRD와 Controller는 어떤 역할을 하나요?
- Workspace/Project 구조는 왜 필요했나요?
- 사용자별 Role/RBAC는 어떻게 설계했나요?
- 모델 배포와 인퍼런스 요청은 어떤 흐름으로 처리되나요?
- Istio/Kubeflow를 운영하면서 어려웠던 점은 무엇인가요?
- E2E 테스트는 어떤 시나리오를 검증했나요?

### 핵심 개념

#### Kubernetes Operator

- Kubernetes resource를 선언형 API로 확장하는 방식
- CRD로 원하는 상태를 정의
- Controller가 실제 클러스터 상태를 관찰하고 reconcile
- 복잡한 플랫폼 리소스 생명주기를 자동화하기 좋음

#### Reconcile Loop

```text
Desired State(CRD) -> Controller observes current state -> Diff -> Create/Update/Delete resources -> Status update
```

설명 포인트:

- 사용자가 Project를 만들면 Operator가 필요한 namespace, Role, RoleBinding, ServiceAccount, workload, monitoring resource를 생성
- 장애나 drift가 생기면 다시 reconcile해 원하는 상태로 복구

#### Workspace / Project 모델

- Workspace: 조직 또는 사용자 그룹 단위
- Project: 실제 모델 학습/배포/추론 단위
- Project 단위로 권한, 리소스, 모니터링, 과금, 워크로드 관리

### 답변 예시

Kubernetes 기본 리소스만으로는 ML 플랫폼의 워크스페이스, 프로젝트, 모델 배포, 권한, 모니터링, 과금 같은 도메인 개념을 표현하기 어렵습니다. 그래서 CRD로 Workspace와 Project 같은 플랫폼 리소스를 정의하고, Operator가 이를 reconcile하도록 설계했습니다. 사용자가 Project를 생성하면 Operator가 필요한 Kubernetes 리소스와 RBAC, ServiceAccount, 모니터링 리소스를 자동으로 생성하고, 상태 drift가 발생하면 다시 원하는 상태로 맞춥니다.

---

## 3. 인증 / 인가 / RBAC

### 예상 질문

- RBAC와 APIKey는 어떻게 연결했나요?
- 프로젝트별 권한은 어떻게 분리했나요?
- ServiceAccount는 어떤 역할을 했나요?
- 인증과 인가를 어떻게 나눠서 설계했나요?
- 멀티테넌트 ML 플랫폼에서 가장 중요한 보안 포인트는 무엇인가요?

### 핵심 개념

#### 인증과 인가

- Authentication: 사용자가 누구인지 확인
- Authorization: 그 사용자가 무엇을 할 수 있는지 판단

#### ML 플랫폼에서의 인가 단위

- Workspace
- Project
- Model
- Inference endpoint
- Pipeline
- Dataset
- Admin operation

### 답변 방향

- 인증은 APIKey, user identity, ServiceAccount 등으로 처리
- 인가는 Project/Workspace 단위 Role/RBAC로 판단
- 모델 서버로 가기 전 Istio/API Gateway/API server 계층에서 검증
- downstream Kubernetes 리소스 접근은 ServiceAccount로 제한

### 답변 예시

프로젝트별로 사용자가 수행할 수 있는 작업이 다르기 때문에 Workspace/Project 단위로 Role을 나눴습니다. 사용자 요청은 APIKey나 인증 헤더를 통해 식별하고, 해당 사용자가 특정 Project에 대해 어떤 Role을 가지고 있는지 확인한 뒤 요청을 허용했습니다. Kubernetes 리소스 접근은 ServiceAccount와 RoleBinding으로 제한해, 애플리케이션 권한과 클러스터 권한이 과도하게 섞이지 않도록 했습니다.

---

## 4. Model Serving / Continuous Batching

### 예상 질문

- Continuous batching이 무엇인가요?
- 일반 batching과 continuous batching의 차이는 무엇인가요?
- 큐 기반 인퍼런스를 왜 사용했나요?
- latency와 throughput trade-off를 어떻게 조절하나요?
- LLM serving에서 prefill과 decode가 왜 중요한가요?
- vLLM의 PagedAttention은 어떤 문제를 해결하나요?
- SGLang의 prefix caching은 어떤 workload에서 효과적인가요?
- LMCache는 기존 prefix caching과 어떤 문제를 다루나요?

### 핵심 개념

#### 일반 batching

- 정해진 시간 또는 개수만큼 요청을 모아 한 번에 처리
- batch가 실행되는 동안 새 요청은 다음 batch까지 대기

#### Continuous batching

- 실행 중인 batch에 새 요청을 동적으로 합류시키거나, decode step마다 batch 구성을 갱신
- LLM처럼 요청마다 생성 길이가 다른 workload에 유리
- GPU utilization을 높이고 throughput을 개선

#### LLM inference 단계

- Prefill
  - prompt token 전체를 한 번에 처리
  - compute intensive
  - 긴 prompt, RAG context, system prompt가 길수록 TTFT에 큰 영향
- Decode
  - token을 하나씩 생성
  - memory bandwidth와 KV cache 접근이 중요
  - 동시 요청 수가 많아질수록 KV cache 메모리와 bandwidth가 병목이 됨

#### KV Cache 관점

- Transformer attention에서 이전 token들의 Key/Value tensor를 layer별로 저장
- Prefill 단계에서 prompt의 KV cache를 만들고, decode 단계에서 새 token의 KV를 append
- 전체 prefix를 매 token마다 다시 계산하지 않게 해 decode 비용을 줄임
- sequence length, layer 수, head 수, 동시 요청 수에 비례해 GPU 메모리를 많이 사용
- cache eviction, fragmentation, offloading, routing이 serving 성능에 직접 영향을 줌

#### Prefix Caching

- 동일한 system prompt, few-shot example, agent instruction, RAG 문서 prefix를 공유하는 요청에서 KV cache를 재사용
- prefill 계산을 줄여 TTFT를 개선하고 GPU cycle을 절약
- 효과는 prefix hit rate, prompt canonicalization, tokenizer 일관성, cache namespace, eviction policy에 좌우됨
- multi-turn conversation, document QA, agent workflow처럼 반복 context가 많은 workload에서 유리

#### SGLang / RadixAttention

- SGLang은 LLM/multimodal model을 위한 고성능 serving framework
- RadixAttention과 prefix caching을 통해 공통 prefix의 KV cache를 재사용하는 데 초점을 둠
- radix tree 계열 구조로 prefix match를 찾고, 동일 prefix를 가진 요청 간 중복 prefill을 줄임
- system prompt가 긴 서비스, multi-turn conversation, agentic workflow, RAG처럼 prompt prefix가 반복되는 경우 설명하기 좋음

#### LMCache

- LMCache는 LLM inference를 위한 KV cache management layer
- KV cache를 단일 inference engine 내부의 임시 상태로만 보지 않고, CPU memory, local disk, remote backend 등으로 offload/reuse하는 관점
- request, session, engine instance를 넘어서 KV cache 재사용을 목표로 함
- prefix뿐 아니라 reusable text segment 기반의 KV reuse, long-context/RAG/multi-turn workload의 TTFT 개선과 연결됨
- trade-off는 cache lookup/transfer 비용, serialization, eviction, cache consistency, GPU memory pressure와의 균형

#### 주요 metric

- TTFT: Time To First Token
- TPOT: Time Per Output Token
- Throughput: tokens/sec 또는 requests/sec
- P50/P95/P99 latency
- GPU utilization
- Queue wait time

### 답변 예시

Continuous batching은 요청을 고정된 batch로만 처리하지 않고, 실행 중인 추론 과정에서 새 요청을 동적으로 batch에 포함하거나 완료된 요청을 제거하면서 GPU 활용률을 높이는 방식입니다. LLM은 요청마다 prompt 길이와 output 길이가 달라서 일반 batching을 사용하면 짧은 요청이 긴 요청 때문에 기다리거나 GPU가 비는 시간이 생깁니다. Continuous batching은 decode step마다 batch 구성을 조정해 throughput을 높이고 tail latency를 줄이는 데 도움이 됩니다.

---

## 5. LLM Inference Internals

### 예상 질문

- KV cache는 무엇인가요?
- PagedAttention은 왜 필요한가요?
- Speculative decoding은 어떻게 동작하나요?
- Prefix caching은 언제 효과적인가요?
- Quantization은 inference에 어떤 영향을 주나요?
- GPU 메모리 병목은 어떻게 분석하나요?

### 핵심 개념

#### KV Cache

- Transformer attention에서 이전 token의 Key/Value를 저장
- 다음 token 생성 시 전체 prefix를 다시 계산하지 않도록 함
- 긴 context와 많은 concurrent request에서 메모리 사용량이 커짐

#### PagedAttention

- KV cache를 연속된 큰 메모리 블록으로 잡지 않고 page/block 단위로 관리
- 메모리 fragmentation 감소
- 더 많은 request를 동시에 처리 가능

#### Speculative Decoding

- 작은 draft model이 여러 token 후보를 먼저 생성
- 큰 target model이 이를 검증
- 맞는 token은 한 번에 accept해 decode 속도 개선

#### Prefix Caching

- 동일한 system prompt 또는 prefix를 공유하는 요청에서 KV cache 재사용
- 챗봇, agent, retrieval-augmented workload에서 효과적

#### Cache-aware Routing

- prefix cache 또는 KV cache가 있는 replica로 요청을 보내면 prefill 재계산을 줄일 수 있음
- session affinity, consistent hashing, Maglev Hash 같은 routing 기법과 연결됨
- cache locality만 보면 특정 replica에 hot spot이 생길 수 있으므로 load, cache hit rate, queue depth를 함께 봐야 함

### 답변 팁

직접 구현 경험이 없다면:

> 직접 kernel 수준에서 구현해본 경험은 제한적이지만, serving system 관점에서 KV cache가 concurrency와 memory capacity에 미치는 영향, continuous batching이 throughput과 latency에 미치는 영향은 이해하고 있습니다. 현재 vLLM/SGLang internals, prefix caching, LMCache 기반 KV cache offloading/reuse를 보완 학습 중입니다.

### 답변 예시

KV cache는 LLM inference에서 이전 token의 attention Key/Value를 저장해 다음 token 생성 시 전체 prefix를 다시 계산하지 않도록 하는 구조입니다. 이 덕분에 decode는 빨라지지만, 긴 context와 많은 동시 요청에서는 GPU memory를 크게 사용합니다. 그래서 vLLM의 PagedAttention처럼 KV cache를 page/block 단위로 관리하거나, SGLang의 prefix caching처럼 공통 prefix를 재사용하거나, LMCache처럼 KV cache를 GPU 밖 계층 저장소로 offload/reuse하는 접근이 중요해집니다.

SGLang의 prefix caching은 system prompt, few-shot example, multi-turn conversation, RAG 문서처럼 반복되는 prefix가 많은 workload에서 효과적입니다. 반면 LMCache는 KV cache를 inference engine 내부 상태에만 묶어두지 않고, CPU memory, local disk, remote backend까지 확장해 재사용하려는 관점입니다. 운영 시스템에서는 cache hit rate, TTFT, GPU memory pressure, cache transfer 비용, replica별 queue depth를 함께 보면서 routing과 eviction 정책을 설계해야 합니다.

---

## 6. Distributed Training

### 예상 질문

- DDP와 FSDP의 차이는 무엇인가요?
- DeepSpeed ZeRO는 어떤 문제를 해결하나요?
- Tensor parallel과 pipeline parallel은 어떻게 다른가요?
- Activation checkpointing은 왜 사용하나요?
- 대규모 학습에서 병목은 어디서 발생하나요?

### 핵심 개념

#### Data Parallel

- 각 GPU가 같은 모델 복사본을 가지고 다른 data batch 처리
- gradient를 all-reduce
- 모델이 GPU 하나에 들어갈 때 적합

#### FSDP / ZeRO

- optimizer state, gradient, parameter를 GPU 간 shard
- 큰 모델 학습 시 메모리 절감

#### Tensor Parallel

- 하나의 layer 내부 행렬 연산을 여러 GPU로 분할
- 매우 큰 layer를 처리할 때 필요

#### Pipeline Parallel

- layer들을 여러 GPU stage로 나눠 순차 처리
- bubble을 줄이기 위해 micro-batch 사용

#### Activation Checkpointing

- forward activation을 모두 저장하지 않고 일부만 저장
- backward 때 재계산
- 메모리 절약 대신 연산량 증가

### 답변 팁

직접 대규모 학습 경험이 부족하면:

> 대규모 pre-training을 직접 운영한 경험은 제한적입니다. 다만 Kubernetes 기반 ML 플랫폼과 모델 serving infrastructure를 개발해왔고, 분산 학습의 기본 병목인 GPU memory, communication, checkpointing, scheduling 문제는 현재 보완 학습 중입니다. 실무에서는 FSDP/DeepSpeed/Megatron 기반 학습 job을 안정적으로 운영할 수 있는 platform layer를 빠르게 담당할 수 있습니다.

---

## 7. JAX / Rust / GPU / TPU

### 예상 질문

- JAX의 `jit`, `vmap`, `pmap`은 무엇인가요?
- JAX와 PyTorch의 차이는 무엇인가요?
- XLA는 어떤 역할을 하나요?
- Rust를 ML infrastructure에서 쓰는 이유는 무엇인가요?
- GPU와 TPU 실행 모델 차이를 어떻게 이해하나요?

### 핵심 개념

#### JAX

- NumPy-like API + automatic differentiation + XLA compilation
- `jit`: 함수를 XLA로 compile해 실행 최적화
- `vmap`: batch dimension 자동 vectorization
- `pmap`: 여러 device에 parallel mapping
- functional style을 선호

#### PyTorch와 차이

- PyTorch: imperative/eager execution 중심, 디버깅 친화적
- JAX: function transformation과 XLA compile 중심, TPU/대규모 수치연산에 강점

#### Rust

- memory safety
- zero-cost abstraction
- high-performance service implementation
- Python보다 latency-sensitive infra에 유리

### 답변 팁

> JAX와 Rust는 아직 실무 주력 기술은 아니지만, 제가 해온 Python model serving, Kubernetes platform, NFV high-performance system 경험과 연결해 빠르게 보완할 수 있습니다. 특히 Rust는 고성능 serving infra와 memory safety 측면에서 관심 있게 학습 중이고, JAX는 XLA 기반 compile과 TPU execution 관점에서 학습 중입니다.

---

## 8. Ad Serving ML Infrastructure

### 예상 질문

- 광고 서빙 시스템은 일반 추천 시스템과 무엇이 다른가요?
- millions of predictions per second를 처리하려면 어떤 구조가 필요할까요?
- online feature store는 왜 필요한가요?
- A/B test와 offline metric은 어떻게 연결되나요?
- ad quality를 개선하는 실험은 어떻게 설계하나요?

### 기본 구조

```text
User Request
-> Candidate Retrieval
-> Feature Fetch
-> Ranking Model
-> Auction / Budget / Policy
-> Ad Response
-> Logging
-> Training Data Pipeline
-> Model Training
-> Model Deployment
-> Monitoring / Experimentation
```

### 핵심 개념

- Latency budget
  - 광고 요청은 짧은 시간 안에 응답해야 함
- Feature freshness
  - 최신 사용자/광고/문맥 feature가 중요
- Online/offline consistency
  - 학습 때 사용한 feature와 serving 때 사용하는 feature가 일치해야 함
- Experimentation
  - CTR, CVR, revenue, user experience를 A/B test로 검증
- Model monitoring
  - prediction distribution, calibration, drift, latency, error rate 감시

### 답변 예시

Millions of predictions per second를 처리하려면 모델 자체 속도뿐 아니라 전체 serving pipeline을 최적화해야 합니다. candidate retrieval과 feature fetch를 병렬화하고, hot feature는 cache하며, ranking model은 batching이나 model optimization으로 throughput을 높여야 합니다. 또한 request path의 latency budget을 명확히 나누고, logging과 monitoring을 비동기로 분리해 user-facing latency에 영향을 주지 않게 설계해야 합니다.

---

## 9. Reliability / Monitoring / CI/CD

### 예상 질문

- 모델 배포 안정성을 어떻게 보장했나요?
- 모델 serving에서 어떤 metric을 봐야 하나요?
- 장애를 어떻게 감지하고 대응했나요?
- E2E 테스트는 어떻게 설계했나요?
- 모델 versioning과 reproducibility는 어떻게 보장하나요?

### Serving metric

- Request rate
- Error rate
- Timeout rate
- Queue wait time
- Inference latency
- P50/P95/P99 latency
- GPU utilization
- Memory usage
- Token usage
- Model version
- Output distribution

### CI/CD for ML

- Model artifact versioning
- Container image versioning
- Manifest versioning
- Canary deployment
- Shadow traffic
- Rollback
- E2E validation
- Monitoring after rollout

### 답변 예시

모델 배포 안정성은 단순히 배포가 성공했는지보다, 실제 사용자 요청 경로가 정상인지 확인해야 합니다. 저는 E2E 테스트를 통해 인증, 모델 serving, 로그 적재, 모니터링까지 전체 경로를 검증하고, 워크로드 헬스체크와 대시보드, 장애 알림을 통해 배포 이후 상태를 추적했습니다. 모델이나 매니페스트 버전이 바뀔 때는 E2E 검증과 모니터링을 통해 회귀를 빠르게 확인하는 방식으로 운영했습니다.

---

## 10. NFV 경험 연결 질문

### 예상 질문

- NFV 경험이 ML infra와 어떤 관련이 있나요?
- Huge Page나 Ring Buffer 경험이 LLM serving에 어떻게 도움이 되나요?
- Ring Buffer는 왜 고성능 패킷 처리에 사용하나요?
- Zero Copy는 무엇이고 어떤 병목을 줄이나요?
- Maglev Hash는 무엇이고 왜 사용하나요?
- 로드밸런서에서 세션 유지는 어떤 방식으로 구현하나요?

### Ring Buffer

Ring Buffer는 고정 크기 순환 큐입니다. Producer가 데이터를 쓰고 Consumer가 읽는 구조가 명확하기 때문에, 패킷 처리처럼 짧은 시간에 많은 이벤트가 들어오는 시스템에서 동적 메모리 할당을 줄이고 cache locality를 높일 수 있습니다.

면접에서는 다음 포인트를 말하면 좋습니다.

- 고정 크기 버퍼를 재사용해 allocation overhead를 줄임
- head/tail pointer 기반으로 빠르게 enqueue/dequeue 가능
- single producer/single consumer 또는 lock-free 구조로 contention을 줄일 수 있음
- queue depth를 통해 backpressure와 drop policy를 설계할 수 있음
- LLM serving의 request queue, continuous batching queue, streaming output queue와 구조적으로 연결됨

답변 예시:

> Ring Buffer는 고정된 메모리 영역을 순환하면서 재사용하는 queue 구조입니다. NFV에서는 패킷마다 allocation이 발생하면 지연 시간과 jitter가 커지기 때문에, RX/TX ring을 통해 producer/consumer 경로를 단순화하고 cache locality를 높이는 방식이 중요했습니다. 이 경험은 LLM serving에서도 request queue, batching queue, backpressure를 설계할 때 도움이 됩니다.

### Zero Copy

Zero Copy는 데이터가 처리 경로를 지나면서 불필요하게 복사되는 횟수를 줄이는 기법입니다. 네트워크 시스템에서는 kernel buffer와 user buffer 사이의 copy, packet buffer copy, serialization/deserialization 비용이 병목이 될 수 있습니다.

대표적인 관점은 다음과 같습니다.

- DMA, mmap, sendfile, splice, DPDK/user-space networking 등으로 copy 경로를 줄임
- CPU 사용량과 memory bandwidth 사용량을 줄임
- packet payload를 복사하지 않고 metadata나 pointer 중심으로 전달
- copy를 줄이면 latency뿐 아니라 tail latency와 throughput 안정성도 개선됨
- LLM serving에서는 host/device transfer, tokenizer-output buffer, KV cache, batch tensor 구성 과정의 불필요한 copy를 줄이는 문제와 연결됨

답변 예시:

> Zero Copy의 핵심은 데이터를 매 단계 복사하지 않고 같은 버퍼를 참조하거나 소유권만 넘겨 처리하는 것입니다. NFV에서는 패킷 copy가 CPU와 memory bandwidth를 많이 쓰기 때문에 처리량과 latency에 직접 영향을 줍니다. LLM serving에서도 입력 토큰, batch tensor, KV cache, streaming output을 다룰 때 불필요한 copy를 줄이는 것이 GPU utilization과 tail latency 개선에 중요합니다.

### Maglev Hash

Maglev Hash는 Google에서 소개한 consistent hashing 계열의 로드밸런싱 기법입니다. Backend별 permutation을 만들고 lookup table을 구성해, 요청 key를 O(1)에 가까운 방식으로 backend에 매핑합니다.

핵심 장점:

- backend 추가/삭제 시 전체 key mapping 변화가 작음
- 같은 flow 또는 session이 안정적으로 같은 backend로 감
- lookup table 기반이라 runtime routing 비용이 낮음
- backend 장애나 scale-out 상황에서 재분산 범위를 줄일 수 있음
- LLM serving에서는 session affinity, prefix cache locality, KV cache locality, replica routing과 연결됨

답변 예시:

> Maglev Hash는 backend 변화가 있어도 기존 flow의 mapping 변화를 최소화하면서 빠르게 backend를 선택하기 위한 로드밸런싱 기법입니다. 단순 modulo hash는 backend 수가 바뀌면 대부분의 key가 재배치되지만, Maglev 계열의 consistent hashing은 재배치 범위를 줄입니다. LLM inference에서도 같은 사용자 세션이나 prefix가 같은 replica로 가면 cache locality를 활용할 수 있어 sticky routing 설계와 연결됩니다.

### LB 세션 유지 테크닉

로드밸런서에서 세션 유지는 동일 사용자, 동일 connection, 동일 flow, 동일 request group을 가능하면 같은 backend로 보내는 기법입니다. 목적은 state 재사용, cache locality, connection 안정성입니다.

주요 방식:

- 5-tuple hash
  - source IP, source port, destination IP, destination port, protocol 기반 flow affinity

- Source IP hash
  - 구현은 단순하지만 NAT 환경에서 skew가 발생할 수 있음

- Cookie/Header/Token 기반 affinity
  - L7 로드밸런서에서 사용자 또는 세션 식별자를 기준으로 backend 선택

- Consistent Hash / Maglev Hash
  - backend 변경 시 세션 재배치를 최소화

- Stateful session table
  - flow 또는 session table을 유지해 명시적으로 backend mapping을 저장

- Connection stickiness
  - TCP/gRPC connection 단위로 같은 backend를 유지

주의할 trade-off:

- 세션 유지는 cache locality와 state reuse에 유리하지만 load imbalance를 만들 수 있음
- backend 장애 시 세션 재배치와 retry 정책이 필요함
- long-running session이 특정 replica에 몰리면 hot spot이 생김
- LLM serving에서는 KV cache locality와 prefix cache locality를 얻는 대신, replica utilization 편차를 계속 모니터링해야 함

### 답변 예시

NFV에서는 패킷을 낮은 지연 시간으로 많이 처리해야 하기 때문에 메모리 접근, queue 구조, 로드밸런싱이 성능에 직접 영향을 줍니다. LLM serving도 도메인은 다르지만 request queue, continuous batching, replica routing, KV cache, memory bandwidth가 성능을 좌우합니다. Huge Page와 Ring Buffer 경험은 메모리와 queue가 시스템 성능에 미치는 영향을 이해하는 데 도움이 되었고, Maglev Hash 기반 로드밸런서 경험은 inference replica routing이나 sticky routing 문제를 이해하는 기반이 됩니다.

세션 유지까지 함께 설명한다면, 단순히 요청을 균등 분산하는 것이 아니라 같은 세션이나 flow를 같은 backend로 보내 cache locality와 state reuse를 얻는 구조라고 설명하면 됩니다. LLM serving에서도 대화형 세션, prefix cache, KV cache를 고려하면 replica routing이 단순 round-robin보다 복잡해지기 때문에, NFV에서 다뤘던 Ring Buffer, Zero Copy, Maglev Hash, session affinity 경험을 저지연 inference serving 설계 경험으로 연결할 수 있습니다.

---

## 11. 시스템 디자인 연습 문제

### 문제 1. 대규모 광고 예측 serving 시스템을 설계해보세요.

포함할 것:

- Request ingress
- Feature fetch
- Model inference
- Caching
- Batching
- Logging
- Monitoring
- A/B test
- Model rollout

답변 구조:

```text
1. 요구사항 확인
2. latency budget 설정
3. online serving path 설계
4. offline training pipeline 설계
5. model registry/deployment 설계
6. monitoring/experiment 설계
7. failure mode와 scale-out 전략
```

### 문제 2. LLM inference platform을 설계해보세요.

포함할 것:

- API gateway
- Auth/RBAC
- Request queue
- Scheduler
- Continuous batching
- Model runtime
- KV cache
- Prefix cache
- Cache-aware routing
- LMCache 또는 KV cache offloading layer
- Autoscaling
- Token usage billing
- Monitoring

추가로 설명하면 좋은 포인트:

- Prefill과 decode를 분리해 latency budget을 설명
- SGLang/vLLM 같은 engine이 request scheduler와 KV cache를 어떻게 다루는지 설명
- 동일 system prompt, RAG context, multi-turn conversation에서 prefix cache hit rate를 높이는 방법 설명
- LMCache 같은 KV cache layer를 둘 경우 CPU memory, local disk, remote backend offloading의 장단점 설명
- Cache locality와 load balancing 사이의 trade-off 설명

### 문제 3. Kubernetes Operator 기반 ML 플랫폼을 설계해보세요.

포함할 것:

- CRD
- Controller
- Workspace/Project
- RBAC
- Serving workload
- Monitoring resource
- Status reconciliation
- E2E validation

---

## 12. 행동 면접 질문

### 예상 질문

- 가장 어려웠던 장애는 무엇이었나요?
- 팀 간 의견 충돌을 어떻게 해결했나요?
- 모르는 기술을 빠르게 배워야 했던 경험은?
- 운영 중 장애를 줄이기 위해 무엇을 했나요?
- 기술 부채를 줄인 경험은?
- 실패한 프로젝트나 아쉬운 경험은?

### 답변 프레임

```text
Situation: 어떤 상황이었나
Task: 내가 맡은 문제는 무엇이었나
Action: 어떤 판단과 행동을 했나
Result: 결과가 어땠나
Learning: 무엇을 배웠나
```

### 추천 사례

- E2E 테스트와 장애 모니터링 시스템 구축
- Istio/Kubeflow 버전 업그레이드
- 인증/인가 구조화
- 큐 기반 비동기 인퍼런스 개발
- NFV 고성능 로드밸런서 개발

---

## 13. 반드시 준비할 짧은 답변

### Q. CUDA/Triton 경험이 부족한데 괜찮나요?

> 직접적인 CUDA/Triton kernel 최적화 경험은 제한적입니다. 대신 모델 serving runtime, continuous batching, queueing, monitoring, Kubernetes 기반 운영 경험이 강점입니다. GPU kernel 내부 최적화는 보완 중이며, Triton으로 간단한 kernel을 구현하고 vLLM/SGLang internals를 학습하면서 serving system 관점의 강점과 연결하고 있습니다.

### Q. LLM 학습 경험이 부족하지 않나요?

> 대규모 pre-training이나 RLHF를 직접 수행한 경험은 제한적입니다. 다만 모델이 실제 서비스에서 안정적으로 실행되기 위해 필요한 MLOps platform, model serving runtime, E2E testing, usage tracking, monitoring, billing을 개발해왔습니다. 이 포지션에서 infra와 systems 역할이라면 빠르게 기여할 수 있습니다.

### Q. JAX/Rust 경험은 있나요?

> 현재 주력 기술은 Python, Kubernetes, MLOps platform입니다. JAX와 Rust는 실무 주력 경험은 제한적이지만, JAX의 XLA compile, `jit`, `vmap`, `pmap` 개념과 Rust의 memory safety, high-performance infrastructure 장점은 학습 중입니다. NFV 고성능 시스템 경험이 있어 low-level performance 관점은 빠르게 연결할 수 있습니다.

---

## 14. 2주 준비 계획

### Day 1-2. 이력 기반 답변 정리

- 자기소개 1분, 3분 버전 준비
- MLOps 플랫폼 아키텍처 설명 준비
- NFV와 LLM serving 연결 답변 준비

### Day 3-5. LLM inference

- KV cache
- PagedAttention
- Continuous batching
- Speculative decoding
- vLLM architecture
- SGLang prefix caching / RadixAttention
- LMCache KV cache offloading / reuse
- Cache-aware routing과 session affinity

### Day 6-7. Distributed training

- DDP
- FSDP
- DeepSpeed ZeRO
- Tensor parallel
- Pipeline parallel

### Day 8-9. Ad serving / ML infra

- ad serving pipeline
- feature store
- online/offline consistency
- A/B testing
- model monitoring

### Day 10-11. JAX / Rust / GPU basics

- JAX `jit`, `vmap`, `pmap`
- XLA
- Rust ownership/borrowing
- CUDA/Triton basic concepts

### Day 12-14. Mock interview

- 시스템 디자인 3개 연습
- 행동 질문 5개 연습
- 약점 질문 답변 연습

---

## 15. 가장 중요한 한 문장

> 제 강점은 LLM 모델 자체를 연구하는 것보다, 대규모 모델이 실제 서비스에서 안정적으로 실행되도록 하는 ML infrastructure와 serving system을 설계·운영하는 데 있습니다. Kubernetes 기반 MLOps 플랫폼, Python 비동기 모델 서버, continuous batching, 로그·토큰 사용량·과금, E2E 테스트, NFV 기반 고성능 시스템 경험을 바탕으로 대규모 ML serving 시스템의 reliability, scalability, performance 문제를 해결할 수 있습니다.

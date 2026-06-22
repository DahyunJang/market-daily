# 이력서 초안

## Experience

### MLOps / Machine Learning Infrastructure Engineer

**[회사명]** | **[시작일] - 현재**

Kubernetes 기반 MLOps 인프라를 개발·운영하며 모델 배포, 인퍼런스, 모니터링, 과금, 플랫폼 안정성 개선을 담당했습니다. Kubernetes Operator, 워크스페이스/프로젝트 리소스 모델, 인증/인가, 비동기 인퍼런스, 관측성, E2E 테스트, 클러스터 매니페스트 관리 등 control plane과 serving runtime 양쪽을 모두 다뤘습니다.

- Kubernetes Operator 기반 MLOps 플랫폼을 설계·개발하고, 워크스페이스/프로젝트 리소스 모델과 프로젝트 단위 격리 구조를 구현했습니다.
- 사용자별 Role/RBAC, APIKey, ServiceAccount, 프로젝트별 접근 제어를 활용한 인증/인가 흐름을 구현했습니다.
- 모델 서빙 워크로드를 위한 큐 기반 비동기 인퍼런스 및 지연 인퍼런스 기능을 개발했습니다.
- Python 기반 비동기 모델 서버와 continuous batching 기반 서빙 런타임을 개발해 추론 처리량과 자원 활용도를 개선했습니다.
- 인퍼런스 로그 적재, 토큰 사용량 집계, 사용량 기반 과금 시스템을 개발했습니다.
- 프로젝트별 워크로드 헬스체크, 모니터링 파이프라인, 대시보드, 장애 알림 시스템을 구축했습니다.
- 플랫폼 릴리즈 안정성 검증을 위한 사내 E2E 테스트 및 장애 모니터링 시스템을 개발했습니다.
- Istio와 Kubeflow 매니페스트를 설치·관리하고, 클러스터별 버전 업그레이드를 수행했습니다.
- 모델 서버 패키징 및 배포 구조를 설계하고, 모델 패키지 난독화·보호 기능을 구현했습니다.
- 데이터 사이언티스트, 플랫폼 엔지니어, PM, 소프트웨어 엔지니어와 협업해 end-to-end ML 플랫폼 기능을 제공했습니다.
- 플랫폼 아키텍처, 운영 프로세스, best practice를 문서화해 유지보수성과 지식 공유를 개선했습니다.

**아키텍처 요약**

사용자, SDK, CLI 요청은 Istio/API Gateway를 통해 유입되고, 인증/인가 계층을 거쳐 MLOps API와 Kubernetes Operator로 전달됩니다. Operator는 워크스페이스/프로젝트 리소스를 reconcile하며 모델 서빙 워크로드, RBAC, ServiceAccount, 모니터링 리소스와 관련 런타임 의존성을 생성합니다. 인퍼런스 로그와 토큰 사용량은 모니터링 및 과금 시스템으로 적재됩니다.

**포지션 연관성**

- 대규모 ML 인프라, 모델 배포, 인퍼런스 모니터링, CI/CD식 플랫폼 검증, reliability engineering과 직접적으로 연결됩니다.
- 큐잉, batching, 로그 적재, 사용량 집계, 워크로드 헬스체크 경험은 고처리량 ML serving 및 ad prediction system과 연결됩니다.

---

### Model Serving Runtime Engineer

**[회사명]** | **[시작일] - [종료일]**

Python 기반 머신러닝 모델을 위한 모델 서빙 런타임과 패키징 시스템을 개발했습니다. 비동기 요청 처리, batching, 모델 패키징, 런타임 안정성, 운영 가시성 개선에 집중했습니다.

- Python 기반 비동기 모델 서버를 개발했습니다.
- timeout과 batch size 정책에 따라 요청을 큐잉하고 batch 단위로 추론을 수행하는 continuous batching 서버를 개발했습니다.
- 모델 서빙 경로에서 request queueing, batching, response mapping, logging, usage tracking을 구현했습니다.
- 프로덕션 서빙 환경을 위한 모델 서버 패키징 및 배포 workflow를 설계했습니다.
- 모델 패키지 난독화 및 보호 기능을 구현했습니다.
- 요청 처리, scheduling, 모델 실행, 운영 로그를 분리해 서빙 런타임의 안정성과 유지보수성을 개선했습니다.

**포지션 연관성**

- 고처리량 inference serving, batching, 비동기 실행, runtime optimization과 직접적으로 연결됩니다.
- vLLM, SGLang, TensorRT-LLM, Ray 기반 serving 시스템의 scheduler, KV cache, prefix caching을 이해하고 활용하기 위한 실무 기반 경험입니다.

---

### NFV / High-Performance Systems Engineer

**[회사명]** | **[시작일] - [종료일]**

NFV 환경에서 고성능 네트워크 컴포넌트를 개발했습니다. 메모리 접근 패턴, 큐 구조, 로드밸런싱 알고리즘이 성능에 직접적인 영향을 주는 저지연·고처리량 데이터 플레인 시스템을 다뤘습니다.

- Huge Page 기반 고성능 패킷 처리 구조를 개발했습니다.
- Ring Buffer 기반 데이터 플레인 처리 구조를 구현했습니다.
- Zero Copy 기반 패킷 처리 경로 최적화 관점을 다뤘습니다.
- Maglev Hash 기반 고속 로드밸런서를 개발했습니다.
- 5-tuple/session key 기반 backend affinity와 세션 일관성 유지 로직을 다뤘습니다.
- L2 기반 소프트웨어 스위치 라우팅 룰을 개발했습니다.
- NFV 환경에서 트래픽 분산, 세션 일관성, 처리량 개선을 위한 데이터 플레인 로직을 개발했습니다.

**포지션 연관성**

- 저지연·고처리량 인프라에 대한 시스템 레벨 경험입니다.
- ML serving 시스템의 request routing, batching, load balancing, memory efficiency, throughput/latency trade-off 최적화와 연결됩니다.

---

### Data Platform Engineer

**[회사명]** | **[시작일] - [종료일]**

데이터 플랫폼의 사용자 관리, 데이터 관리, 워크플로우 실행 기능 개발에 참여했습니다.

- 데이터 플랫폼 사용자 관리 기능을 개발했습니다.
- 데이터 관리 기능 개발에 참여했습니다.
- 데이터 처리 및 데이터 관리 워크플로우 실행 엔진 컴포넌트를 개발했습니다.
- 워크플로우 실행 상태 추적, 실패 처리, 재시도 등 운영 기능을 다뤘습니다.

---

## Education

### [학위], [전공]

**[학교명]** | **[기간]**

- 전공: [AI / 컴퓨터공학 / 전기전자 / 관련 전공]
- 관련 과목 또는 연구: [분산 시스템, 머신러닝 시스템, 딥러닝, 운영체제, 컴퓨터 네트워크, GPU Computing 등]
- 논문 또는 연구 주제: [선택]

### 추가 학습 / 준비 중인 영역

- Continuous batching, KV cache, PagedAttention, prefix caching, speculative decoding 등 최신 LLM inference system 학습
- SGLang RadixAttention, LMCache 기반 KV cache reuse/offloading, cache-aware routing 심화 학습
- vLLM, SGLang, TensorRT-LLM, Ray 기반 serving system 심화 학습 및 실습 준비
- DDP, FSDP, DeepSpeed ZeRO, tensor parallelism, pipeline parallelism, activation checkpointing, mixed precision 등 분산 학습 개념 보강
- GPU memory bandwidth, kernel launch overhead, CUDA stream, Triton kernel 기초 등 GPU 성능 분석 관련 지식 보강

---

## Skills

### Machine Learning Infrastructure

- MLOps platform architecture
- 모델 배포 및 모니터링
- 모델 서빙 런타임 개발
- 비동기 인퍼런스
- Continuous batching
- KV cache / prefix caching 이해
- SGLang / LMCache 기반 LLM serving system 학습
- Cache-aware routing 설계 관점
- 인퍼런스 로그 적재
- 토큰 사용량 집계
- 사용량 기반 과금
- 모델 패키징 및 배포
- 모델 패키지 난독화
- ML 플랫폼 E2E 테스트

### Kubernetes / Platform Engineering

- Kubernetes Operator
- CRD / Controller / Webhook
- Workspace / Project 리소스 모델링
- RBAC / Role / RoleBinding
- ServiceAccount / APIKey 기반 인증·인가
- Istio ingress, routing, authorization policy
- Kubeflow 설치 및 운영
- Kustomize 및 매니페스트 관리
- 클러스터 업그레이드 및 릴리즈 검증
- 워크로드 헬스체크 및 모니터링

### Backend / Runtime

- Python
- Python 비동기 서버 개발
- 큐 기반 요청 처리
- Batch scheduling
- 워크플로우 실행 엔진
- API 및 서비스 연동
- Linux 개발 환경

### Observability / Reliability

- 모니터링 및 대시보드 시스템
- 장애 감지 및 알림
- E2E 테스트 결과 모니터링
- 인퍼런스 로그 파이프라인
- 워크로드 헬스체크
- 운영 문서화
- 분산 ML 시스템 reliability 개선

### High-Performance Systems

- NFV 데이터 플레인 개발
- Huge Page 기반 메모리 최적화
- Ring Buffer 기반 패킷 처리
- Zero Copy 기반 데이터 이동 최소화
- Maglev Hash 기반 로드밸런싱
- Session affinity / cache locality
- L2 소프트웨어 스위치 라우팅 룰
- 저지연·고처리량 시스템 설계
- 요청 라우팅 및 로드밸런싱 개념

### 보완 중인 영역

- JAX 및 XLA 기반 모델 실행
- 고성능 ML 인프라를 위한 Rust
- CUDA / Triton / CUTLASS 커널 레벨 최적화
- TPU execution model
- Megatron, DeepSpeed, FSDP 기반 대규모 분산 학습
- RLHF / RLAIF 학습 인프라
- 광고 서빙 도메인의 ranking, auction, feature retrieval, online experimentation system

## Target Position Summary

이 경력은 **Machine Learning Infrastructure / MLOps Platform Engineering** 포지션에 가장 잘 맞습니다. 강점은 Kubernetes 기반 플랫폼 개발, 모델 서빙 런타임, 비동기 인퍼런스, 플랫폼 안정성, 모니터링, 사용량 집계, 고성능 시스템 기반 경험입니다. 모델 연구만 수행하는 역할보다는 end-to-end ML 시스템을 구축하고 운영하는 역할에 더 적합합니다.

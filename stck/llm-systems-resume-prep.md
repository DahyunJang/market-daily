# LLM Systems / MLOps Platform Engineer 이력서 보강 준비

이 문서는 제출용 이력서에 넣기 전 검토할 문장, 면접에서 강조할 포인트, 보강 학습 항목, 포트폴리오 추가 프로젝트 아이디어를 따로 모은 준비용 문서입니다.

제출용 본문은 [llm-systems-resume-submission.md](/Users/user/code/prop/stck/llm-systems-resume-submission.md)를 기준으로 관리합니다.

## 공고 맞춤 자기소개 문장

대규모 LLM 학습/추론 시스템은 모델 알고리즘뿐 아니라 GPU 자원 스케줄링, 요청 큐잉, batching, 인증/인가, 관측성, 장애 대응, 과금까지 하나의 시스템으로 동작해야 한다고 생각합니다. 저는 Kubernetes 기반 MLOps 플랫폼과 비동기 모델 서빙 런타임을 개발하며, 모델이 실제 사용자 요청을 안정적으로 처리하기 위해 필요한 control plane과 serving runtime을 함께 다뤄왔습니다.

특히 continuous batching 기반 서빙 구조, 비동기 요청 처리의 Executor/healthcheck 연동, 프로젝트별 리소스 격리, 토큰 사용량 집계, E2E 테스트, 장애 모니터링 시스템을 다룬 경험은 LLM inference engine과 대규모 분산 추론 인프라를 최적화하는 역할과 연결됩니다.

또한 NFV 환경에서 DPDK, huge page, lock-free ring/hash, RSS, connection tracking, Maglev consistent hash 기반 SW L4LB를 개발한 경험을 통해 저지연·고처리량 시스템의 병목을 시스템 관점에서 분석하는 기반을 쌓았습니다. 이 경험을 바탕으로 LLM serving의 batching, routing, memory efficiency, throughput/latency trade-off 문제를 더 깊게 이해하고 개선할 수 있습니다.

## 이력서용 압축 Bullet

- Kubernetes Operator 기반 MLOps 플랫폼에서 Workspace/Project/Zone 리소스 모델, 사용자별 RBAC, 인증/인가, APIKey 기반 접근 제어를 설계·구현했습니다.
- 비동기 추론 요청 처리 구조에서 Executor 연동, 모델 서버 healthcheck, 요청 상태·결과 처리 일부를 담당했고, Python 기반 모델 서버와 continuous batching 기반 서빙 서버 개발에 참여했습니다.
- TensorFlow 기반 OCR/Vision 모델 관리, 학습, 배치/온라인 추론 서비스를 개발하고 모델 메타데이터, 스토리지, 사용자 스크립트 실행, CSV/TFRecord 파싱 경로를 구현했습니다.
- 인퍼런스 로그 적재, 토큰 사용량 집계, 프로젝트별 워크로드 헬스체크, 모니터링, 대시보드, 과금 시스템을 개발했습니다.
- Istio/Kubeflow 설치, 매니페스트 관리, 버전 업그레이드, Chainsaw/Argo Workflows 기반 사내 E2E 테스트 및 장애 모니터링 시스템을 구축했습니다.
- 모델 서버 패키징, 배포 구조 설계, 모델 패키지 난독화 기능을 개발했습니다.
- NFV 환경에서 DPDK, huge page, lock-free ring/hash, RSS, connection tracking, Maglev consistent hash 기반 SW L4LB를 개발하며 저지연·고처리량 시스템 설계 경험을 쌓았습니다.
- 데이터 플랫폼에서 사용자 관리, 데이터 관리, 워크플로우 실행 엔진 개발에 참여했습니다.

## 면접에서 강조할 포인트

### 강하게 가져갈 포인트

- LLM 자체 연구보다 LLM serving system과 MLOps platform에 강점이 있음
- continuous batching, Executor/healthcheck 연동, monitoring, token usage, billing까지 실제 추론 서비스 운영에 필요한 주변 시스템을 다뤄봄
- Kubernetes Operator, Istio, Kubeflow를 기반으로 대규모 ML 플랫폼 control plane을 개발해봄
- NFV 경험을 통해 고성능 시스템의 memory, queue, load balancing 관점을 가지고 있음

### 조심해서 말할 포인트

- LLM pre-training이나 RLHF/RLAIF 직접 수행 경험이 없다면 과장하지 않기
- CUDA/Triton/CUTLASS kernel 최적화 경험이 없다면 "현재 보완 중"으로 말하기
- 데이터 플랫폼과 SDN은 오래된 경력이므로 깊은 구현 detail보다 시스템 기반 경험으로 연결하기

## 준비하면 좋은 항목

### 1. vLLM / SGLang / TensorRT-LLM 이해

- Continuous batching
- PagedAttention
- KV cache
- Prefix caching
- SGLang RadixAttention
- LMCache KV cache reuse/offloading
- Cache-aware routing
- Speculative decoding
- Tensor parallel / pipeline parallel

### 2. 분산 학습 기본기

- DDP
- FSDP
- DeepSpeed ZeRO
- Megatron tensor parallel / pipeline parallel
- activation checkpointing
- mixed precision

### 3. GPU 성능 분석 기본기

- GPU memory bandwidth vs compute bound
- kernel launch overhead
- CUDA stream
- HBM, shared memory, register 개념
- Triton으로 간단한 kernel 작성 실습

### 4. 포트폴리오 추천

추천 프로젝트:

> vLLM 스타일 continuous batching mini-server 구현 및 성능 분석

구성:

- FastAPI 또는 aiohttp 기반 async server
- asyncio queue 기반 request scheduler
- timeout / max batch size 기반 batching
- 작은 PyTorch 모델 또는 dummy model
- latency, throughput, batch size별 성능 측정
- CSV/plot 기반 결과 정리
- README에 queueing, batching, latency/throughput trade-off 설명

이 프로젝트는 현재 경력과 공고 요구사항을 가장 잘 이어줍니다. 이미 경험한 Python 비동기 모델 서버와 continuous batching을 LLM inference 문맥으로 다시 정리할 수 있고, vLLM/SGLang 같은 추론 엔진 이해도로 확장하기 좋습니다.

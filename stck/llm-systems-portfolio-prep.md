# LLM Systems / MLOps Platform Portfolio 보강 준비

이 문서는 제출용 포트폴리오에 넣기 전 준비할 학습 항목, 면접 답변 방향, 추가 포트폴리오 프로젝트 아이디어를 따로 모은 문서입니다.

제출용 포트폴리오는 [llm-systems-portfolio.md](/Users/user/code/prop/stck/llm-systems-portfolio.md)를 기준으로 관리합니다.

## To Prepare More

- PyTorch distributed training
- FSDP / DeepSpeed / Megatron
- vLLM / SGLang internals
- PagedAttention / KV cache / prefix caching
- LMCache / KV cache offloading
- Cache-aware routing
- CUDA / Triton kernel basics
- RLHF / RLAIF pipeline

## 면접 대비 설명 시나리오

### 1. "LLM 직접 학습 경험이 많지는 않은데 왜 이 포지션에 맞는가?"

답변 방향:

> 제 강점은 LLM 모델 자체 연구보다는 LLM이 실제 서비스로 동작하기 위한 serving system과 platform layer에 있습니다. TensorFlow 기반 OCR/Vision 모델 관리·학습·배치/온라인 추론 서비스, Kubernetes 기반 MLOps 플랫폼, Python 비동기 모델 서버, continuous batching 기반 서빙 구조, Executor/healthcheck 연동, 토큰 사용량 집계, 모니터링·과금·E2E 테스트를 다뤘습니다. LLM 시스템은 모델 아키텍처뿐 아니라 요청 스케줄링, GPU 활용률, 장애 감지, 사용자별 격리, 비용 추적이 함께 동작해야 하므로, 제 경험은 대규모 LLM 추론 인프라 최적화와 잘 맞습니다.

### 2. "NFV 경험이 LLM과 어떤 관련이 있는가?"

답변 방향:

> NFV에서는 DPDK 기반 SW L4LB를 개발하며 kernel bypass, polling, huge page, lock-free ring/hash, RSS, connection tracking, Maglev consistent hash 같은 저지연·고처리량 시스템의 병목을 다뤘습니다. LLM serving도 request queue, continuous batching, replica routing, prefix/KV cache locality, memory bandwidth가 성능을 좌우합니다. 도메인은 다르지만, queueing, load balancing, cache-aware routing, memory efficiency, latency/throughput trade-off를 시스템 관점에서 보는 경험은 LLM inference 최적화에도 직접적으로 도움이 됩니다.

### 3. "가장 대표적인 프로젝트는 무엇인가?"

답변 방향:

> Kubernetes Operator 기반 MLOps 플랫폼입니다. 워크스페이스/프로젝트 리소스 모델, 사용자별 RBAC, 인증/인가, 비동기 추론 요청 처리의 일부 연동, 인퍼런스 로그와 토큰 사용량 집계, 과금, 모니터링, E2E 테스트를 연결했습니다. 단일 기능이 아니라 모델이 실제 사용자 요청을 받아 안전하게 실행되고, 운영자가 상태와 비용을 추적할 수 있는 전체 플랫폼 경로를 다룬 경험입니다.

### 4. "보완해야 할 부분은 무엇인가?"

답변 방향:

> CUDA/Triton 수준의 GPU kernel 최적화와 LLM pre-training/RLHF 직접 수행 경험은 더 보완해야 합니다. 대신 serving runtime, continuous batching, Kubernetes 기반 운영, 모니터링과 과금, E2E 검증 경험이 강점입니다. 현재는 vLLM/SGLang internals, PagedAttention, KV cache, prefix caching, LMCache 기반 KV cache reuse/offloading, FSDP/DeepSpeed 같은 분산 학습·추론 기술을 중심으로 보완하고 있습니다.

## 포트폴리오 보완 프로젝트 제안

### vLLM 스타일 Continuous Batching Mini Server

목표:

- 현재 경력의 Python 비동기 모델 서버와 continuous batching 경험을 LLM inference 포트폴리오로 구체화

구성:

- FastAPI 또는 aiohttp 기반 async server
- asyncio queue 기반 request scheduler
- timeout / max batch size 기반 continuous batching
- 작은 Hugging Face 모델 또는 dummy PyTorch model
- latency, throughput, queue wait time, batch size별 성능 측정
- 간단한 dashboard 또는 CSV/plot 결과
- README에 설계 설명

측정 항목:

- 평균 latency
- p95 latency
- throughput
- average batch size
- queue wait time
- model execution time

README에 포함할 내용:

- 왜 LLM serving에 continuous batching이 필요한가
- timeout과 max batch size가 latency/throughput에 미치는 영향
- request scheduler 구조
- SGLang prefix caching과 어떤 문제의식이 이어지는지
- LMCache 같은 KV cache offloading layer를 붙이면 무엇이 달라지는지
- session affinity와 cache-aware routing을 어떻게 설계할 수 있는지
- 향후 vLLM/SGLang과 비교할 지점

이 프로젝트가 있으면 공고의 다음 항목과 직접 연결됩니다.

- LLM 추론 개발 경험
- Python / PyTorch / Linux 환경 능숙
- 비동기·이벤트 기반 분산 시스템 설계 경험
- 대규모 분산 환경에서 성능 병목 진단
- vLLM/SGLang/TensorRT 등 추론 엔진 심화 활용 준비

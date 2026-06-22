# Resume Draft

## Experience

### MLOps / Machine Learning Infrastructure Engineer

**[Company Name]** | **[Start Date] - Present**

Developed and operated Kubernetes-based MLOps infrastructure for model deployment, inference, monitoring, billing, and platform reliability. Worked across the control plane and serving runtime layers, including Kubernetes Operators, workspace/project resource models, authentication and authorization, asynchronous inference, observability, E2E testing, and cluster manifest management.

- Designed and developed a Kubernetes Operator-based MLOps platform with workspace/project resource models, project-level isolation, and user-specific role management.
- Implemented authentication and authorization flows using RBAC, APIKey, ServiceAccount, and project-level access control.
- Built queue-based asynchronous inference and delayed inference workflows for model serving workloads.
- Developed Python-based asynchronous model servers and continuous batching serving runtimes to improve inference throughput and resource utilization.
- Implemented inference log ingestion, token usage tracking, and usage-based billing systems.
- Built project-level workload health checks, monitoring pipelines, dashboards, and alerting systems.
- Developed internal E2E testing and failure monitoring systems to validate MLOps platform reliability across releases.
- Installed, managed, and upgraded Istio and Kubeflow manifests across Kubernetes clusters.
- Designed model server packaging and deployment structures, including model package obfuscation and protection mechanisms.
- Collaborated with data scientists, platform engineers, product managers, and software engineers to deliver end-to-end ML platform capabilities.
- Documented platform architecture, operational processes, and best practices for maintainability and knowledge sharing.

**Relevant architecture**

User / SDK / CLI requests entered through Istio/API Gateway, passed through authentication and authorization layers, and were routed to MLOps APIs and Kubernetes Operators. The Operator reconciled workspace/project resources and provisioned serving workloads, RBAC, ServiceAccounts, monitoring resources, and related runtime dependencies. Inference logs and token usage were collected into downstream monitoring and billing systems.

**Position relevance**

- Directly relevant to large-scale ML infrastructure, model deployment, inference monitoring, CI/CD-style platform validation, and reliability engineering.
- Experience with queueing, batching, logging, usage accounting, and workload health monitoring maps closely to high-throughput ML serving and ad prediction systems.

---

### Model Serving Runtime Engineer

**[Company Name]** | **[Start Date] - [End Date]**

Developed model serving runtimes and packaging systems for Python-based machine learning models. Focused on asynchronous request processing, batching, model packaging, runtime stability, and operational visibility.

- Developed Python-based asynchronous model servers for inference workloads.
- Built continuous batching servers that queue requests and execute model inference in batches based on timeout and batch-size policies.
- Implemented request queueing, batching, response mapping, logging, and usage tracking in the model serving path.
- Designed model server packaging and deployment workflows for production serving environments.
- Implemented model package obfuscation and protection mechanisms.
- Improved serving runtime reliability by separating request handling, scheduling, model execution, and operational logging concerns.

**Position relevance**

- Provides direct experience with high-throughput inference serving, batching, asynchronous execution, and runtime optimization.
- Forms a practical foundation for understanding schedulers, KV cache, and prefix caching in vLLM, SGLang, TensorRT-LLM, Ray-based serving, or other modern inference engines.

---

### NFV / High-Performance Systems Engineer

**[Company Name]** | **[Start Date] - [End Date]**

Developed high-performance networking components in an NFV environment. Worked on low-latency, high-throughput data plane systems where memory access patterns, queue design, and load balancing directly affected system performance.

- Developed high-performance packet processing structures using Huge Pages.
- Implemented Ring Buffer-based data plane processing.
- Worked with zero-copy-oriented packet processing paths and data movement minimization.
- Developed a high-speed load balancer based on Maglev Hash.
- Worked on backend affinity and session consistency using flow/session keys.
- Developed L2-based software switch routing rules.
- Worked on traffic distribution, session consistency, and throughput improvement in NFV environments.

**Position relevance**

- Provides systems-level experience with low-latency and high-throughput infrastructure.
- Relevant to ML serving systems that require request routing, batching, load balancing, memory efficiency, and throughput/latency trade-off optimization.

---

### Data Platform Engineer

**[Company Name]** | **[Start Date] - [End Date]**

Participated in the development of data platform features, including user management, data management, and workflow execution capabilities.

- Developed user management features for a data platform.
- Participated in data management feature development.
- Developed workflow execution engine components for data processing and data management.
- Worked on workflow execution status tracking, failure handling, and retry-related operational features.

---

## Education

### [Degree], [Major]

**[University Name]** | **[Year - Year]**

- Major: [AI / Computer Science / Electrical and Computer Engineering / Related Major]
- Relevant coursework or research: [Distributed Systems, Machine Learning Systems, Deep Learning, Operating Systems, Computer Networks, GPU Computing, etc.]
- Thesis or research topic: [Optional]

### Additional Learning / Preparation

- Studying modern LLM inference systems including continuous batching, KV cache, PagedAttention, prefix caching, and speculative decoding.
- Studying SGLang RadixAttention, LMCache-based KV cache reuse/offloading, and cache-aware routing.
- Preparing deeper hands-on experience with vLLM, SGLang, TensorRT-LLM, and Ray-based serving systems.
- Strengthening knowledge of distributed training concepts such as DDP, FSDP, DeepSpeed ZeRO, tensor parallelism, pipeline parallelism, activation checkpointing, and mixed precision.
- Building familiarity with GPU performance topics including memory bandwidth, kernel launch overhead, CUDA streams, and Triton kernel basics.

---

## Skills

### Machine Learning Infrastructure

- MLOps platform architecture
- Model deployment and monitoring
- Model serving runtime development
- Asynchronous inference
- Continuous batching
- KV cache / prefix caching concepts
- SGLang / LMCache-based LLM serving concepts in progress
- Cache-aware routing concepts
- Inference logging
- Token usage tracking
- Usage-based billing
- Model packaging and deployment
- Model package obfuscation
- E2E testing for ML platforms

### Kubernetes / Platform Engineering

- Kubernetes Operator
- CRD / Controller / Webhook
- Workspace / Project resource modeling
- RBAC / Role / RoleBinding
- ServiceAccount / APIKey-based authorization
- Istio ingress, routing, and authorization policy
- Kubeflow installation and operations
- Kustomize and manifest management
- Cluster upgrade and release validation
- Workload health checks and monitoring

### Backend / Runtime

- Python
- Python async server development
- Queue-based request processing
- Batch scheduling
- Workflow execution engine
- API and service integration
- Linux development environment

### Observability / Reliability

- Monitoring and dashboard systems
- Failure detection and alerting
- E2E test result monitoring
- Inference log pipelines
- Workload health checks
- Operational documentation
- Reliability improvement for distributed ML systems

### High-Performance Systems

- NFV data plane development
- Huge Page-based memory optimization
- Ring Buffer-based packet processing
- Zero-copy data movement minimization
- Maglev Hash-based load balancing
- Session affinity / cache locality
- L2 software switch routing rules
- Low-latency and high-throughput system design
- Request routing and load balancing concepts

### Areas to Strengthen

- JAX and XLA-based model execution
- Rust for high-performance ML infrastructure
- CUDA / Triton / CUTLASS kernel-level optimization
- TPU execution model
- Large-scale distributed training with Megatron, DeepSpeed, or FSDP
- RLHF / RLAIF training infrastructure
- Ad serving-specific ranking, auction, feature retrieval, and online experimentation systems

## Target Position Summary

This background is best positioned as **Machine Learning Infrastructure / MLOps Platform Engineering** with strengths in Kubernetes-based platform development, model serving runtime, asynchronous inference, platform reliability, monitoring, usage accounting, and high-performance systems foundations. The strongest fit is with roles that need engineers who can build and operate end-to-end ML systems rather than focus only on model research.

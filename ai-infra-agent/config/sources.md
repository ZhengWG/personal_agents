# daily-ai-infra — 拓源注册表（agent 的长期记忆，自生长）

> **和 `repos.json` 的分工**：
> - `repos.json` 供 `agent.py fetch` 读取。`tracked` 配置要抓的 PR / Release，`discovery.hf_authors` 配置模型权重来源。
> - `sources.md`（本文件）= **人类可读**，记「方向」和「术语」。`discover.py` 读这里的
>   「已知术语」判断什么算新；Claude 每天把新发现 append 到「候选观察」。
>
> 候选观察里的仓**连续几天出料** → 提升：加进 `repos.json` 的 `tracked`，并把本文件对应行
> 移到「已提升 / 已淘汰」留痕。长期无料 → 直接删。
>
> **只存源与术语，不存任何凭据。**

## 核心盘（稳定监控）

本节只是给人看的摘要，**改动请改 `repos.json`**，不要只改这里。

### GitHub（PR + Release）
推理引擎：`sgl-project/sglang` · `vllm-project/vllm` · `NVIDIA/TensorRT-LLM` ·
`InternLM/lmdeploy` · `ai-dynamo/dynamo` · `llm-d/llm-d` ·
`huggingface/text-generation-inference` · `ggml-org/llama.cpp` · `deepseek-ai/DeepInfer`
Omni / 多模态：`vllm-project/vllm-omni` · `sgl-project/sglang-omni`
Kernel / 编译：`flashinfer-ai/flashinfer` · `tile-ai/tilelang` · `tile-ai/TileRT` ·
`deepseek-ai/DeepGEMM` · `deepseek-ai/TileKernels`
KV / 通信 / 并行：`kvcache-ai/Mooncake` · `deepseek-ai/DeepEP` · `deepseek-ai/DualPipe` ·
`deepseek-ai/3FS` · `deepseek-ai/DeepEP-Ascend` · `deepseek-ai/DeepGEMM-Ascend`
投机解码 / MLA：`deepseek-ai/DeepSpec` · `deepseek-ai/FlashMLA` · `lightseekorg/tokenspeed`
生态：`huggingface/transformers`
端侧单模型引擎：`Niko1221/Strata`（releases-only）
大模型 RL / 后训练：`verl-project/verl` · `THUDM/slime` · `radixark/miles` ·
`areal-project/AReaL` · `OpenRLHF/OpenRLHF` · `huggingface/trl`

### 其他源（见 `agent.py fetch`）
arXiv（cs.LG/DC/AR/PF/CL/OS，推理和大模型 RL / 后训练预筛）· Hugging Face Daily Papers ·
Hugging Face 官方模型权重发布（组织见 `repos.json` 的 `discovery.hf_authors`）·
Hacker News（Algolia）· Reddit r/LocalLLaMA · 11 个博客 RSS ·
LMSYS/SGLang blog（无 RSS，解析其 Next.js 内嵌 JSON —— 见 `pipeline/fetch.py:fetch_lmsys`）

### 自动发现机制（`agent.py fetch` 里的 `discovery` 配置）
- `orgs`: `deepseek-ai` — 该组织新出的 infra 仓（star ≥100、近 180 天有 push）自动进 tracked
- `awesome_lists`: `xlite-dev/Awesome-LLM-Inference` — 策展白名单，命中的仓晋升更快
- 提及计数：一轮内被提 ≥4 次 或 连续 3 轮出现 → 自动晋升 tracked

## 候选观察（拓源发现的暂存区，待提升或淘汰）

- NInfer-all（`iamwavecut/ninfer-all`）— 2026-11-29 — novelty 搜索补源：NInfer 多分支整合引擎，11-28 扩展 64 请求与 KV 紧张时 parking，11-29 合入面向 WDDM 的弹性专家缓存搬移顺序修复（仅 Linux 已测、Windows 未验证）；观察多请求延迟、公平性及不同 GPU 的质量对照，非今日首发。来源：https://github.com/iamwavecut/ninfer-all
- bnk（`christ-pher/bnk`）— 2026-11-29 — novelty 搜索补源：V100 / CUDA 12.8 的分层 MoE 引擎，11-28 v0.6.5 修复 DeepSeek 超 2048 token prefill 索引并把 Inkling 两会话合批；观察旧卡真实服务收益和长上下文正确性，数字为作者自测。来源：https://github.com/christ-pher/bnk/commit/6d770c3ee078028fe5a4f71dec93093ad95934c0

- GGUF Radar（`Root0ne/gguf-radar`）— 2026-11-28 — 11-27 Malspark 一手研究与今日 HN：静态检查 chat template、尾随载荷及规范重建，权重保持不变；观察误报、扫描覆盖及推理制品 CI 集成，下载数不等于受害人数。来源：https://github.com/Root0ne/gguf-radar

- openset-llm（`opensetlabs/openset-llm`）— 2026-11-28 — 11-25 首发、11-27 v0.3.x 扩展 AVX2 三元权重 kernel 与预编译交付；PrismML 分支上联合 MTP、attention 与磁盘前缀恢复，观察真实桌面 CPU 和长上下文质量。来源：https://github.com/opensetlabs/openset-llm/releases/tag/v0.3.4

- ShowNow（`showlab/ShowNow`，arXiv:2611.34693）— 2026-11-27 — 11-25 论文、今日 HF 补源：共享历史树预备多动作未来并单 latent 提交，已见推理/评测代码；观察输入到显示延迟与画质、长程一致性的交换。来源：https://github.com/showlab/ShowNow

- FLYX（`enwove/flyx`）— 2026-11-27 — novelty 搜索补源：11-26 v0.2.1 的 C++/CUDA 单文件本地引擎，自动 GPU/RAM KV 放置及 DFlash2/DSpark；观察长上下文质量与独立复测，不将短代码样本峰值当通用吞吐。来源：https://github.com/enwove/flyx/releases/tag/v0.2.1
- RustingStrata（`RustingStudio/RustingStrata`）— 2026-11-27 — novelty 搜索补源：11-26 v1.4.0 批量服务，今日 v1.4.1 GPU vision、CPU/PCIe 专家协同及多请求 logits 修复；观察混合量化正确性、不同负载和许可边界。来源：https://github.com/RustingStudio/RustingStrata/releases/tag/v1.4.1

- DFly2（`arXiv:2611.34776`）— 2026-11-26 — 草稿层复用 target 的 KV 与稀疏 index 选择，不另建草稿 cache；观察 vLLM #70137 接入、真实接受率与长上下文并发。来源：https://arxiv.org/abs/2611.34776

- PipeAxes（`arXiv:2611.34615`）— 2026-11-26 — prefill 按层切片、激活按独立行组传输，并以延迟余量联合调度；观察异构 PCIe/TCP 服务复测与 INT4 质量边界。来源：https://arxiv.org/abs/2611.34615

- Any-Rate（`arXiv:2611.34402`）— 2026-11-26 — 单 checkpoint 的 2–8 bit 嵌套量化，在 2–4 bit 提供半 bit 档；观察真实端侧 kernel 与精度对照，能耗收益目前为模型估算。来源：https://arxiv.org/abs/2611.34402

- Libtt（`pcmoritz/libtt`）— 2026-11-26 — 11-25 论文补源：将 PJRT/XLA 与 Tenstorrent 编译及多芯片 runtime 打包为共享库，提供 SGLang-JAX / TorchTPU 路径；测试仍有未通过项。来源：https://github.com/pcmoritz/libtt

- FlyingStart（`arXiv:2611.34492`）— 2026-11-26 — 冻结 recurrent-depth 模型上以闭式线性映射预测下一 token 的固定点初值；观察 Huginn 外模型与实际批量服务收益。来源：https://arxiv.org/abs/2611.34492

- Inkling 2 Mini inference hillclimb（`NielsRogge/inkling-2-mini-hillclimb`）— 2026-11-26 — 11-25 HF 实验：RTX PRO 6000 上通过双侧控制复测筛选 vLLM + DSpark 配置，记录长上下文、并发与 greedy 等价；观察协议跨模型复用。来源：https://huggingface.co/blog/inkling-2-mini-inference-hillclimb

- inkling-4090-engine（`lkyprogramer/inkling-4090-engine`）— 2026-11-26 — novelty 搜索补源：Astral 的非官方 RTX 4090 / SM89 分支，为 Inkling 2 Mini 修复 legacy 与 non-blocking stream 上传次序并给出同 GGUF 对照；作者自测，超过 8K 上下文仍待验证。来源：https://github.com/lkyprogramer/inkling-4090-engine

- MixFold（arXiv:2611.26976）— 2026-11-25 — novelty 搜索补源：11-20 首稿、11-24 v3；以原生整数执行 2/3-bit 权重并按 NPU tile 对齐输出通道混合精度，观察 Hexagon 之外与真实服务负载复测。来源：https://arxiv.org/abs/2611.26976

- vLLM-GR（vLLM 官方博客）— 2026-11-24 — 生成式推荐以单请求内的设备端 beam search、catalog 约束和共享历史 KV 产生候选 SID；基于 vLLM 0.30.0，观察在线 batching、跨请求缓存和模型覆盖，当前多项能力仍在路线图。来源：https://vllm.ai/blog/2026-11-24-vllm-gr-announcement
- CPA（arXiv:2611.31112）— 2026-11-24 — 11-23 提交：固定短名单预计算候选交互，再以廉价前缀纠正选择并行草稿；Ascend 上 Qwen3-4B/8B 实验，观察草稿训练、可复现端到端收益和其他后端。来源：https://arxiv.org/abs/2611.31112
- Near-Far Attention（arXiv:2611.30554）— 2026-11-24 — 11-23 提交：prefill 跳区估计、共享子空间特征和远近区两级选择，降低稀疏检索成本；观察长上下文质量与引擎接入。来源：https://arxiv.org/abs/2611.30554
- ANOR（arXiv:2611.30417）— 2026-11-24 — 11-23 提交：GPU 处理热 KV，CXL-PNM 处理 miss，ESB 复用读取并限制回填；硬件系统研究，观察模拟配置、实际设备证据和 serving 集成。来源：https://arxiv.org/abs/2611.30417
- KernelShift（arXiv:2611.29590）— 2026-11-24 — 11-22 提交、今日 HF 补源：99 个真实 CPU kernel 与 Neon/SVE/SVE2/SME2 环境，研究 agent 适应新指令集；观察新硬件与真实推理 prefill 回归。来源：https://arxiv.org/abs/2611.29590

- JustFit（`YuhuaBillChen/justfit-llm`）— 2026-11-24 — novelty 搜索补源：11-23 的 2.7.0 提交在 Apple silicon 引擎引入 LeapQuant 式 GDN 状态压缩、TQ4 KV 分层与 16GB M6 预设；源自 Splash，观察真实内存压力、质量及多请求吞吐，不把既有项目当今日首发。来源：https://github.com/YuhuaBillChen/justfit-llm/commit/85afb312b5

- Gall（`ltrgoddard/gall`）— 2026-11-23 — 11-22 Show HN：Rust/Metal 单模型引擎，Inkling 2 Mini 在 24 GB Apple silicon 运行，答后卸载权重并保存对话状态；18 GB 为活动预算而非 resident RAM 实测，观察冷启动和状态兼容。来源：https://github.com/ltrgoddard/gall
- MemOnce（arXiv:2611.27973）— 2026-11-23 — 11-20 提交、今日 HF 补源：最终层紧凑记忆解码回各层 KV，跨层复用一次稀疏索引；涉及模型适配训练，非现有 KV connector 的无损即插即用替换。来源：https://arxiv.org/abs/2611.27973

- Ignis（`Ray-D-Song/ignis`）— 2026-11-23 — 今日作者公开自荐：JS/WGSL 浏览器运行时，OPFS 外置 embedding 与自定义打包格式减少模型适配的 TVM 编译依赖；观察多浏览器正确性和同量化复测。来源：https://github.com/ruanyf/weekly/issues/13652
- Oceanus / Adaptive KV Cache Streaming V3（`RaymondHuang210129/llama.cpp-adaptive-kv-streaming`）— 2026-11-23 — V3 于 11-21 扩展多 slot：独立 host KV 共享 resident/ring 工作集与预算，支持投机状态；不是每个并发请求各自拥有 262K GPU 常驻缓存。来源：https://github.com/RaymondHuang210129/llama.cpp-adaptive-kv-streaming
- a100-inference-hillclimb（`johnsonshi/a100-inference-hillclimb`）— 2026-11-23 — 11-22 社区披露：K8s 独立 pod 试验、噪声校准与质量门槛结合 vLLM/SGLang 调参，公开 432 次试验账本；单模型单 A100 的结果不能泛化为引擎排名。来源：https://github.com/johnsonshi/a100-inference-hillclimb

- TML-d24-varloop-research（`thinkingmachines/TML-d24-varloop-research`）— 2026-11-22 — 11-20 发布：同一组权重可选循环次数，vLLM/tokenspeed 暴露 per-pass 与 shared KV 选择；观察质量/缓存/算量的联合权衡，作者明确限研究用途。来源：https://huggingface.co/thinkingmachines/TML-d24-varloop-research

- Superlinked Inference Engine / SIE（`superlinked/sie`）— 2026-11-22 — novelty 搜索补源：既有多任务模型服务以按需加载和 LRU 驱逐共享 GPU，11-19 社区介绍；观察混合 OCR/embedding/generation 的冷启动与驱逐抖动，不作今日新引擎。来源：https://github.com/superlinked/sie
- FreeVideo（`FlashML-org/FreeVideo`）— 2026-11-22 — novelty 搜索补源：10-02 已开源、11-10 v0.5.0，MiniMax H3 / VDN-H3 的硬件自适应权重流式、异步预取和分块执行；观察低显存画质与时间对照，不把近期星数增长当首发。来源：https://github.com/FlashML-org/FreeVideo

- TideCache（arXiv:2611.26619）— 2026-11-20 — 混合架构缓存统一页池与逐层前缀 streaming；GB300/GH200 上 SGLang 实验，观察普通 PCIe 平台和主线接入。来源：https://arxiv.org/abs/2611.26619
- FrontierReplay（arXiv:2611.26020）— 2026-11-20 — 不中断 prefill，记录短输入窗口并 state-only replay 构建结构边界精确 checkpoint；观察额外日志开销与引擎接入。来源：https://arxiv.org/abs/2611.26020
- Aggron（arXiv:2611.26435）— 2026-11-20 — 利用队头阻塞空隙执行逐轮局部摘要，预测可完成才准入；观察高负载之外及语义压缩的质量边界。来源：https://arxiv.org/abs/2611.26435
- NariQ（arXiv:2611.26157）— 2026-11-20 — agent 自生成轨迹校准 trellis 量化，2.5/3.0 bpw 长任务评测；已给权重与 llama.cpp fork，关注独立复测。来源：https://arxiv.org/abs/2611.26157
- AscMLA（arXiv:2611.26106）— 2026-11-20 — K/V 非对称 scale 配合单份 FP4 latent 载荷，压缩 MLA KV；kernel 几何均值加速非全服务吞吐。来源：https://arxiv.org/abs/2611.26106
- LightningMoBA（arXiv:2611.26268）— 2026-11-20 — 动态阈值选块与按 KV 列归属复用，Hopper 流水；观察通用模型接入及质量对照。来源：https://arxiv.org/abs/2611.26268
- NarrowSpec（arXiv:2611.23835）— 2026-11-20 — DFlash/EAGLE-3 草稿残差宽度减半或至四分之一，折叠输出适配；B200/GB10 实验，观察其他 target 与 sampling。来源：https://arxiv.org/abs/2611.23835

- ANEMLL Forge hybrid V8.2（`Anemll/anemll-forge`）— 2026-11-20 — 11-18 博客、11-19 更新：M6 上 ANE 执行 FFN、GPU 执行 mixer，以 64-token 块流水和共享编译权重减少准备开销；研究版需关闭 SIP，关注可复现打包及同量化对照。来源：https://huggingface.co/blog/anemll/hybrid-ane-gpu-m6
- Kiln（`erdemozkan/kiln`）— 2026-11-20 — novelty 搜索补源：11-08 首版、11-12 v0.2.0，浏览器 WebGPU 直接加载原始权重/GGUF，加载时量化并将转换结果缓存在 OPFS；观察架构覆盖与跨浏览器质量/冷启动复测，不作今日首发。来源：https://github.com/erdemozkan/kiln

- Tideway（`Afterglow231/Tideway`，arXiv:2611.14848）— 2026-11-19 — 11-10 论文、今日 HF 高票补源：联合管理 RAM/VRAM，按 prefill/decode 切换布局并配合 CUDA Graph 专家 paging，观察消费级端到端复测。来源：https://arxiv.org/abs/2611.14848
- LoopCache（arXiv:2611.24301）— 2026-11-19 — 11-18 论文：动态更新 looped 模型草稿，轮转 loop KV，减少多循环批量验证的读取放大；观察引擎实现和长上下文对照。来源：https://arxiv.org/abs/2611.24301
- Cap-and-Track（arXiv:2611.24891）— 2026-11-19 — 11-18 论文：拒绝信号驱动异步调度、持久队列置于执行之外，Meta 生产 A/B 减卡同时牺牲低优任务等待；观察交互式负载边界。来源：https://arxiv.org/abs/2611.24891
- QDA（arXiv:2611.23388）— 2026-11-19 — 11-17 论文、今日 HF 补源：保留推理轨迹 KL 快筛与长生成验证的量化配方搜索，64 GPU-hours/搜索，现有 serving kernel 可跑；论文承诺释放代码，尚不视作已开源。来源：https://arxiv.org/abs/2611.23388
- Late Entry / Wake verification（arXiv:2611.24576）— 2026-11-19 — 11-18 论文：looped 模型跳过浅循环，用已提交 token 的深缓存补全验证；需轻量微调，区分 tau=0 的 greedy-exact 与有损配置。来源：https://arxiv.org/abs/2611.24576
- PQRS（arXiv:2611.24479）— 2026-11-19 — 11-18 论文：视频 DiT 每 query 独立选 key cluster，再按相同选择分桶执行；观察 Wan/HunyuanVideo 之外画质与服务栈集成。来源：https://arxiv.org/abs/2611.24479

- TokenWing（`runmyai/tokenwing`）— 2026-11-19 — novelty 搜索补源：11-18 v0.1.0 发布的 llama.cpp 派生 MoE 引擎，以未来两层 router 预测、优先级 I/O 与 RAM/VRAM 专家缓存隐藏 NVMe 读取；关注长 prompt 后缓存切换与独立复测。来源：https://github.com/runmyai/tokenwing
- ElastiCache distributed KV caching（AWS Database Blog）— 2026-11-19 — 11-18 GA：经 LMCache 将 Valkey 大对象与 EFA/RDMA 接成跨主机 L2 KV 层；观察厂商工作负载外的命中收益、同 AZ 约束和成本。来源：https://aws.amazon.com/blogs/database/announcing-distributed-kv-caching-for-self-hosted-llms-with-amazon-elasticache/

- Spool（arXiv:2611.23228）— 2026-11-18 — 11-17 论文：混合 VLM 缓存逐帧仿射状态变换，用可结合复合维护滑窗；层内精确移除不等于全网络遗忘，关注引擎接入。来源：https://arxiv.org/abs/2611.23228
- LaFlash（arXiv:2611.22746）— 2026-11-18 — 11-17 论文：QLC-HBF 按活跃/休眠状态分配容量，以会话分组与快页分配维持读并行；硬件架构研究，非现成 SSD 软件收益。来源：https://arxiv.org/abs/2611.22746
- AscendGYM（`SLAI-AITP/AscendGYM`）— 2026-11-18 — 11-13 论文今日 HF 高票补源：48 个真实形状 kernel 及优化收益/token 成本指标，观察 NPU kernel agent 可复现实验。来源：https://github.com/SLAI-AITP/AscendGYM

- Mjolnir（`GoBrrr-ai/mjolnir`）— 2026-11-18 — novelty 搜索补源：11-16 社区集中披露的 Jetson Thor 专用 vLLM decode 后端与 FP6 e2m3 KV；仓库已有 11-03 测量，非今日首发，关注上游接入与并发下复测。来源：https://github.com/GoBrrr-ai/mjolnir
- Garlic LLM（`leonardo-alegria/garlic-llm`）— 2026-11-18 — novelty 搜索补源：PS4 GPU 原生量化与 MTP 推理，近期社区扩散；平台专用原型，观察低内存布局与测量方法，不推广性能数字。来源：https://github.com/leonardo-alegria/garlic-llm

- MiSTiQ（arXiv:2611.21216）— 2026-11-17 — 11-16 论文：trellis KV 编码直接重建 MX 低精度元素，约 1.25 有效 bit 的质量实验；观察 attention kernel 和端到端吞吐，非已上线引擎。来源：https://arxiv.org/abs/2611.21216
- SURMA（arXiv:2611.21274）— 2026-11-17 — 11-16 论文：片上细粒度 scale-up RMA 引擎，双 FPGA RTL 原型与 8-GPU 服务器评估；关注减轻通信占 SM 的路径，非现卡软件升级。来源：https://arxiv.org/abs/2611.21274
- GNoF（arXiv:2611.21288）— 2026-11-17 — 11-16 论文：GPU-native NVMe-oF/RDMA 完成路径，以门铃合并、批量 CQ 和 GPU 页缓存降低远端闪存 I/O 占用；无 target 改动，尚非完整 LLM serving 结果。来源：https://arxiv.org/abs/2611.21288
- LoopFill（arXiv:2611.19649）— 2026-11-17 — 11-14 提交、11-17 HF 日榜：looped LM 的多 token suffix 与浅循环草稿合树、全深度验证；观察 Ouro/Huginn 之外适用性及引擎接入。来源：https://arxiv.org/abs/2611.19649

- RightNow（https://www.ycombinator.com/companies/rightnow）— 2026-11-17 — 本轮 novelty 搜索补源：GPU kernel 团队将逐模型优化栈用于托管开放模型 API；暂无公开 kernel 与独立性能对照，观察技术材料，不提升 tracked。

- cudamemcpy-tuner（`Maknee/cudamemcpy-tuner`）— 2026-11-16 — 11-15 发布，不改应用即可调 pageable CPU/GPU copy 的线程与 staging buffer，MoE offload 有作者自测；关注真实引擎收益与跨驱动复测。来源：https://maknee.github.io/blog/2026/CudaMemcpy/
- inside-llm（`manuelgscom/inside-llm`）— 2026-11-16 — 双 GGUF 同 token 上下文逐位置比较 logits/KL/采样链，服务量化质量排查；目前限同 tokenizer、单独显卡双模型常驻。来源：https://www.reddit.com/r/LocalLLaMA/comments/1xx7qbf/i_have_created_a_tool_to_observe_what_happens/

- HRX / Loom（`ROCm/hrx-system`）— 2026-11-16 — 10-29 已发布 0.1，本轮补源：编译器、微秒级 JIT 与 serving SDK，覆盖 CPU/GPU/NPU；关注模型程序脱离引擎修改的路径，不当作今日首发。
- inferzero（`rizagp/inferzero`）— 2026-11-16 — Intel Level Zero 原生 GGUF 引擎，11-10 从 arcinferzero 改名；DP4a 与 SSD expert streaming 值得观察，性能为作者特定笔记本自测。
- QVB8（`addiesam/qvb8`）— 2026-11-16 — v1.2 实验性 CUDA 引擎，把有界权重/KV 压缩与跨架构缓存恢复结合；逐元素界不等于全模型输出保证，先观察复测。

> 格式：`- <源> — <发现日期> — <一句为什么值得跟>`

<!-- 以下为从 personal_skills/ai-infra-daily-brief 迁移的既有发现，2026-08-07 导入 -->
- LMCache / Tensormesh — 2026-07-13 — KV cache 层独立商业化，$20M 融资 + AMD/NVIDIA/CoreWeave 战投
- TraCT（arXiv:2512.18194）— 2026-07-14 — CXL 共享内存做 rack-scale 分离式推理 KV 传输底座，替代 RDMA，claims 2.6x TTFT 降低
- ds4（`antirez/ds4`）— 2026-08-08 — antirez 写的 DeepSeek 4 Flash/PRO 本地推理引擎，一套代码覆盖 Metal/CUDA/ROCm，单模型专用引擎路线
- kimi-k3-in-c（`FareedKhan-dev/kimi-k3-in-c`）— 2026-08-08 — 2.78T Kimi K3 用纯 C99 在单 CPU + 8.24GB RAM 上跑推理，无 BLAS/框架/GPU，极限权重流式加载的教学级参考
- chitu（`thu-pacman/chitu`）— 2026-08-08 — 国产推理引擎，主打国产/异构加速卡适配，先挂观察看是否持续出料（同批挂入的 xllm / rtp-llm 已于 2026-10-21 淘汰）
- AFD（Attention-FFN Disaggregation）— 2026-08-08 — 把 decode 阶段的 attention 与 FFN 拆到不同 GPU 池，PD 分离之后的下一级拆分粒度（arXiv:2605.28302、2601.21351）；NVIDIA 收 Groq IP 的技术动机
- SpecForge（`sgl-project/SpecForge`）— 2026-08-08 — SGLang 的投机解码**训练**栈，v0.3.0 把 target/draft 训练解耦成分离式 + 共置两种模式，并放出 SpecBundle 开源 draft 模型系列；投机解码从「推理技巧」变成「要配套训练基建」的信号
- vllm-ascend（`vllm-project/vllm-ascend`）— 2026-08-08 — vLLM 官方社区维护的昇腾硬件插件，国产卡适配的主入口之一，先挂观察
- colibri（`JustVugg/colibri`）— 2026-09-22 — 纯 C 的前沿 MoE（744B–2.8T）消费级硬件引擎：VRAM/RAM/NVMe 三级统一层级、路由感知 expert 预取 + 学习式 expert 缓存，37k stars（Trending）；和 kimi-k3-in-c / ds4 同一谱系但更工程化。**2026-10-26 补记**：同作者 `JustVugg/lumabri`（基于 colibri 的局域网多机按层切分推理，2026-08 建仓，10-22 上 Show HN）并入本条观察
- turbo-fieldfare（`drumih/turbo-fieldfare`）— 2026-09-22 — Swift+Metal 把 Gemma 4 26B-A4B 跑进 ~2GB RAM：常驻 1.35GB 共享核 + KV，expert 从 SSD 按 LFU 流式加载，M5 上 31–35 tok/s，6.8k stars
- InferenceX（`SemiAnalysisAI/InferenceX`）— 2026-09-22 — SemiAnalysis 的持续推理基准平台：DeepSeek V4 / Kimi K3 / MiniMax M3 × GB200 NVL72 / B200 / MI355X × vLLM / SGLang，每日自动跑；2025-10 起，之前漏掉了
- AISimulate（`ai-dynamo/aisimulate`）— 2026-09-22 — Dynamo 1.5 把 AIConfigurator 改名独立成包，PD/并行配置的性能模拟器；配合 InferenceX 看「先仿真再部署」是否成常规

- ModelExpress（`ai-dynamo/modelexpress`）— 2026-09-24 — NVIDIA 的权重/JIT 缓存分发层：优先从在跑副本 NIXL P2P RDMA 拉权重（DSV4-Pro 11s，比冷拉 HF 快 48x），今天同时在 vLLM（原生后端 #58399）/ Dynamo / llm-d 出现；冷启动与 RL refit 的共用底座

- llama.cpp prompt-lookup n-gram cache 优化（jadidbourbaki.github.io 博客）— 2026-09-27 — 4 处 n-gram cache 改动让 prompt lookup 起草快 41.6x、静态 cache 加载快 23.5x；无模型投机解码在代码编辑类负载上的工程化，看是否合入上游


> 排除记录：`dphnAI/sonar` = Aphrodite Engine 改名，**不是新项目**，别再当新发现（2026-08-08 查证）。

- MoonEP（`MoonshotAI/MoonEP`）/ UltraEP（`Dots-Infra/UltraEP`，arXiv:2606.04101）— 2026-09-29 — 实时动态冗余专家的 EP 库：每步按 token 负载复制热点专家并改路由，每 rank 计算量恒定、无 host 同步；DeepEP V2.5 的 `lb_prefetch_weights` 明确为它们提供原语，vLLM 也在提可插拔 EPLB policy（#59168），EP 负载均衡从「周期性重排」走向「逐步实时复制」
- System One 决策模型（Jev / `razorback16/openjev` / DiffusionGemma structured-read，vLLM PR #57250）— 2026-09-29 — 只输出带概率的结构化决策（choice/score/yes-no）而非文本；社区用 block-diffusion 模型单步去噪读槽位 logprob 复刻，Red Hat 已发 vLLM 部署文；新的推理工作负载形态（单步、无自回归 decode），观察是否会催生专门的 serving 路径。**2026-10-10 进展**：vLLM 主线 #59299 `/v1/systemone` 已合入（10-08，`--enable-structured-decisions`），llama.cpp/LiteLLM/Dynamo 同步铺接口，H2O-Lightning-4B 登 JevBench 第一——已从「社区复刻」进入「主流引擎一等端点」
- OpenEngine gRPC（`NVIDIA/TensorRT-LLM` #17992/#19371，Dynamo #14349/#15087）— 2026-09-29 — TRT-LLM 的 `openengine.v1` gRPC 协议（流式 Generate + Control RPC + KvSessionRef 分离式交接），Dynamo sidecar 与 KV-aware 路由改为走这个协议；看它是否成为引擎与编排层之间的通用接口

- Galahad（`corbenicai/galahad`，arXiv:2609.39358）— 2026-10-01 — 跨请求**字节精确**的 KV 持久化（Taliesin：按文本块存盘/恢复 KV，262k logits 全一致）+ 文档按需切片（Blaise）；称真实数据集 98.7% prompt token 是「读过的」，兼容 vLLM/SGLang/llama.cpp；看能否成为 LMCache 之外的又一 KV 持久层
- KVTether（arXiv:2609.39819）— 2026-10-01 — 追踪 agent harness 的语义原语（上下文改写/工具/子 agent）推断 KV 生命周期，及时回收死 KV、保住闲置待复用 KV，比 LMCache/MORI 延迟降 26.3%/17.4%；归入 agentic workflow-aware serving 子领域


- Lachesis / HBF（arXiv:2610.08378）— 2026-10-07 — 按 KV 生命周期在 HBM 与 High-Bandwidth Flash 间放置 agent KV：短命 KV 留 HBM 吸收写入、长命 KV 下沉 HBF 以保护写寿命；HBF 作为 HBM 之下的新显存层级首次进入 serving 论文，观察 HBF 硬件进度与后续工作

- LiquidAI d1（`LiquidAI/d1-3B`、`LiquidAI/d1-omni-600M`，liquid.ai/blog/d1-open）— 2026-10-08 — 首个面向边缘的开源多模态**决策模型**：单次前向输出 yes/no、标签或 rubric 分数，0 输出 token，4090 上 8ms、Jetson Thor 16ms；llama.cpp 当天合入（b11483/b11488），Dynamo 同期在铺 decisions/systemone 端点，System One 决策模型从闭源走向开权重 + 端侧，归入该子方向持续跟
- ROCm 10.1 hipFILE / AMD Infinity Storage（rocm.blogs.amd.com）— 2026-10-08 — hipFILE 读写直接挂在 HIP stream 上、跳过 host 内存中转，加 NUMA 感知分配；AMD 对标 GPUDirect Storage，KV offload / 权重冷启动在 MI 系列上的存储直通底座，看 vLLM/SGLang 的 KV offload 是否接入

- Dynamo KvHint / Session-Prefix Indexer（PyTorch blog 2026-10-08；vLLM issue #51428、SGLang issue #27574）— 2026-10-09 — router 按 session 计算 KV 策略、以 Share/Prefetch/Demote/Pin/Retain 软提示下发给引擎执行（「programmatic KV cache」），SGLang HiCache 上 Share 已有实现；router↔engine 的 KV 策略接口，看两家引擎是否合入

- GPU 内 Locality Domains（CUDA 13.4 / Rubin sm_107；NVSHMEM 文档、PyTorch #198279、TRT-LLM #19541）— 2026-10-10 — Rubin 单卡内部按 SM+HBM 分成非一致访存域（GPU 内 NUMA），CUDA 13.4 首次暴露编程接口（按域分配显存 + 同域 green context）；vLLM 据此把 MoE 权重按列切到各域实现 locality-aware MoE（MiniMax M3 小 token 1.2x），TRT-LLM/PyTorch/NVSHMEM 同期跟进——kernel 与并行切分要多考虑一层「片内拓扑」
- GSQ-RCO（`huggingface.co/ISTA-DASLab`，Qwen3.8-Flash-Next GGUF）— 2026-10-10 — GSQ 用 Gumbel-Softmax 联合学 grid 分配与 group scale、RCO 在黎曼流形上按总尺寸预算做逐张量 bit 分配，产物仍是标准 GGUF 标量格式；IQ3_S 号称追平原模型、35 万+下载，Strata/Basalt 都把它当默认低比特权重——「学出来的非均匀混合精度」进入社区量化主流，看是否出 vLLM/SGLang 可用格式
- ML Drift（`google-ai-edge/ml-drift`，Google Developers Blog 2026-10-08）— 2026-10-10 — LiteRT 底下的端侧 GPU 推理引擎独立开源（Apache-2.0），一套抽象覆盖 OpenGL ES/OpenCL/Metal/WebGPU，张量虚拟化解耦逻辑/物理布局 + agent 辅助写 shader，宣称比现有开源 GPU 引擎快一个量级、TFLite GPU delegate 冻结；端侧 GPU 推理的第二条开源主线（对照 llama.cpp Vulkan/Metal），社区已在比 prefill
- Velo（`ai-dynamo/velo`）— 2026-10-10 — NVIDIA 的 Rust 分布式消息库（active message / typed stream / UCX-RDMA 大负载，静态链接 ucx-rs 无运行时 .so 依赖），Dynamo #15231 拿它做 response plane，2048 mock worker 下 5011 req/s vs 原 TCP 1847（~2.7x）；Dynamo 控制面通信栈在重写，看是否成为默认传输

- open-jet megakernel（`L-Forster/open-jet` 的 `megakernel/`）— 2026-10-11 — 持久化协作 kernel 把**整轮投机解码**（目标模型验证 T=1+n_draft、设备端接受判定、MTP 追平、n_draft 步起草，约 340 个 phase 用 grid barrier 串起来）放进一次 launch，权重全程保持 k-quant 编码；Qwen3.8-27B Q4_K_M 在 3090 上 1.5–1.9x llama.cpp（代码 140 vs 73 tok/s），作者称由 Claude Opus 5.5 写成。megakernel 的粒度从「一个 decode step」扩到「一整轮投机」，同类见 ForgeMegakernel（arXiv:2609.12379）、`PixelML/club-170hx` #86
- backburner（`StayLameBro/backburner`）— 2026-10-11 — 用 USB-C 把 iPhone 接成 Mac 的推理协处理器：split prefill（Mac 跑 1–40 层、iPhone 跑 41–64 层），64k 以后的最老 KV 页放在 iPhone 上并由它算这部分 attention；M4 Pro 24GB 上 Qwen3.8-27B 上下文 64k → 196–229k、prefill +29–44%，~940 stars，pre-release。「手机当 KV/attention 卸载节点」的端侧异构路线，看是否有人复现到其他设备组合
- dsv41-flash-offload（`sybil-solutions/dsv41-flash-offload`）/ Infernix（`wallawalla47/infernix`）— 2026-10-11 — 单模型引擎扩到 DeepSeek-V4.1-Flash：单张 3090 + 256GB DDR4，15,360 个路由专家分在 VRAM 缓存 / pinned DDR4 / CPU 计算三层，Engram n-gram 表 mmap 在 NVMe，staged-DMA prefill；decode 19–27 tok/s（1–4 流）、prefill 690–790 tok/s 到 261k。Infernix（NInfer 衍生）同样把 52GB n-gram 嵌入表放 NVMe——「Engram/n-gram 表下沉 NVMe」正在成为这类引擎的固定设计，和 oMLX 的 SSD N-gram Offload 同一思路
- kyojin（`Yamz-Labs/kyojin`）— 2026-10-11 — 基于 ExLlamaV3 的 AMD Strix Halo（gfx1151）专用引擎，128GB 迷你主机跑 Qwen3.8-Flash-Next / GLM-5.3-Flash / MiMo-V2.6-Flash，投机解码下 26–67 tok/s；99 stars，信号弱，先记着。**2026-10-12 进展**：trendshift llm-inference 榜显示已约 1 万 stars（未经 GitHub API 核实），信号转强，继续跟


- FastEEP（arXiv:2610.18451）— 2026-10-14 — MoE serving 的「实例内弹性 EP」：负载波动时直接在运行中的实例里扩缩 EP 组，而不是销毁重建整个实例；和 TRT-LLM DynamicEPLB（#19646）、MoonEP/UltraEP 同属「EP 从静态配置变成运行时可调」这一线，看是否有引擎实现
- ATOM（`ROCm/ATOM`，AMD 基于 AITER 的轻量推理引擎）— 2026-10-14 — llm-d #2351 已合入 ROCm ATOM 支持、#2386 在接 ATOM + MoRI-IO 的 P/D；AMD 侧除 vLLM/SGLang ROCm 之外的第三个引擎入口进入主流编排层，另有 ATOMesh（多节点）、SGLang-ATOM、vLLM RFC #33478 把 ATOM 作模型实现后端，先挂观察
- llm-d FMA + KEDA scale-from-zero（llm-d #2799/#2752/#2794）— 2026-10-14 — FMA（Fast Model Actuation，`guides/fast-model-actuation`，模型快速拉起/休眠）配 KEDA 按 EPP 队列触发从 0 扩容，nightly 已有矩阵测试；推理服务「缩到零」开始成为 well-lit path，和 TRT-LLM KV cache manager V2 的 tier 化 sleep/wakeup（#20087）一起看冷启动路线

- Radiance（`codeberg.org/StillDeadcode/radiance`，前身 `drwolfen/radiance-vllm-qwen4exp` / vllm-radiance）— 2026-10-15 — 只为 AMD RDNA4（gfx1200/gfx1201，Radeon AI PRO R9700）写的 C++/HIP 推理引擎：从 vLLM 补丁 fork 起家后完全重写，模型结构、kernel 库、量化器都做成运行时加载的 .so 插件，权重打成单文件 .rad（4-bit codebook 专家 + int8 主干 + MTP 头）；据 r/LocalLLaMA 帖子，2×R9700 + 64GB DDR5 上 Q4 Qwen3.8-Flash-Next decode 176 tok/s、prefill 6450 tok/s，Level1Techs 有多卡实测。消费级 AMD 卡也开始有专属引擎（对照 kyojin 之于 Strix Halo），托管在 Codeberg 而不是 GitHub，`agent.py` 抓不到，靠社区源跟。**2026-10-16 进展**：同作者的前身 affinity（`codeberg.org/StillDeadcode/affinity`，DeepSeek-V4-Flash 专用，已标 deprecated、部分并入 Radiance）被社区在 4×R9700 上实测：作者原本限 ≤2 卡，4 卡下 11,008 个专家全部常驻 VRAM、decode 79 tok/s（2 卡时 36 tok/s，82% 时间在等 host 专家流），稳定性补丁在 `neuromaniacMD/affinity` 的 v4-fixes 分支
- Telperion GQA→GLA/MLA 改装（`huggingface.co/TelperionAI`，Qwen3.8-27B-MLA / Qwen3.8-27B-GLA-g2）— 2026-10-15 — **不训练**，把现成 Qwen3.8-27B 的 16 层 full-attention 的 K/V 投影改成低秩 latent：MLA 版共用一个 latent，KV 缩到 1/4；GLA-g2 把 latent 分 2 组、每组服务 12 个 query head，所以能像原 KV head 一样按 TP=2 切开（TP2 下每卡每 token 从 32 KiB 降到 16 KiB）；SWE-bench Verified 0.394 对原模型 0.395，生成 token 少 14%，已出 FP8/INT4/EXL3。从 TransMLA 类工作延伸出来的「模型发布后由第三方改注意力结构换 KV 容量」路线，看 vLLM/SGLang 能否直接加载 GLA 结构

- Janas（`prabanta-dev/janas`）— 2026-10-16 — 纯 C、零依赖的 **CPU-only** MoE 引擎：用 RAM 做专家缓存、其余专家从 NVMe 流式读取，作者称 Core Ultra 9 185H 笔记本上 Qwen3-Next-80B 达 37 tok/s（llama.cpp 2.8）；r/LocalLLaMA 有人移植到 ARM（NEON/i8mm，逐 bit 对齐标量参考实现），在 £300、35W 的骁龙迷你主机上 80B 配 MTP 跑到 17–18 tok/s。专家流式这条线（colibri / turbo-fieldfare）延伸到没有 GPU 的机器上；GPL-3、419 stars、早期
- capy-flash（`ValerioDolci/capy-flash`，前身 ninfer-tp2）— 2026-10-16 — 双 RTX 5070 Ti 16GB 张量并行跑 Qwen3.8-Flash-Next 125B（NVIDIA 官方 NVFP4 原样加载），VRAM 里按 expert id 分卡缓存专家、未命中的专家在 CPU 上用 AVX-512 NVFP4 kernel 算，decode 100.8 vs Strata 78.3 tok/s；附带发现：TP=2 时各卡在 all-reduce 前把部分和舍入成 BF16，相当于舍入两次，Qwen3 上大误差出现频率约为单卡的 5 倍，部分和改用 FP16（字节数相同、精度高 8 倍）即可回到单卡水平——对所有 TP 引擎都适用的数值一致性细节；37 stars
- ALoDLM（`huggingface.co/amazon/ALoDLM-8B`，arXiv:2610.04198）— 2026-10-16 — Amazon 的「自适应循环」扩散 LM：从 Qwen3-8B 初始化，共享 transformer 层反复迭代，已确定的 token 提交、不确定的保留 latent 继续循环（学出来的 exit gate + 置信度阈值），社区称推理约 3x 于 Qwen3-8B；自带 nano-vLLM 引擎，CC BY-NC。循环（per-token 可变深度）+ 扩散并行解码叠在一起，serving 侧要处理逐 token 不同的计算量，看主流引擎是否跟进
- Prime Inference（primeintellect.ai/blog/prime-inference，2026-10-02）— 2026-10-16 — Prime Intellect 的多数据中心 serving 平台，栈是 vLLM + Dynamo（P/D 分离，p90 ITL 降约 40%）+ Mooncake（host DRAM 前缀缓存）+ FlashInfer，NVFP4 KV 容量 +50%；P/D 传输把 KV 布局从 layer-major（LBHNC）改成 block-major（BLHNC），传输描述符从约 19,559 降到 1,940，KV 传输 146→78ms，并回馈 upstream（FlashInfer 原生 NVFP4 kernel）。看 block-major 布局是否进 vLLM/NIXL 主线
- MLX 分布式推理（jaccl，Apple ML Research 2026-10-15）— 2026-10-16 — Apple 官方的 Mac Studio 集群推理：自研通信库 jaccl 走 Thunderbolt 5 上的 RDMA，每对机器双线直连，支持 PP 和 TP；4×M5 Ultra 用 TP 跑 Muse Spark Open（816B）超过 36 tok/s（64k 上下文）。消费级 RDMA 集群成了 Apple 官方路线，对照 backburner（iPhone 当协处理器）和 Radiance 多卡

- ORL / dlmrt（`yifan1130/orl-dlm`，arXiv:2610.20687，HF `yifanyu/*-ORL`）— 2026-10-17 — 扩散 LM 的「残差上下文」加速：把上一步去噪的预测分布带进下一步，用模型自己的残差轨迹做 on-policy 训练（熵收缩目标），QwenDLM-4B 上每次前向产出 token 数最高 6.2x；配套专用引擎 dlmrt，端到端约 6.9x，单张 RTX 5090 跑 LLaDA-2.1-mini 达 2,788 tok/s，H100 单请求比 DFlash 投机快 1.74x。dLLM 开始有自己的 serving 引擎，对照 ALoDLM 的 nano-vLLM，看 vLLM/SGLang 是否跟进
- deepseek-recipe（`deepseek-ai/deepseek-recipe`）— 2026-10-17 — 随 DeepSeek-V4.1-Flash-1017 发布的 Rust 协议层（带 Python 绑定）：把 Messages / Chat Completions / Responses 请求转成 DeepSeek V4/V4.1 的 prompt 或 token id，再把输出解析回流式响应（thinking / 工具调用 / 图像），推理与传输留给调用方；1017 起不再提供 Jinja chat template。模型厂商自带协议层（对照 Beam 的 Rust harness、tokenspeed 的 Symphony parser），看各引擎是否改为直接依赖它
- vLLM latency_specialized decode 后端 + fast-track 模型优化 RFC（vLLM 博客 2026-10-16，PR #61867 / #61868）— 2026-10-17 — agent 写的 CuTe DSL 单模型 decode 路径（K3 每层 23 个 kernel → 13 个、130→69µs），用 `decode_backend: latency_specialized` 开关隔离在模型代码内，靠标准化正确性/性能基准替代逐行人审；DSV4.1-Flash、GLM5.3 跟进。「agent 生成的 kernel 怎么合进主线」开始有流程，看 RFC 是否落地
- Strata 量化 / fork 链（`agentionai/Qwen3.8-Flash-Next-Gyro-GGUF` 及其 GYRO fork、`bodhi37/strata`）— 2026-10-17 — r/LocalLLaMA 上同日两条：GYRO 系列量化号称 KLD / top-1 都优于 ISTA 的 GSQ-RCO 且更小，并配套一个 Strata fork；bodhi37 的 Strata fork 在 12GB VRAM + 32GB RAM + NVMe 上跑 GSQ-RCO IQ3_S 的 Qwen3.8-Flash-Next，131k 上下文 decode 40–50、prefill 1300–1500 tok/s。都是单人项目、未经第三方复现，先记着看是否持续

- Xolotl（`Indras-Mirror/Xolotl`，原名 Strata-DSV4.1）— 2026-10-18 — Strata 的大幅扩展 fork（约 +7.1 万行），在 1×RTX 4090 + 90GB DDR4 + NVMe 上跑完整 552B 的 DeepSeek-V4.1-Flash：专家分 VRAM / pinned RAM / NVMe 三层按 token 拉取，decode ~27 tok/s、prefill 180–320 tok/s、512K 上下文；量化是「Engram 表不动（约 200GB）+ dense Q8 + 专家按敏感度混 1/2/3 bit」。同一引擎还跑 GLM-5.3-Flash / Qwen3.8-Flash-Next / 27B。对照 dsv41-flash-offload 要 256GB DDR4，这里把 RAM 需求压到 90GB；MIT、68 stars、单人项目，看 1017 版量化出来后是否有第三方复现
- 异构设备链 + 流水线投机（r/LocalLLaMA 1x8ley0）— 2026-10-18 — 2 台游戏 PC（2060S / 9060 XT）+ M4 Pro MacBook（以太网）+ 2 台 iPhone 17 Pro Max（USB-C）串成 5 段 PP 跑 Qwen3.8-Flash-Next：iPhone 只算部分层里被选中的专家（约 1ms 回包），PC1 上的 MTP 头在上一批还在链上走时就起草下一批，把 PP 气泡藏进投机里；每步约 2.2 token，60k 上下文 decode 37–39 tok/s。对照 backburner（iPhone 当 KV/attention 节点）和 MLX jaccl，消费级异构集群开始用「投机 + 流水」解 PP 空转；作者未给仓库链接，先记方法
- llama.cpp adaptive KV streaming ROCm 移植（上游 `RaymondHuang210129/llama.cpp-adaptive-kv-streaming`，436 stars）— 2026-10-18 — 完整 262k KV 留在 host RAM（~7.4GB），每步只经 PCIe SDMA 异步搬有界工作集（prefill ~450MiB / decode ~2.1GiB），prefill 用 online LSE 跨流式页累加、层 L+1 的传输与层 L 计算重叠；16GB RX 9070 XT 上 Qwen3.8-27B IQ4_XS 全 262k 上下文 decode 80+ t/s。KV 也开始像专家一样「不常驻显存、按工作集流式」，看是否进 llama.cpp 主线

- Kapitsa（`nace-ai/kapitsa`）— 2026-10-19 — Apple Silicon 上只服务 Qwen（GDN+attention）和 Nemotron-H（Mamba-2+LatentMoE）两族的 Metal 引擎：按架构 × 权重格式（MLX affine / NVFP4 / NVIDIA 2-bit 专家）手写 kernel，投机用 DFlash2 / DSpark / LiLiCorr，混合模型在轮次边界存 KV + 递归状态检查点，27B 和 Bolt 的部分 prefill 放到 Neural Engine 上；M4 Pro 上 Qwen3.8-27B 63 tok/s（MLX 28、llama.cpp 18，作者自测）。10-16 建仓、114 stars，「单模型族专用引擎」从 CUDA（Strata）扩到 Metal，看第三方复现
- SonicBoom（`hardenedlinux/SonicBoom`）— 2026-10-19 — HardenedLinux 社区的 compiler-first 推理运行时（GPLv3）：模型图经自有 Boom IR（MLIR 方言）→ linalg → gpu → nvvm 按形状 JIT，热点量化 matmul 沿用 ggml kernel，C ABI + Guile Scheme，无 Python；v0.0.3 在 RTX 3050 上 decode 为 llama.cpp 的 1.12–1.18x，前缀复用与完整 prefill 逐位一致，每项优化可单独开关并给消融数。只验证了 2 个小模型、只有 greedy、8 stars，先记着看是否长大
- eidola-engine（`eidola-ai/eidola`）— 2026-10-19 — 面向机密计算的自托管推理引擎，Rust 写的窄核心：连续批处理 / 分页 KV / 加盐 SHA-256 前缀缓存 / 投机解码，配一个逐位复现调度全过程的 CPU 参考执行器当 oracle，B200/B300 的 CUTLASS + DeepGEMM kernel 提前编译且构建字节可复现（PR #374，10-07 合入，首个模型 MiMo-V2.6）。「可审计、可证明」的推理栈，5 stars，看是否有 TEE 部署方采用
- PegaFlow（`novitalabs/pegaflow`）— 2026-10-19 — Rust 写的 KV cache 存储 sidecar：GPU→host RAM / SSD 卸载、RDMA 跨节点共享、按 PCIe 拓扑安排传输，vLLM 已接（2026-05 与 vLLM 联合博客），218 stars。和 LMCache / Mooncake Store 同一层，novelty 搜索撞见、今天无新料，先挂着看是否有 SGLang 接入或新版本

- dsx（`lxe/dsx`）— 2026-10-20 — 只服务 DeepSeek-V4.1-Flash-1017 的 Rust + CUDA 引擎，自带 2-bit 量化：2×RTX 3090 + 128GB RAM 上 decode 约 29 tok/s、prefill 300–470 tok/s，路由不剪专家；启动时测每张卡的 host 链路带宽，链路最好的卡放 dense 权重和 KV，其余卡装专家，快链路的卡随对话逐 token 换入热专家（`DSX_ADAPT`）。同 Xolotl / dsv41-flash-offload 一个谱系，RAM 需求介于两者之间（90GB / 256GB）；MIT、24 stars、10-18 建仓，r/LocalLLaMA 已有人基于它出 2.6 bpw 量化
- Maxwell（heymaxwell.ai）— 2026-10-20 — 自称「code execution model」：盯着运行中的程序，把 Python / PyTorch 热点重写成针对本机的机器码或专用 kernel，每次替换都附形式化等价证明（复用「proof gadget」），不改源码；宣称 AI 推理 kernel 4.25x、LTX-2.5 4K 视频生成 250s→134s、一天内在 90% 的 Blackwell kernel 上超过 NVIDIA PyTorch 基线。闭源早期访问，HN 55⬆/29💬。「带证明的运行时重写」和 agent 写 kernel 是两条路，先看有没有第三方复现
- berth（`T-Crypt/berth`）— 2026-10-20 — 本地多引擎的 GPU 租约仲裁器（Go 单二进制）：chat / 图像 / 语音引擎轮流租用同一张卡，不会两个同时加载互相 OOM，还能作为统一 API 端点按需拉起 Strata、llama-swap、ComfyUI 等；38 stars。消费级「一卡多引擎」开始需要调度层，信号弱，先记着
- NVIDIA CompileIQ + Helion ACF（PyTorch 博客 2026-10-19）— 2026-10-20 — 把 ptxas 的寄存器分配 / 指令调度等编译控制（CUDA 13.3 起开放，打包成 Advanced Control File）当成 autotune 的一个维度，和 Helion 的 tile / warp 配置联合搜索；已调好的 NVFP4 decode GEMV 再快 4.7–6.9%。「kernel 调优往下伸到汇编器」，看 vLLM / SGLang 的 Triton / CuTe kernel 是否开始随仓发 ACF
- Narwhal（`athrael-soju/Narwhal`）— 2026-10-21 — 「无固定角色」的分离式推理：按实测引擎画像 + 当前负载给 P/D 配比打分，一次只把一个引擎换角色、权重常驻不重载，NIXL 传 KV，带热备 router；单卡可起 2–8 个引擎做开发。Awesome-LLM-Inference 增量，8 stars 很早期；和 llm-d #2889 动态 P/D、vLLM Elastic EP 同一条「拓扑运行时可调」线，看是否有人接
- open_rknpu2_lm_infer（`happyme531/open_rknpu2_lm_infer`）— 2026-10-21 — 不用瑞芯微闭源 RKLLM 用户态库、直接驱动 RK3588 NPU 的 LLM 引擎（Rust 上层 + C++ NPU 算子），Qwen3.5-4B 带 MTP 时 prefill/decode 都约为 RKLLM 1.3.1 的 2.5×/1.9×，支持前缀缓存与工具调用，计划接 DFlash/DSpark；边缘 NPU 也开始出现「绕开厂商 SDK」的社区引擎
- Gufo（r/LocalLLaMA，MIT）— 2026-10-21 — AMD Strix Halo 专用引擎（约一个月前发布），首篇博客讲「大统一内存、低带宽」下怎样缓存混合（attention + 线性）模型的状态；与 kyojin / Halogen 同属 Strix Halo 单芯片引擎谱系，先记着看博客系列
- AKV / Cache Engineering for Agents（arXiv:2610.28577）— 2026-10-21 — 让 agent 直接对自己的活跃 KV 做 drop / repos（改位置编码）而不是改写上下文，避免摘要式压缩触发重 prefill；指出同一 token 序列在不同 cache 操作历史下 KV 不同、前缀匹配不再足以判定可复用，配套 AKV serving 引擎对外无状态、内部管理有状态复用。看引擎侧是否出现「cache 操作历史」作为前缀键的一部分

- KVCompass（arXiv:2610.24179，Shiyi Ling 等，2026-10-16）— 2026-10-22 — 「互联网规模」前缀缓存共享的**发现平面**：同一模型跨地域多集群部署时，各区重复 prefill 同一批热门前缀；KVCompass 用最小完美哈希（MPH）把全量 KV 索引压到能整份复制进每个边缘节点的 DRAM，变长前缀查找变成本地常数时间读，再按「复用收益 × 负载 × 网络距离」选 worker；P99 TTFT 比基线低 1.3–14x，吞吐最高 4.7x。前缀缓存从集群内（LMCache / Mooncake / llm-d prefix-aware router）往跨区域走，看有没有引擎 / 路由层接
- LES / llama.cpp-omni（OpenBMB，Lookahead Expert Scheduling，r/LocalLLaMA 1xbmsgf）— 2026-10-22 — 手机端跑 35B-A3B MoE（MiniCPM-V 4.7）不剪专家、不改路由：预测下一层会用的专家、在当前层算的时候从 flash 预取，先算已就位的专家；配权重布局 + 混精量化 + DSpark 投机，iPhone 18 Pro Max 上 20.51 tok/s（基线 3.38，6.07x），专家权重小 26.7%、五项基准掉 0.16 分，低内存配置峰值约 3 GB；实现开源在 llama.cpp-omni。评论指出 Strata 的跨层专家预载是同一思路；「专家流式」从 PC（Strata / Janas / turbo-fieldfare）下探到手机，看 llama.cpp 主线是否吸收
- VocabX 词表专精（HF 博客 `Dharma-AI/vocabx-vocabulary-specialization`）— 2026-10-22 — 把推理成本优化做到 tokenizer 层：子词层按领域重切、多词层用 5 种 miner 把反复出现的行 / 表达式 / JSON 结构合成「宏 token」，两层共用一个**以 decode 代价为权重**的成本准则（生成一个 token = 一次完整前向，比读入贵得多）；生产中的 Qwen3-4B 葡语作文评分器输出 token 350→101，RTX 5090 + vLLM 500 请求实测成本 -77%，分数还涨（0.703→0.810）；Qwen3 / Llama-3.1 / Gemma-3 × 5 领域都优于参考方法。思路是「少生成」而不是「生成得快」，和投机解码正交；看是否有引擎 / 平台把词表替换做成部署选项
- HAWK（arXiv:2610.29873）— 2026-10-22 — GPU 做 prefill、NPU 做 decode 的**跨厂商** P/D 分离：NPU 侧按 tensor 布局预排的 RDMA 缓冲区让 KV 直传直用、免重排；在同等 SLO 下达到纯 GPU 方案的 92%，能效 1.26x、成本效率 1.72x。同日 llm-d #2897 / SGLang #45377 把 Intel XPU 也接进 P/D，「P/D 两端用不同硬件」从论文走向部署脚本，看 NIXL / Mooncake 是否出现跨厂商 KV 传输适配层
- UlaCache（arXiv:2610.29820）— 2026-10-22 — 面向稀疏注意力 serving 的 KV 管理：跨 GPU 池 + 可选 CPU 内存的**统一逻辑地址空间**，引擎按稳定逻辑引用分配 / 选择 KV、与物理位置解耦，DP / TP attention 共用一套分配与稀疏访问接口，共享 GPU 池用并行分桶 LRU（PB-LRU）做元数据更新与淘汰；开投机时 H200 上 1.16x（DP）/ 1.70x（TP），B300 上 1.73x / 2.51x。和 vLLM AuxOutput「indexer 选择回放」（#62915）、AKV 一样在解「稀疏选中的 KV 怎么长期可寻址」，看是否有引擎采用逻辑地址这一层

- rec（`recursive-oss/rec`）— 2026-10-23 — Recursive 给自家 Flint（40B-A2.5B）配的 Go 写专用引擎：只做 Apple Silicon（M4 Pro / M5 Pro / M5 Max，≥48GB）、单会话、4-bit 权重，自测 1K–252K 上下文 decode 为 llama.cpp 的 1.4–2.6x，Apache-2.0，10-21 建仓 149 stars。vLLM 10-21 刚发 Flint day-0，模型厂自带引擎（对照 DeepInfer / deepseek-recipe）从服务端延伸到本地端；看是否接入 pi / OpenCode 之外的 harness
- gr8（`kindlingai/gr8`）— 2026-10-23 — 从零写的 CUDA 引擎，把**完整** GLM-5.3（256 专家 + 稀疏注意力）跑在 3 / 4 / 6 台 DGX Spark（GB10，128GB）上：不依赖 vLLM / PyTorch / NCCL，ConnectX-7 双 rail RoCE v2，TP=3/4 用环形中继写免交换机；权重 EXL3 trellis 2.25–3.25 bpw，TP4 decode 51.7（代码）/ 32.5（散文）tok/s、冷 8K prefill 1315 tok/s，KV 池 485K–614K 上下文；MIT，38 stars。和 SparkInfer / TensorFold 同属「DGX Spark 集群自研引擎」线，看 NVIDIA 官方 8 节点方案出来后谁留下
- FlashMap（`al-jshen/flashmap`，arXiv:2610.24365）— 2026-10-23 — flow map 草稿器：一次前向从高斯噪声直接生成整块 K 个 token，与逐 token 独立预测的离散扩散草稿（DFlash）不同能建模块内依赖；Qwen3-8B 上最高 6x，草稿 475M–500M 参数，已接 SGLang 与 vLLM，MIT，32 stars。投机草稿器从「小 AR 模型 → 扩散块 → flow map」又进一步，看 DFlash2 / DSpark 阵营是否回应
- condor（`surya-koritala/condor`）— 2026-10-23 — 单张 12–16GB 消费卡 + 32–64GB RAM 跑 Qwen3.8-Flash-Next 180B 的自研引擎（引擎 BUSL 1.1）：热专家留 GPU、冷专家放 RAM 由 CPU 算 miss，按利用率给专家分配不同压缩精度，长 prompt 逐层处理，自带草稿头；RTX 4080S + 7950X3D 上 79–113 tok/s、KL 0.12–0.39，GSM8K 148–149/150。和 Strata / capy-flash / Xolotl 同谱系、29 stars，先记着看是否第三方复现

- gpu-unlock（`Zagitta/gpu-unlock`）— 2026-10-24 — Linux 内核模块：在 NVIDIA 驱动绑定之前经固件写 speed selector（SS0/SS1）解开 GeForce Ampere（GA102/103/104/106）上 FP16/BF16（FP32 累加）Tensor Core 的半速限制再做 FLR，不改驱动、不改硬件；3090 Ti 稠密 8192³ GEMM FP16 87→118、BF16 87→157、TF32 42→82 TFLOPS，GPL-2.0、约 800 stars。r/LocalLLaMA 一天四条帖实测 LLM 收益有限：3090 长上下文 prefill +16–30%、decode 仅 +1–5%（带宽受限），中国版 3080 20GB 也能解，40/50 系无。「消费卡算力解锁」是新品类，看 llama.cpp / Strata 这类消费卡引擎是否把它写进部署文档，以及 NVIDIA 是否在驱动侧封堵。**2026-10-27 进展**：r/LocalLLaMA 1xgaapw 的长帖讲清了原理：驱动会把 Booter 固件加载到 SEC2 上运行，而 Booter 有栈溢出（Jon Pry 2026-06「A Canary in the Crypto Mine」），利用它在 HS 模式下写 FULL_SPEED override。Ada 也已有实现（`JustAResearcher/gpu-unlock-ada`，4090 FP16/BF16 FP32 累加原始速率 165 → 331 TFLOPS），Turing 版是 `haohervchb/Turing-unlock`；消费级 Blackwell 的熔丝和 override 寄存器一样，但信任根换成了 FSP（RISC-V，ROM 启动，RSA-3K 验签），没有 Booter 可利用，所以解不开
- Virtual Head Attention（arXiv:2610.17959，`GuoxiaWang/VHA`，NeurIPS 2026，百度 PaddlePaddle 组）— 2026-10-24 — 解 GQA / MLA / MFA 的「KV 大小 × 训练+prefill FLOPs × 质量」三角：物理 query head 砍半，用近恒等的 Q Premix 在 KV 组内恢复虚拟 head 多样性、低秩残差的 Linear Postmix 融合 head 间特征；各规模都略胜 GQA（+0.05–0.81%），稠密规模 KV 比 GQA-8 少 4x、MoE 规模比 GQA-4 少 2x，训练 / prefill FLOPs -7.9%（1.7B, S=4096）。对 serving 是零成本 KV 收益，但要模型从头训；r/LocalLLaMA 浮出。看 Qwen4 / ERNIE 这类新模型是否采用，以及引擎侧是否出现 VHA 专用 attention kernel
- t-head/pla（`t-head/pla`，阿里平头哥公开仓）— 2026-10-24 — r/LocalLLaMA 发现 PR #12「feat(gdn): support Qwen4.0-Max prefill heads」，Qwen 4（9-22 云栖宣布四档含 27B 开放权重）的 GDN 引擎适配先于权重露面；另有 `IteraCompute/qwen4-27b-nvfp4` 在准备 Qwen4-27B NVFP4 发布。查证：pla 是平头哥 PPU（`ppu001` / `ppu0015`）上线性注意力 decode / prefill 的 PyTorch kernel 扩展库（GDN + KDA kernel，BSD-3，3 stars，v1.0.0 初次公开）——Qwen4.0-Max 用 GDN、且阿里自家 PPU 在做 day-0 kernel，是两条信息；看权重落地时 vLLM / SGLang 的 Qwen4 PR 是否引用它

- NVIDIA Flare（`NVIDIA/flare-local-inference`）— 2026-10-26 — NVIDIA 的本地推理服务器研究原型，只面向 SM120/SM121（RTX PRO 6000 Blackwell、DGX Spark）：构建期 Ignition 用 PyTorch + FlashInfer/b12x 调 kernel、捕获 CUDA graph 打成签名运行时包，服务期 Helios（Rust）无 Python；KV 与递归状态统一为会话状态、默认 FP8 KV、多台 Spark 经 ConnectX-7 做 TP。10-20 建仓 664★ Apache-2.0；论坛实测单请求比 vLLM 慢约 20%、并发更快。看它会不会变成 DGX Spark 的官方推荐栈
- PROMETHEVS（`Magnvs7/Promethevs`）— 2026-10-26 — 「compress-then-correct」：每 token 先用 2-bit 专家副本算，top-2 margin 小的 token 再用存好的修正平面还原原始 FP4 权重重算；RTX 3060 12GB + 64GB DDR4 跑满 510GB 的 DSV4.1-Flash-1017，与全模型一致率 98.3%（纯 2-bit 97.4%），热缓存 7.4 tok/s（全模型精确跑 2.14）。24★ CC-BY-4.0，信号弱，看是否有引擎采纳「按置信度选精度」
- Splash（`incoai/splash`）— 2026-10-26 — **重挂**（10-22 以「Gewell / Splash Engine」名义淘汰时没记仓库）：Apple Silicon 引擎，1,829★，1.4.0（10-20）专家 + PLE n-gram 表 SSD 流式、运行中 KV 溢写 SSD、1M 上下文，M5 Pro Flash-Next Q2 decode 95 tok/s；1.4.1（10-26）加 Flint，M5 Max 190 tok/s vs llama.cpp 89。社区 fork `dlync/splash-24gb` 让 24GB Air 30 → 49 tok/s
- AMD ROCm Infera（`AMD-AGI/Infera`）— 2026-10-26 — **漏记补挂**（2026-07 发布）：vLLM / SGLang / ATOM 之上的 SLA 感知服务网格（P/D 分离 + KV 感知路由 + KV 分层卸载），v0.3.1 于 10-26 发布；配套 AMD Infinity Context、`rocm-aic` 也未记录。和 llm-d / Dynamo 对位的 AMD 自家编排层，看是否被 llm-d 的 ROCm 路径引用
- DSpine（`tencent/dspine`，arXiv:2609.36173）— 2026-10-26 — 腾讯的 DFlash 家族并行草稿器（相邻层因果注入），vLLM #63704 今日开 PR：L20D 上 Qwen3-8B 接受长度 3.38 vs DFlash 2.44、257.8 vs 167.8 tok/s；仓库自报接受长度 7.83（DFlash2 7.55、DSpark 7.44）。看 SGLang / tokenspeed 是否跟进

- KV 内存安全 / 跨请求隔离（Cloudflare 博客 `kv-cache-exposure-remediation` + LMSYS `2026-10-26-cf-security`）— 2026-10-27 — Workers AI 上 GLM-5.3 的 prefill KV 池（681,280 token）小于宣称上下文（1,048,576），SGLang PD 分离下被拒请求换成 1-token 占位仍走完 KV 交接，decode 读到别人的旧页，8-27 至 9-9 共 155 条响应串话；修复散在 v0.5.20–0.5.22（#36988 / #38935 准入拒绝、deferred KV release 默认开、`--disaggregation-enable-kv-checksum` 传输校验、`--kv-canary`），后续草案 #46435 释放清零、Cloudflare 原型「每页带代际标签、decode 读前核对」（<1% 开销）。KV 页生命周期从性能问题变成多租户安全问题，看页标签是否进 SGLang / vLLM 主线、NIXL / MORI 侧是否跟进同类校验
- sFNX（`johnfink8/sfnx`）— 2026-10-27 — Strata 衍生、只服务 Qwen3.8-Flash-Next 的 CUDA 引擎，专做「3 张 PCIe V100、无 NVLink」：每层切三份（专家按 FF 宽度、GDN 按 value head、attention K/V 按位置轮转分块再合并、LM head 按词表），跨卡求和不走 NCCL，而是 CUDA graph 内 GPU 线程直接写下一张卡显存的自研环；UD-Q4_K_XL 代码编辑 367–382 tok/s、6 路各 262K 上下文并发 237.6 tok/s，2 卡也快于 Strata。10-26 建仓、10★、MIT。「非 2 的幂卡数 + PCIe」的张量并行思路，看是否被 Strata 系吸收

- Delta Inference Engine（`musicurgy/delta-inference-engine`）— 2026-10-28 — Strata → Xolotl → Delta 的第三代衍生：把 Xolotl（Linux）移植到 **Windows 原生、无 WSL**，一张 RTX 3090 + 192 GB DDR5 + NVMe 跑满 552B 的 DeepSeek-V4.1-Flash-1017 2-bit 专家版（nazeshinjite ds4 Q2 / ISTA GSQ-RCO / Unsloth UD 三家 GGUF 原文件直接用），41 tok/s、1M 上下文，与官方 API 下一个 token 一致率 90.2%（文本）/ 92.4%（代码数学）；128 GB 内存降到 33 tok/s。10-26 建仓、6★、MIT，一键 `.bat` 装环境+拉模型。消费级跑 500B 级 MoE 的门槛从 Linux 玩家降到 Windows 双击，看 Strata 主线是否吸收 Windows 路径
- molten（`zhangshuibai/molten`）— 2026-10-28 — 只服务 LiquidAI LFM2.5-24B-A2B（官方 MLX 4-bit 权重）的 Rust + Metal 单模型引擎，6 MB 单二进制、不依赖 Python / MLX / PyTorch；M5 Max 上 decode 305 tok/s（256 上下文）、128K 上下文仍 1.45–1.6x mlx-lm、1.3–1.5x llama.cpp，TTFT 也更短，MATH-500 / IFEval 与官方数字对齐。只支持 M5 系列。10-25 建仓、22★、Apache-2.0。和 rec（Flint）、sFNX（Flash-Next）同属「一个模型一个引擎」谱系，看是否扩到 LFM3
- OpenJet 多 agent 批量 decode（`L-Forster/open-jet`，r/LocalLLaMA 1xgs8hp）— 2026-10-28 — 10-11 记过的 open-jet megakernel 今天加了并发：一张 3090 上 4 个 coding agent 同时跑 Qwen3.8-27B Q4_K_M，每步把每个 agent 的下一 token + 2 个 MTP / prompt-lookup 草稿行叠成一批（4 agent = 12 行）过一遍权重，合计 256–288 tok/s（llama-server `--parallel 4` 为 72–80），单 agent 仍 117 tok/s；23K 上下文下下一请求首 token 0.2–0.5 s（llama-server 13.4 s），另一个 agent 在 20K prompt 处理期间仍有 9.5 tok/s（llama-server 0.6）。119★、AGPL-3.0。评论里 Strata 用户抱怨 Strata 并发基本串行、每个会话重读整个上下文，消费卡引擎的下一个比拼点可能是多会话并发
- Ubicloud `--tool-strict-level`（博客 `fixing-tool-call-accuracy-in-vllm`，HN 172⬆）— 2026-10-28 — Kimi K2.6 在 vLLM 0.28 上工具调用 schema 正确率只有 92%（25 次坏 2 次），换 vLLM 0.31 的 `--tool-strict-level` 用 XGrammar structural tag 做受限解码后到 100%；DeepSeek V4 Flash 同样受益。不是新项目，记的是「工具调用受限解码」从可选项变成生产默认的信号
- Kubernetes DRA 做 GPU+NIC PCIe 对齐（Red Hat 博客 `how-dra-can-improve-performance-of-distributed-llm-inference-workloads-with-rdma-and-sr-iov` + llm-d #2965 GKE DRANET overlay）— 2026-10-29 — discover 的 new_terms 撞出 `DRA`：Dynamic Resource Allocation 用 ResourceClaim 的 `matchAttribute: pcieRoot` 约束，让 GPU 和 SR-IOV VF 落在同一 PCIe root；ib_write_bw 对齐 194.6 vs 跨 NUMA 110 Gbit/s，Qwen3.8-27B llm-d PD 的 KV 传输 20.7 GB/s vs 9.6（2.15x）、56.8 vs 122.3 ms。同日 llm-d 的 GLM-5.3-Flash 宽 EP 指南在 GKE 上用 GPU DRA + DRANET 一 GPU 配一张 PCIe 配对 RDMA 网卡。PD 分离的"网络拓扑归属"从手工节点标签变成调度器约束，看 llm-d / Dynamo 的其它云 overlay 是否跟进
- 超融合 CephFS 共享 KV 层（llm-d `guides/hyperconverged-cephfs` + `recipes/storage/rook-cephfs`，#2681 已合入）— 2026-10-29 — vLLM `OffloadingConnector` + `TieringOffloadingSpec` 三层（HBM → 256 GiB CPU → CephFS），CephFS 用 GPU 节点自己的 NVMe 经 Rook 搭、单副本（KV 可重算），解决"每节点各自 NVMe 缓存、前缀跨副本不可见"的问题；3×8×H100 测过 4/8 副本。和 LMCache / Mooncake Store / PegaFlow 不同在于不引入新的 KV 服务，只用文件系统；看 tiered-prefix-cache 指南是否把它当标准后端

- llm-scaling-manager（llm-d #2973 提案，Workload Variant Autoscaler 的独立 fork，已发 v0.10.0/0.10.1）— 2026-10-30 — 「分析式」自动扩缩容：按单副本对当前请求形状的服务能力算副本数、所有模型联合决策并受总 GPU 预算约束、以 KEDA external scaler 接入；主张「队列形成前就扩」+ 热备池（上升期 p95 TTFT 5.2–8.8 s → 0.11–0.83 s）。提案要求把仓库搬进 llm-d org，观察是否被接纳
- PhOSv1（arXiv:2610.39999）— 2026-10-30 — 多模型 sleep-mode 自动扩缩的 GPU 上下文去重：vLLM / SGLang 的 sleep 让每个休眠模型常驻一份 CUDA 上下文 + kernel 二进制，模型数线性涨；PhOSv1 用 API remoting 把各引擎的 GPU 上下文托管到一个中心 daemon 共享，单机可休眠远多于现有引擎的模型数且 scale-up 时间不变。「model-as-a-service 多租户冷启动」方向的新一笔
- Rimuru（arXiv:2610.40305）— 2026-10-30 — 权重与 KV 共用一个页池的「弹性专家卸载」serving：memory views 让不同粒度的张量用各自页大小/页表解释同一块共享内存，大页对齐 + 多级分裂合并分配器；负载重时把专家卸出去换 KV 容量、负载轻时反向。和 kvcached / tokenspeed Host L2 都在打破「权重区 / KV 区固定边界」，观察有无开源
- H-Net 规模化（Cartesia 博客 `from-tokens-to-bytes-part-1`，HN 90⬆）— 2026-10-30 — 字节级端到端学习分块的层级网络：1 阶段对 BPE Transformer 1.28x 计算效率、代码域 2–3x；2 阶段 3.67B 用约 1T token 追平 SmolLM3-3B 的 11T。推理含义：每 7.6 字节一个位置 vs BPE 4.5，序列约短 40%，但 serving 栈没有现成的「动态分块 + 多级 KV」支持；观察是否有引擎跟进

- uzu + Weaver（`trymirai/uzu`，HF `trymirai/weaver`，arXiv:2607.06763）— 2026-10-31 — Mirai 的 Rust/Metal 引擎（3.1k★、MIT、Swift/Python/TS 绑定、OpenAI 兼容 server），新在「rollback-free tree verification」：DFlash 草稿器一次给出后 16 位的边缘分布，56.7M 的 Weaver 适配器从左到右挑出连贯路径并保留几条分支成树，目标模型一遍验证整棵树取最长同意路径；M5 MacBook Pro 上 Qwen3.5-9B 92–117 tok/s（llama.cpp 22.0 / MLX 25.1），每遍目标前向平均吐 7.5 token，越过约 29 tok/s 的带宽上限。「Trees from Marginals」是 DFlash 家族之外少见的草稿后处理思路，看 vLLM / SGLang 是否跟进
- QEngine（`bpx03/QEngine`，HF `bpx03/Qwen3.8-Flash-Next-QEngine`，r/LocalLLaMA 1xjx0ez）— 2026-10-31 — 只服务 Qwen3.8-27B INT4（v1.3.2 加 Flash-Next）的 C++/CUDA 单模型引擎，面向 3×RTX 3090 无 NVLink 的 TP；MTP 1–7 自适应草稿 + GPU 端 lookup 草稿、FP8 KV 池可归档到主机内存、32 路连续批处理；自称 1.2–2.8x vLLM 0.28 吞吐（8 并发 agent 负载 1080 vs 约 635 tok/s），今天 Reddit 帖 2×5090 上 Flash-Next 504 tok/s decode。PolyForm Noncommercial 许可、24★。和 Strata / Delta / molten 同属「一个模型一个引擎」谱系，但这条是多卡 TP 消费卡
- vram-lend（`TacoTakumi/vram-lend`）— 2026-10-31 — 「借显存」协议：serving 引擎清掉 GPU 上的专家缓存把显存交还驱动，借方用完归还，三个 HTTP 端点 `/vram/lend` `/vram/return` `/vram/state`；已有 Project Maya（GLM-5.3-Flash / DSv4.1）、Strata、llama.cpp（MoE 专家缓存）分支和 llama-swap 代理接入，借出 0.04–0.41 s、借出期间 prompt 吞吐仍有基线的 85–101%。只有 4★、10-24 建仓，但和 kvcached / Rimuru / PhOSv1 一起构成「打破引擎显存独占」这条线的消费级落点
- talus（`nsbradley88/talus-public`）— 2026-10-31 — Strata 的 Rust 分叉、只调 AMD Strix Halo（gfx1151）：主机和 server 改写成 Rust、ggml/llama.cpp 衍生的 HIP kernel，一台 128 GB 机器上常驻五个模型（Qwen3.8-27B / Flash-Next / GLM-5.3-Flash / MiMo-V2.6-Flash / Laguna-S-2.1），Qwen3.8-27B 编码 59.9 tok/s、32K 生成 34.3 tok/s；MIT、30★、10-28 建仓。Strata 谱系又多一支，看 Strata 0.2.9 的 Strix Halo 提速（prompt 1.8x）是否吸收
- NVIDIA AI Cluster Runtime / AICR（NVIDIA 博客 `build-a-validated-kubernetes-runtime-for-nvidia-dynamo`）— 2026-10-31 — 把 Dynamo 1.4.2 和它的依赖栈（GPU Operator 26.7.1、KAI Scheduler 0.16.9、Grove 0.1.0-alpha.13、NVIDIA GPU DRA 驱动、NVSentinel / NodeWright 节点健康、Prometheus、AgentGateway 1.5.0）打成验证过的 recipe，五步流程把基础设施验证和应用部署分开；Dynamo 默认不再用 NATS 做服务发现、KV 事件走 ZMQ 可接 Gateway API。和 llm-d 的 guides/overlays 是同一类「可复现推理栈」产物，看是否出独立仓库

- Betelgeuse（`Betelgeuse-AI/Betelgeuse`，r/LocalLLaMA 1xk8s6z / 1xkh2ns）— 2026-11-01 — llama.cpp 分叉（`bel-cli` / `bel-server`，MIT，58★），把消费级 MoE 引擎的内存下限再往下压：稠密张量常驻 GPU、有界 VRAM 专家槽池（约 5000 槽）、专家本体留 NVMe 走缓冲 I/O，中间加 8 GiB 主机 victim cache；68GB 的 Qwen3.8-Flash-Next GSQ-RCO IQ2_XS 在 RTX 3060 12GB + **16GB 单通道 DDR4**（12G cgroup）上 warm 22 tok/s（上游 llama.cpp mmap 1.47、Strata `--low-ram` 8.11），Q8_K_XL 8–12 tok/s。限制：`-c 512`、单上下文、只编 sm_86；作者称在给 llama.cpp 开上游 PR，并自述放弃了早先靠 gate pruning 刷速度的原型。Strata 要 46–64GB RAM，这是「16GB 内存档」第一个能用的；看上游 PR 与 32GB 上 Q3/Q4 复现
- WebAI（Opera 提案的 Web 标准，Opera One 2026-10-27 早期访问；r/LocalLLaMA 1xk70qu）— 2026-11-01 — 让网站 / 扩展通过浏览器调用**本机**模型（Gemma 系 + Mac 上 Apple 基础模型），默认关闭、按站点授权、不绑定单一供应商；报道称 Google / Microsoft 参与。不是推理引擎，但若成标准就是端侧推理的新分发口（对照 Chrome Prompt API / WebNN / ML Drift），看 Chromium 侧是否跟进、后端是 llama.cpp / MediaPipe 还是 ML Drift

- tandem.cpp（`ewhacc/tandem.cpp`，r/LocalLLaMA 1xldent）— 2026-11-02 — 不是分叉而是 llama.cpp 补丁集（基于 `f5222f25c`，11-01 建仓，5★，CUDA sm_89/sm_120）：专家常驻主机内存、剩余显存全做专家缓存，未命中专家按实测 CPU/PCIe 速度在 CPU 现算与上传之间分（沿用 Strata 规则），**默认精确模式**（每个路由专家都算）。4090 + 64GB DDR4 跑 Flash-Next IQ3_S+MTP 97.3 tok/s（llama.cpp 29.8、Strata 精确 103.6 / tail-skip 127.1），任意放不进显存的 MoE 1.4–2.1x。值得跟：是 Strata 式卸载第一次以「任意 MoE + 精确」形态回流 llama.cpp 生态；盯它会不会被 ggml-org 吸收、以及和原生 `--moe-cache-mib` 的差异。
- 会话级 KV splice + prompt 阶段 resident-only routing（Strata DeepSeek 引擎补丁分支，r/LocalLLaMA 1xljdnj，仅 HIP gfx1201）— 2026-11-02 — agent 系统提示里的日期/路径/随机 ID 让前缀缓存每会话必 miss；补丁把新 prompt 与已存对话按行对齐、剪掉过期行（下移缓存行、旋转窗口环、记 RoPE 间隙）只读变化行；prompt 阶段只路由到已在 VRAM/RAM 的专家（1.2K prompt 原要从 SSD 流 58 GB）。DSv4.1 Flash 会话首 token 100 s → 约 5 s。承认近似、无正式评测。没有独立仓库链接，先按术语记；若进 Strata 主线或出仓再提。
- rank-64 key sketch 稀疏注意力补丁（叠在 HyperQwen `ce9615c` 上，r/LocalLLaMA 1xlk43x）— 2026-11-02 — 全量 KV（int4）留系统内存，每层每步用 rank-64 sketch 给所有 token 打分、取约 2K 行打包喂现成 int8 attention kernel，只有选中行过 PCIe；含 vLLM 稠密/稀疏按步切换补丁、内存 KV 层（前缀缓存 + 循环状态 checkpoint）、调度修复。Qwen3.8-27B W4A16 + MTP-7 在 3090 Ti + 3090 上 8×250K 总 545–790 tok/s、250K 召回 31/32。本质是给稠密模型外挂 DSA/QSA，不重训。仓库链接未在帖子正文给出，先记术语。

- Latent Sparse Attention / LSA（`Prefrontal-AI/latent-sparse-attention`，arXiv:2610.42147，r/LocalLLaMA 1xmbj0v）— 2026-11-03 — 亚二次稀疏注意力（可直接稀疏化现成模型，也可只用 next-token loss 原生训练），以 SGLang 插件形式发布（自带加了 context parallel / 长上下文支持的 SGLang 分叉）：Qwen3.8-27B 在 10M token 上单层 attention prefill 72.4x、decode 42.5x（对比 full attention），GLM-5.3-Flash 上比其原生稀疏注意力再快 22.7x / 4.6x；kernel、论文、集成全开源，看是否进 SGLang 主线
- HALOps（`PaddlePaddle/HALOps`）— 2026-11-03 — 文心（ERNIE）团队专为 Blackwell SM100 写的推理算子库（CUTLASS/CuTe，直接用 tcgen05 / TMEM / TMA，覆盖 MXFP8 / NVFP4 / MXFP4 block-scaled GEMM、MoE、MLA），同一作者同日给 vLLM #65099 和 SGLang #47853 提了 opt-in `--linear-backend halops` MXFP8 后端；国内团队的 kernel 库被两大引擎同时接入，跟进合入情况

- LeanSparse（arXiv:2611.04671，基于 SGLang）— 2026-11-04 — 原生稀疏注意力模型（DSV4-Flash）的 serving 内存系统：prefill 用两块可复用 GPU buffer 逐层流式载入历史、与计算重叠；decode 先在压缩表示上粗筛候选、只对候选取回原始 indexer key 精排，indexer key 和 KV 分开缓存。950K 上下文比 HiSparse 并发 2.95x、decode 吞吐 2.14x，TTFT 中位 21.6 s → 0.6 s。现有 KV 卸载把 indexer key 全留 GPU，这是第一篇把「indexer 本身也卸载」做成系统的；未见代码，看是否进 SGLang HiSparse 主线（vLLM #65607 也在动 HiSparse）
- ExactLoop / looped 模型 serving（arXiv:2611.05150）— 2026-11-04 — 第一篇专讲 looped LM（Ouro、Huginn-0125）怎么 serve 的系统论文：每 token 5689 个小 kernel 才是瓶颈（合并 loop 提交只有 0.99x），在舍入栅栏后面融合 1.11–1.59x 且 1014/1014 bitwise 一致；Huginn 默认配置 1.77–3.16x，PD 分离下最高 3.3x，按「是否 bitwise 一致 / 需要精度检查」给每个优化分级。同日 LoopVQ（arXiv:2611.05304）指出 looped 模型 KV 随 loop 步数线性涨、沿 loop 轴高度冗余，做亚 1-bit KV 量化。looped 架构已知，**serving 侧**今天是第一次成形；论文没给引擎名，看是否开源、主流引擎是否加 loop 维 KV
- workload-static OCS（arXiv:2611.05104，GXNET 仿真器）— 2026-11-04 — 观察：给定模型部署和并行方式，decode 的集合通信结构是固定的，所以 scale-up 网络可以用光路交换、每次部署配置一次光路，配合拓扑感知的 collective 调度把空闲端口变成更少的通信阶段或更高带宽。576 卡域、5T MoE、5M 上下文下比 4:1 收敛的电分组交换交互性 +65%、能效 +119%。纯仿真（GXNET 图仿真 + flit 级网络模型），但是「推理专用 scale-up 网络」这条线第一次具体到光交换，和 NVL72/576 路线对照着看
- Maru（`xcena-dev/maru`，PyTorch 博客 KVCache Meetup Korea 回顾）— 2026-11-04 — CXL 创业公司 XCENA 开源的 KV cache 存储引擎（Apache-2.0，67★，2026-03 建仓、今天仍在 push）：接 CXL 交换机的节点直接在 CXL 共享内存里读写 KV、组件之间只传几十字节元数据（「不搬数据、共享内存」），没有 CXL 的 GPU 节点用 `remote_cxl` 后端经单边 RDMA 读内存节点上的 CXL 内存。和 TraCT（CXL 做 rack 级 KV 传输底座）同一路线，但这是可用的开源实现；看是否出 vLLM / LMCache connector 和实测数字

- Kinference（`Kinference-AI/kinference`，Buoyant，vLLM 博客 2026-11-04）— 2026-11-05 — Linkerd 团队做的 vLLM + K8s 推理控制面（Apache-2.0）：token 级限流、按租户记用量与成本、KV-cache-aware 负载均衡（看 GPU 队列和缓存内容）、声明式路由策略，走 Gateway API CRD；称比 kube-proxy 中位 TTFT 降 95%、共享前缀 goodput 7.4x。和 llm-d router / Gateway API Inference Extension 正面重叠，看是否出 SGLang 后端、和 llm-d 的取舍
- Together Compiler / Polymorphic Inference（Together AI 博客 2026-11-04，闭源）— 2026-11-05 — 「持续编译」：引擎常驻、热加载候选 forward pass（启动 467 s → 9 s），多 agent 经留言板并行搜优化，24 小时内把新开源模型调到最高 2.6x（标题 3.7x），InferenceX 上 DSv4.1-Flash 1205 TPS。闭源，作为 Kernel Autoresearch 线的生产化样本跟，看是否有开源组件或被 InferenceX 复测
- mlxcel（`lablup/mlxcel`，Lablup，AMD Advancing AI Seoul 2026-11-04 演讲）— 2026-11-05 — Rust 控制面 + C kernel、建在 MLX 上的统一内存引擎（MIT），请求路径无 Python；后端 Metal / CUDA / ROCm（v0.8 beta），面向 Strix Halo 这类 96 GiB 统一内存机器，Gemma 4 31B prefill 315 tok/s（llama.cpp Vulkan 260），decode 和 llama.cpp 持平，MoE 带宽利用率还低。和 Strata / talus 抢同一块 Strix Halo 市场，看 MoE decode 能否追上
- GPUWorks（`flitai-io/gpuworks`，Show HN 2026-11-05）— 2026-11-05 — 40 MB 单二进制（Go + SQLite）的 GPU 集群管理 / MaaS，不要 K8s 直接编排 vLLM / SGLang，异构卡（NVIDIA / AMD / 昇腾 / 平头哥 PPU / 海光 DCU / Apple）混一个集群，自带 392 个模型 1235 份按卡型验证过的启动参数，支持 PD 分离。定位和 GPUStack 重叠，新在极简部署 + 国产卡覆盖，看是否持续发版

- ROCm InferaSim（`AMD-AGI/Infera`）— 2026-11-07 — AMD 11-06 发布 serving 性能预测工具：少量实测 anchor 加解析迁移与离散事件仿真，覆盖并行、PD、投机与 KV offload；MI355X 上 9.1 GPU-hours 的 11 个 anchor 覆盖实测需 204 GPU-hours 的 226 配置，TPOT 中位误差 8.1%；跟进 InferenceX 外部复测。来源：https://rocm.blogs.amd.com/software-tools-optimization/inferasim/README.html
- XLA Serving Engine / XSE（`openxla/xla-serving`）— 2026-11-07 — Google 11-05 开源 C++ / PJRT runtime，把 JAX 计算以 StableHLO + Orbax 封装成 XLA SavedModel，主攻短请求、embedding/推荐等单次前向；明确不替代长上下文自回归引擎。跟进 AOT 与 TorchTPU 接入。来源：https://opensource.googleblog.com/2026/11/supercharging-xla-inference-xla-serving-engine.html
- ZML / llmd（https://zml.ai/posts/）— 2026-11-07 — 补齐既有多后端推理引擎的发布源，非新项目；11-06 版本加入 Llama/Gemma 4 异步调度 beta、Llama DP beta 和 NVIDIA CuTe / AMD Fly 的 GDN kernel，适合持续比较跨硬件 serving；暂不提升 tracked。

- Saber（`GGZ14/saber-engine`，r/LocalLLaMA 1xpicjz）— 2026-11-07 — 新公开的 Rust / HIP RDNA4 专用引擎，面向 R9700 的 Qwen3.8-27B / Flash-Next；代码库当前仅 TP1/2（帖子说 TP4，与 README 不一致），DFlash2 + 预打包权重 + kernel code objects。README 双 R9700、210W/card 下约 229 tok/s；帖子峰值 316 tok/s 不能直接混比，待质量基准和第三方复现，不提升 tracked。来源：https://github.com/GGZ14/saber-engine

- KVGuard（`compsec-snu/kvguard`，SNU CompSec 11-05 博客）— 2026-11-07 — KV cache sanitizer：用 shadow 元数据跟踪 block 请求归属与已写 entry，在 attention 读路径检查越权/未初始化读取；作者复现 SGLang 0.5.19 泄漏时捕获 4095 次未初始化读取。新的 serving 内存正确性工具线，跟进开销与多后端覆盖。来源：https://compsec.snu.ac.kr/blog/kvguard

- ZYFA（`Zyphra/zyfa`）— 2026-11-08 — Zyphra 11-05 发布 MI355X FP8/BF16 causal prefill kernel；真实激活稳态测得相对 AITER 1.16–1.76x，仅等长 prefill，不支持 decode/paged KV。跟进变长与服务栈接入。来源：https://www.zyphra.com/our-work/zyfa
- HELIX（arXiv:2611.06513）— 2026-11-08 — 11-04 论文，基于 vLLM 的算子级异构划分，用通信成本、内存与算子覆盖约束自动放置子图；拓源补录，非今日首发。跟进公开代码与真实异构硬件复测。来源：https://arxiv.org/abs/2611.06513

- Caminus（`jdominick05/caminus`）— 2026-11-09 — 11-08 社区发布 0.2.0 的 RDNA3 自研 HIP / persistent-kernel MoE 引擎，单/双 RX 7900，作者短上下文实测快于 llama.cpp；仅一台机器验证、早期测试软件，跟进多机复现与质量门槛。来源：https://github.com/jdominick05/caminus
- TrnRT（`RunanywhereAI/trnrt`）— 2026-11-09 — 11-04 技术文、11-08 首发 v0.1.0 的 Trainium2 GLM-5.3-Flash 专用引擎，NKI 层级 megakernel + 两级 prefix cache；AgentX 自测约 95% token 为缓存输入、未跑同 trace GPU 对照和任务精度，跟进公开构建与外部复现。来源：https://runanywhere.ai/blog/glm-5-3-flash-trainium2-nki-megakernels

- Flide（`OmniJev/Flide`，arXiv:2610.42148）— 2026-11-09 — HN 首次发现，10-24 建仓，11-09 0.1.9/0.1.10 加决策模型家族与批量请求；exact state forking 共享上下文、每个问题独立读出，避免拼题改变分数。跟进对 batch-invariant 与逐题参考的一致性验证，性能为 H200 作者自测。来源：https://github.com/OmniJev/Flide

- Multi-layer Indexer / MLI（`ArjunKrishnak/dsa-multi-layer-indexer`，arXiv:2611.03768）— 2026-11-10 — 11-02 论文，本轮搜索补源；让当前层消费前一个 indexer 的选择，以第二 CUDA stream 重叠 DSA 索引扫描与 attention，可叠加 IndexCache。SGLang 0.5.16 overlay，8×H200/TP8/单请求作者测试，精度非逐位等价；跟进主线与并发实测。来源：https://github.com/ArjunKrishnak/dsa-multi-layer-indexer
- clap.cpp（`gorse-io/clap.cpp`）— 2026-11-10 — 11-09 Show HN 发现，10-29 首发、10-31 v0.1.1，非今日发布；C++/ggml 音频 embedding runtime，覆盖 CLAP/MuQ/CLaMP3/MERT、GGUF 与多语言绑定，补足本地音频检索推理源。当前仅个位数 stars，观察工程成熟度，不提升 tracked。来源：https://github.com/gorse-io/clap.cpp

- llama-modchip（`synchopate/llama-modchip`）— 2026-11-10 — 11-04 v2.4.0、11-08 HN 出现，本轮搜索补源；llama.cpp 补丁加自定义 Fractal-64 tensor，作者称 284B DeepSeek-V4-Flash 可驻留约 58 GiB CPU RAM。需区分约 9–10 tok/s 的作者所谓 lossless decode 与 11.5–14.7 的 PVS/剪枝档；模型量化本身有损，质量仅低比特基线对照，不采信泛化“无损”。来源：https://github.com/synchopate/llama-modchip

- MoEShift（`davide-troiani/moeshift`）— 2026-11-10 — 10-21 建仓的 Apple Silicon MoE SSD runtime，本轮 r/LocalLLaMA 新见 M4 Pro/M5 Pro 作者三次中位数对照；基于 llama.cpp-omni 的 LES 专家调度与有界缓存。24GB M5 Pro、76GB IQ3_XXS 文件约 8.5GB 峰值进程内存、短 decode 14.69 tok/s，非权重全装入 RAM；alpha、单请求，观察长上下文与第三方复现。来源：https://github.com/davide-troiani/moeshift

- Kinetic（`Veloresearch/kinetic`）— 2026-11-12 — 11-10 新公开的 Rust GGUF 引擎，CPU/CUDA/Vulkan，默认精确投机解码与可持久化 recurrent 状态缓存；Zero Wait 在用户输入时提前 prefill，不能将按回车后的 0.13s 当整体 prefill 耗时。作者单机结果，观察第三方精度和吞吐复测，不提升 tracked。来源：https://github.com/Veloresearch/kinetic
- Jacq（`ImpossibleComputing/jacq`）— 2026-11-12 — 本轮 novelty 搜索发现的模型/kernel DSL → CUDA runtime 与权重导出器；opt-in KIVI 集成固定 vLLM 0.8.5，11-03 单 RTX4090/14B 的七条 completion 对齐仅证明有限样本，未测并发与性能。观察生成 kernel 的服务验证，不提升 tracked。来源：https://github.com/ImpossibleComputing/jacq

- NVIDIA Snapshot（`ai-dynamo/snapshot`）— 2026-11-12 — 11-10 技术博客公开 CPU+GPU 已初始化进程的 K8s checkpoint/restore，跨节点要求同 GPU 型号与驱动，单节点多卡；B200/VAST NFS 自测 3.6–42.7s，排除镜像与资源供给且 checkpoint 前释放 KV。观察兼容矩阵和大模型弹性实践。来源：https://github.com/ai-dynamo/snapshot
- tritify（`pelloran-inc/tritify`，arXiv:2611.13730）— 2026-11-12 — 11-10 论文，runtime 全整数前向，用逐位一致跨 CPU/GPU/多机切分推理；作者明确不声称单设备加速，也没有对恶意服务器的完整保证。新的可复现分布式 runtime 线，观察性能与外部复测。来源：https://github.com/pelloran-inc/tritify

- MACaQ（`huawei-csl/MACaQ`，arXiv:2611.10649）— 2026-11-12 — 11-07 论文、今日社区讨论发现；layer-local Hadamard + Hessian-aware FP4 code refinement，覆盖 GGUF 和 vLLM W4A4。完整 activation-transform 路径使用 bundled runtime，MACaQ-R 原格式 code refinement 可用标准 llama.cpp，二者不能混说；观察任务级质量与引擎主线集成。来源：https://github.com/huawei-csl/MACaQ

- SGLang-Neuron（`sgl-project/sglang-neuron`）— 2026-11-13 — 11-12 v0.1.0 public preview：Trainium 的 out-of-tree serving 插件，异步执行、NKI whole-step megakernel、NIXL/EFA PD 与分层 KV；README 固定 SGLang commit，部分博客模型覆盖宽于当前 README，跟进发布兼容矩阵与外部复测。来源：https://github.com/sgl-project/sglang-neuron

- LazyWeights（arXiv:2611.17108）— 2026-11-13 — 11-12 论文：对量化码做 Huffman 压缩，在 DRAM/L2 之间放专用解码单元以保持 GPU kernel 不变；解码器有 FPGA 逐位验证，Jetson 收益包含硬件设计假设，不是纯软件即装即用。来源：https://arxiv.org/abs/2611.17108
- Optical Broadcast Memory / OBM（arXiv:2611.17097）— 2026-11-13 — 11-12 论文：集中内存经分层光纤持续广播权重、计算节点被动接收，改变多副本重复存权重的成本；8 万加速器规模为论文评估，待原型与可变负载验证。来源：https://arxiv.org/abs/2611.17097
- MOSCA（FlashInfer #9400）— 2026-11-13 — NVIDIA kernel 优化项目首次以 experimental MegaMoE backend 进入 FlashInfer 提案：8×B200 的 DSV4-Pro FP8×FP4、显式 opt-in、记录 kernel 血缘及已验证配置；当前 Open，观察合入和新增算子，暂不提升 tracked。来源：https://github.com/flashinfer-ai/flashinfer/pull/9400

- inferlab（`oren40/inferlab`）— 2026-11-14 — 11-12 建仓、11-13 社区发布的单 GPU Blackwell 跨引擎评测工具，把 TTFT/吞吐/显存与量化 PPL、任务回归同记；当前只有合成服务自检，硬件结果表仍为空，暂不提升 tracked。来源：https://github.com/oren40/inferlab

- Tokspur（`san-digital/tokspur`）— 2026-11-15 — 11-10 社区公开、本轮 novelty 搜索补获；面向 M5 Max 40 核 GPU/128GB/macOS 27 的 Qwen3.8 Flash-Next Metal/MTP 专用引擎，Pack v3 重排权重并提供 OpenAI API；适用矩阵窄，3x 宣传未见独立复测，先观察不提升 tracked。来源：https://github.com/san-digital/tokspur

- tiny-voca（`n4ze3m/tiny-voca`）— 2026-11-15 — 11-14 作者社区公开的 4.5M 英语双声线 TTS；source-filter 合成替代 neural vocoder，可在 ONNX/浏览器部署，作者称四 CPU 线程约 70x 实时，未做自然度听测，先观察。来源：https://github.com/n4ze3m/tiny-voca
- LLVQ / Tetra（`pjmalandrino/llvq`）— 2026-11-15 — 8 月既有项目，本轮社区新结果为 Qwen3 4/8/14B 约 2.7 bpw 的 lattice CUDA decoder；质量以 sealed file 的 dense reconstruction 评估，速度较 IQ2_S 有代价，观察任务级质量与实际驻留显存，不作今日首发。来源：https://github.com/pjmalandrino/llvq

## 已提升 / 已淘汰（留痕）

- Spotlight（Percepta）— 2026-10-03 — 新架构：替换 attention 为「每 token 只读写恒定个数记忆单元」的无限外部记忆，知识/技能增长不改权重、算力不随记忆规模涨；若落地，serving 侧会多出一类「大容量可写记忆」的存储与检索负载，先观察是否开源/有论文；dropped 2026-11-13 — 观察超过 30 天，日报公开源监测未捕获后续实质产物；保留术语基线，后续有新证据再收录。
- MetaInfer（`HuangPuStar/MetaInfer`，Baseten 博客 2026-10-02）— 2026-10-07 — 用 coding agent（Claude/Codex/Pi）+ skills 为「指定模型×硬件×并行×量化」从零生成专用推理引擎；Baseten 的 VibeQwen 在 B200 上 Qwen3.6-35B 单流 decode 1792 vs vLLM 943 tok/s、TTFT 12 vs 28ms；「agent 生成单模型引擎」路线（与 Strata/ds4 手写单模型引擎对照），看是否有第三方复现；dropped 2026-11-13 — 观察超过 30 天，日报公开源监测未捕获后续实质产物；保留术语基线，后续有新证据再收录。

> 提升：`- <源> — promoted <日期> — 已加入 repos.json tracked`
> 淘汰：`- <源> — dropped <日期> — <为什么不跟了>`

- Miles（`radixark/miles`）— promoted 2026-11-29 — 已加入 `repos.json` 的 `tracked`，跟踪 PR 和 Release。2026-08-08 起观察 SGLang rollout、Day-0 模型支持及 MXFP8/NVFP4 RL。
- LMDeploy（`InternLM/lmdeploy`）— promoted 2026-08-07 — 已在 repos.json tracked 中
- DeepJIT（`deepseek-ai/DeepJIT`）— promoted 2026-09-22 — org-watch 自动进 repos.json tracked；header-only C++20 JIT 运行时，CUDA + 昇腾 NPU 双后端，DeepGEMM 全部 kernel 经它运行时编译
- DeepSelect（`deepseek-ai/DeepSelect`）— promoted 2026-09-22 — org-watch 自动进 repos.json tracked；DSA（V3.2/V4/V4.1）TopK + 采样器 kernel，比 torch.topk 快 2–20x
- DeepGEMM-Ascend / DeepEP-Ascend（`deepseek-ai/DeepGEMM-Ascend`、`deepseek-ai/DeepEP-Ascend`）— promoted 2026-10-01 — org-watch 自动进 repos.json tracked；DeepSeek 算子栈的昇腾 950 分支，与 FlashMLA/DeepSelect 950 版同日落地
- Strata（`Niko1221/Strata`）— promoted 2026-10-11 — 已加入 repos.json tracked（releases-only，PR 不抓）；2026-10-03 起 r/LocalLLaMA 连续出现，10-10 有 Basalt fork、10-11 有 strata-mlx（MLX 移植）、Strata-DualGPU 和 RTX PRO 6000 实测，21k stars，3 天发了 5 个 release（v0.1.40.2→v0.1.42）
- Basalt（`jesdga95/basalt`）— promoted 2026-11-04 — 已加入 repos.json tracked（releases-only，PR 不抓，和 Strata 同档）；2026-10-10 挂入，r/LocalLLaMA 10-10 / 10-24 / 11-01 / 11-04 四次出料，一周 3 个 release（v0.1.0 10-29 → v0.2.0 11-01 → v0.2.1 11-04），524★。v0.2.x 把质量对照改成 llama.cpp BF16 参考（同 Q8_0 权重 KLD 0.0200 vs llama.cpp 0.0325）、新增 NVFP4-DQ8 包，`.basalt` 格式升到 v2。原候选记录：Strata 的 Blackwell 专用 fork，只跑 Qwen3.8-Flash-Next：5090+5060 Ti 异构双卡 665 tok/s 结构化 / 354 prose（2.6x Strata）、8 路并发、为低比特量化微调 MTP 头、权重重打包为单文件 .basalt；同时被评论质疑「vibe 写的引擎靠激活/KV 量化换速度」——单模型引擎路线开始出现 fork 链与质量争议，Strata 线持续跟。**2026-10-24 进展**：Basalt 作者在 r/LocalLLaMA 发七引擎横评（单张 5090 400W + 128GB RAM，同一 NVFP4 checkpoint，7 条 greedy 冷启动）：decode struct/conv/prose Basalt 354/188/180、Infernix 349/170/163、capy-flash 292/165/152、Strata 204/146/123、ninfer-ext 140/101/95、llama.cpp 39（MTP 关）；200K 深度 prefill Basalt 8609 vs Strata 4245 vs llama.cpp 1257 tok/s。利益相关、无质量基准，评论反复要求配 KL/任务分；Infernix（`wallawalla47/infernix`）跟 Basalt 基本并列，是第二个值得盯的。**2026-11-01 进展**：Basalt 作者回应质量质疑，把两个「速度 flag」做成 opt-in 并量化代价（5090+5060 Ti，Flash-Next，对 llama.cpp Q8 参考）：routing bias（把路由推向已在 GPU 的专家）+ tail skip（低位专家不在 GPU 就跳过）按「其他引擎默认值」开启时，Q8_0 KLD 0.031 → 0.401、top-1 一致 94.1 → 79.4%，**比精确 IQ3_XXS（0.243 / 84.0%）还差**，NVFP4 0.068 → 0.348；任务分 Ladders -1.6 / Facts -1.5；极端值（bias 16、skip ≥1）KLD 1.6。Strata 作者评论称自家已关掉同类 hack。结论：量化精度不是消费级引擎质量的主要变量，引擎默认 hack 才是
- Project Maya（`mw00/project-maya`）— promoted 2026-11-05 — 已加入 repos.json tracked（releases-only，PR 不抓，和 Strata / Basalt 同档）；2026-10-12 挂入，日报 10-12 / 10-24 / 10-26 / 10-31 / 11-01 / 11-04 / 11-05 七次出料（r/LocalLLaMA 实测帖 + vram-lend 接入），2,529★、MIT，v1.1.45 → v1.1.54 五天十个 release；发版很密，日报只挑有实质变化的版本写
- Eval-infra（Braintrust / Judgment Labs / Bigspin.ai）— dropped 2026-10-15 — 2026-07-12 挂入后 90 天无料，且属推理下游的 eval 层，不在本 agent 的推理栈范围
- OmniRoute（`diegosouzapw/OmniRoute`）— dropped 2026-10-15 — 2026-07-13 挂入后无料，应用层 AI 网关，不是推理基建
- ParoQuant（`z-lab/paroquant`）— dropped 2026-10-15 — 2026-07-14 挂入后 90 天无后续（无引擎接入、无新版本），单篇量化方法
- TurboQuant+（llama.cpp Discussion）— dropped 2026-10-15 — 2026-07-14 挂入后无合入上游迹象，90 天无料
- BanaServe（SP&E 2026）— dropped 2026-10-15 — 期刊单篇，2026-07-14 挂入后无开源/后续
- parallax（`GradientHQ/parallax`）— dropped 2026-10-15 — 仓库最后 push 停在 2026-07-01（discover rising 实测），2026-08-08 挂入后无料
- DeepSeek-Reasonix（`esengine/DeepSeek-Reasonix`）— dropped 2026-10-15 — 应用层 coding agent，2026-08-08 挂入后未再出现「按缓存特性反向设计」的同类信号
- Aphrodite Engine（`aphrodite-engine/aphrodite-engine`，现名 `dphnAI/sonar`）— dropped 2026-10-16 — 2026-07-12 挂入，96 天内日报从未出料；discover rising 显示 sonar 最后 push 在 2026-09-11
- Modular MAX / BentoML — dropped 2026-10-16 — 2026-07-12 挂入，96 天无实质料（BentoML 只以成名老仓身份出现在 rising），不再算「起势」。**2026-10-24 补记**：MAX 10-22 转 source-available（kernel / Python API / 模型 Apache-2.0，编译器内部 / 运行时 / 硬件后端走 MAX License：任意硬件免费可商用，但禁止拿源码喂 AI 做重实现、托管推理服务须标「Modular Accelerated」、不许分发修改版）。是实质动作但不是开源，老项目不重新挂候选，有引擎接入信号再说
- Bessemer「AI Infrastructure Roadmap」— dropped 2026-10-16 — 2026-07-12 挂入后无新版，VC 季度报告不是持续出料源
- kvcached（`ovg-project/kvcached`）— dropped 2026-10-18 — 2026-07-13 挂入，日报（2026-09-22 起 18 期）从未出料，只以老仓身份反复出现在 discover rising
- HF Kernels Hub（huggingface_hub）— dropped 2026-10-18 — 2026-07-14 挂入，18 期日报无料，kernel 分发没有出现新的引擎接入信号
- MTPLX（`youssofal/MTPLX`）— dropped 2026-10-18 — 2026-08-08 挂入，18 期日报无料，只出现在 rising；Apple Silicon MTP 投机这条线已由 Strata/MLX 系覆盖
- kvpress（`NVIDIA/kvpress`）— dropped 2026-10-18 — 2026-08-08 挂入，18 期日报无料，KV 压缩方法库只在 rising 出现
- HPC-Ops（`Tencent/hpc-ops`）— dropped 2026-10-18 — 2026-08-08 挂入，18 期日报无料
- Agentic workflow-aware serving 子领域（Helium/Nalar/Cortex/HexAGenT/Pythia）— dropped 2026-10-19 — 2026-07-13 挂入，20 期日报（2026-09-22 起）一次都没出料；agent 负载相关的信号实际来自引擎侧（session 前缀索引、会话续接、DLite 这类 agent 投机），已被核心盘覆盖
- llm-d-kv-cache（`llm-d/llm-d-kv-cache`）— dropped 2026-10-20 — llm-d v1.0.0 release notes 写明已并入 `llm-d-router`（旧库只为迁移暂留），不再是独立的源，由 tracked 里的 `llm-d/llm-d` 覆盖
- DeepInfer（`deepseek-ai/DeepInfer`）— promoted 2026-10-21 — org-watch 自动进 repos.json tracked；DeepSeek 生产推理框架开源版（最初基于 vLLM，目前只支持 DeepSeek-V4.1-Flash、SM100 / 昇腾 950，离线推理，不含 KV cache 系统、PD 分离胶水和 DP 负载均衡），10-16 建仓、10-20 公开，10-21 已 15.7k stars，两天内 92 个 PR 几乎全来自社区移植（SM90 / 昇腾 910 / MPS / Biren / XPU / Vulkan），维护者已明确拒收 SM90 移植
- xllm（`xLLM-AI/xllm`）/ rtp-llm（`alibaba/rtp-llm`）— dropped 2026-10-21 — 2026-08-08 挂入（74 天），2026-09-22 起的日报一次都没出料，xllm 只以老仓身份出现在 discover rising；国产卡适配的信号实际来自 DeepInfer / DeepSeek 算子仓的昇腾、壁仞、MUSA 移植
- VibeServe（`uw-syfi/vibe-serve`，arXiv:2605.06068） — dropped 2026-10-22 — 2026-09-22 挂入满 30 天，2026-09-23 起的日报一次都没出料
- BaseRT（arXiv:2607.00501 / 2607.19438） — dropped 2026-10-22 — 2026-09-22 挂入满 30 天，2026-09-23 起的日报一次都没出料
- ANEForge（`sbryngelson/ANEForge`） — dropped 2026-10-22 — 2026-09-22 挂入满 30 天，2026-09-23 起的日报一次都没出料
- Gewell / Splash Engine — dropped 2026-10-22 — 2026-09-22 挂入满 30 天，2026-09-23 起的日报一次都没出料。**2026-10-26 补记**：实为 `incoai/splash`（1,829★，持续发版），已按新名重挂候选
- unalloc（arXiv:2609.24991） — dropped 2026-10-22 — 2026-09-22 挂入满 30 天，2026-09-23 起的日报一次都没出料
- InstinctFlash（`General-Instinct/InstinctFlash`） — dropped 2026-10-24 — 2026-09-24 挂入满 30 天，只在挂入当天的日报出现过一次，之后 2026-09-27 起的日报从未出料
- HySparse2 / MiMo-V3（arXiv:2609.26368） — dropped 2026-10-24 — 2026-09-24 挂入满 30 天，只在挂入当天的日报出现过一次，之后 2026-09-27 起的日报从未出料
- Quail（`fsdatalab/quail`，Modal × CMU）— dropped 2026-10-27 — 2026-09-27 挂入满 30 天，只在挂入当天的日报出现过，之后再没出料（AI-SQL 专用引擎、KV-aware join-order）
- NaiveAI / Naive-N0.5-Flash（`huggingface.co/NaiveAI`）— dropped 2026-10-30 — 2026-09-28 挂入满 30 天，只在挂入当天的日报出现过一次，之后再没出料（全栈无 full attention 的 309B MoE，官方 megakernel 栈未见后续）
- Magnitude（`magnitudedev/magnitude`）— dropped 2026-11-03 — 2026-10-01 挂入满 30 天，只在挂入当天的日报出现过一次，之后再没出料（端侧现场编译调优 kernel 的 agent 引擎）
- ThunderEP（arXiv:2609.40093）— dropped 2026-11-03 — 2026-10-01 挂入满 30 天，只在挂入当天的日报出现过一次，之后无开源 / 引擎接入后续（PCIe 消费卡 EP 通信库）

- SparseEngine — dropped 2026-11-10 — 2026-10-09 挂入超过 30 天；核查 10-10 至 11-09 全部日报，项目名与论文 ID 均无后续条目，暂移出候选；术语基线保留。

- TokenRouter — dropped 2026-11-10 — 2026-10-09 挂入超过 30 天；核查 10-10 至 11-09 全部日报，项目名与论文 ID 均无后续条目，暂移出候选；术语基线保留。

## 已知术语（判断"什么算新"的基线）

> `discover.py` 解析本节，见到不在这里的词 = 新方向信号。Claude 每天把确认过的新术语
> append 到这里，避免明天又当"新"重复发现。逗号或换行分隔均可。

vLLM, SGLang, TensorRT-LLM, TGI, llama.cpp, LMDeploy, Dynamo, llm-d, Mooncake,
PagedAttention, RadixAttention, FlashAttention, FlashInfer, FlashMLA, Triton, CUTLASS,
TileLang, TileRT, DeepGEMM, DeepEP, DeepSpec, DualPipe, 3FS, TileKernels, tokenspeed,
FP8, NVFP4, INT4, INT8, MXFP4, AWQ, GPTQ, GGUF, SmoothQuant,
KV cache, prefix cache, chunked prefill, continuous batching, disaggregation, PD 分离, EPD,
MoE, expert parallel, tensor parallel, pipeline parallel, data parallel, sequence parallel,
speculative decoding, MTP, EAGLE, Medusa, lookahead decoding,
deterministic inference, batch-invariant, long context, RoPE, GQA, MQA, MLA,
Blackwell, Hopper, B200, GB200, GB300, H100, H200, MI300, NVLink, InfiniBand, RDMA,
CUDA, CUDA graph, torch.compile, CUTLASS, cuBLAS, ROCm, XPU, NPU, Ascend, KleidiAI,
TRTLLM, TRT, OpenVINO, ONNX, ONNX Runtime, TensorRT, OpenAI Triton, Ray, Ray Serve,
DeepSpeed, FasterTransformer, LightLLM, Xinference, LocalAI, KTransformers, PowerInfer,
Aphrodite, Modular MAX, BentoML, MLX, Ollama, LocalAI,
kvcached, LMCache, Tensormesh, OmniRoute, ParoQuant, TurboQuant+, BanaServe, TraCT,
HF Kernels Hub, CXL KV transfer, workflow-aware serving, prefill deflection,
Braintrust, Judgment Labs, Bigspin, DSpark,
GEMM, LoRA, Multi-LoRA, TTS, VLA, GLM, MiniMax, Qwen, Llama, Mistral, Kimi, DeepSeek,
BugFix, KEDA, kserve, GPUStack, PowerInfer, LMCache, BentoML, lorax,
<!-- 2026-08-08 新增（查证过的，含判定"不值得跟"的，避免明天重复发现） -->
KDA, Kimi Delta Attention, LatentMoE, MoonViT3d, HiCache, FlatKV, DCP,
decode context parallelism, DSA, DeepSeek Sparse Attention, AFD, Attention-FFN Disaggregation,
NIXL, EFA, libfabric, AITER, MORI, Gluon, CuTe, CuTe DSL, quack-kernels, megakernel,
AlphaMoE, MegaMoE, mega-MoE, W4A4, W4A16, W8A8, MXFP8, SwiGLU, ServerArgs, EngineCore,
SM90, SM100, SM107, SM120, SM12x, gfx950, gfx1250, MI350X, MI355, B300, SYCL, Battlemage,
EPP, endpoint picker, WVA, workload variant autoscaler, HPA, GKE, OpenShift, Grove, LWS,
TENT, GDR, GPU Direct RDMA, TensorCast, kvpress, KVCache-Factory, parallax, xllm, rtp-llm,
chitu, MTPLX, ds4, sonar, Inkling, DSpark, Speculators, ThunderAgent, AIPerf, mocker,
Genesis Open Models, Unsloth, QAT, Q2_0, TQ1_0, IQ1_M, Helion, FBTriton, nvmath-python
<!-- 2026-08-08 第二轮新增（查证过的，含判定"不值得跟"的，避免明天重复发现） -->
HPC-Ops, Dynamic Attention, SpecForge, SpecBundle, SGL-Diffusion, AR+DiT, Miles, RadixArk,
BCG, breakable CUDA graph, PCP, prefill context parallel, TGV, Marlin, MXFP4 Marlin,
MNNVL, CUDA VMM, Ulysses, sequence parallel Ulysses, barge-in, MOSS, MOSS-TTS-Realtime,
Higgs TTS, SANA-Video, Cosmos3-Nano, MiniMax H3, Gemma 4, Qwen3-Omni, DeepSeek-V4 Flash,
Kimi K3, Inkling, OPD, on-policy distillation, sglext_spec, agent-aware KV cache hints,
Reasonix, DeepSeek-Reasonix, airllm, vllm-ascend, ai-hub-models, gfx1030, V620,
TencentDB-Agent-Memory, scheme-based quantization
<!-- 2026-09-22 新增（查证过的，含判定"不值得跟"的，避免明天重复发现） -->
DeepJIT, DeepSelect, colibri, turbo-fieldfare, expert streaming, VibeServe, BaseRT, ANEForge, ANE,
InferenceX, HyperQwen, Gewell, Splash Engine, unalloc, AISimulate, AIConfigurator, KVBM,
HiSparse, HiSparseConnector, Engram, mHC, Mega-mHC, Fast Start, ipc_cache, weight cache daemon,
Gumbel-max, Aaronson-Gumbel, watermarking, TransferEngine, Mooncake Conductor, NVIDIA Data Direct,
GDN, gated delta net, PrimTS, XQA, Sage attention, SiTU, cake_gdn, Cake, radix top-k,
SVDQuant, Lamport all-to-all, QSA, PDL, DCP MLA, split-KV, ReplaySSM, Chord, Humming,
FP4, BF16, W4A8, JIT, TCP, OOB, DFS, TP2, AMX, DSV4, DSV4.1, NVL72, GB300 NVL72, Vera Rubin, SM107,
MiMo, XiaomiMiMo, MiMo-V2.6, Qwen 4, K2-Horizon, GLM-5.3-Flash, Nanbeige, Bailing, Cohere Compass,
HunyuanImage3, FastH3, VSA, Cosmos3, Audex, MiniCPM-o, Fun-ASR,
RSI, RRSI, Harness-Zero, Jev, jevals, Jev-Mem, ARI, NER, IER, LPX, Halo, cuTile Rust, staircase,
SLEM, KV-COBRA, H-Spec, SPECTRA, Complex KDA, AWE, tree-structured speculation, oMLX, tokenizers v1,
TinyTorch, TensorRT Multi-Device, TensorRT Edge-LLM, ThunderKittens, FA4, FlashAttention-4, MXFP8 FA4
<!-- 2026-09-24 新增（查证过的，含判定"不值得跟"的） -->
HySparse2, KV Bridging, YOCO, KV Reuse, MiMo-V3, InstinctFlash, Jetson Thor, LingBot, LingBot-VA, LingBot World,
ModelExpress, MX, InstantTensor, ModelStreamer, HW-agnostic layers, flat models, USE_HW_AGNOSTIC, vllm-metal,
DPara, PSD, parallel speculative decoding, WISE, working-set inference, EQB, LEI, DeltaS, MicroQonv, CGLA, IMAX,
BitNet, SeedVR2, MammothModa2, SenseNova, SenseNova-U1, EAGLE3, MiniMax-H3, MSA, AURA, DuplexOmni, EGM,
AttnRes, PLE, hyperconnection, Petit, cdna5, MoRI, k8s-aibom, OrcaRouter, Flagos, zentorch, HRM-Text, Mimir,
Mercury 2.5, Lemonade, Antigravity SDK, LensVLM, FLUX 3 Action, CLM, Contrastive Language Models, EngramBuffer,
DeepEP V2.5, EPv2, WhatWorkedBench, SWE-Serve, FP32, VAE, NCCL, SWA, RNG, RAG, NUMA, SHM, FC1, TP8, CKS, GCC,
A3B, MMVQ, fp16, SOC
<!-- 2026-09-27 新增（查证过的，含判定"不值得跟"的） -->
MRV2, Model Runner V2, DiT, Code2Wav, MMA, TMA, SamplingParams, SageAttention3, FWHT, LFM2, LFM2.5-VL, LFM2.5-VL-DSpark,
RTX, SM110, SM120, Quail, AI-SQL, KV-aware join-order, left-deep join, MIS, Multi-Item Scoring, Score API, decision model,
prompt lookup decoding, n-gram cache, Overspill, FreeToken, DFlash2, TreeCore, Rust TreeCore, kv_snapshot, cache-aware peer bootstrap,
Model-Optimizer, ModelOpt, nobodywho, WeKnora, mobile-mcp, KEDA, LMetric, SenseNova-U1-A3B-MoT, Pi0.5, Kimi-K3 SiTU, per-token alpha
<!-- 2026-09-28 新增（查证过的，含判定"不值得跟"的） -->
Qwen4Exp, qwen4_exp, host_file_gather, PLE embeddings, CosyVoice3, HiFT, RPC, DAX, device-DAX, Optane PMEM, E2E, VRAM,
Naive-N0.5-Flash, NaiveAI, SWA-DSA hybrid, Masterless Rust Store, managed weight group, hylink, Hygon DCU, DCU, TONE,
EVS, Nemotron Super 3.5, DiffKV, BR166M, MemCache, MLU, Iris, TIRx, cudnn frost MoE, FPM, Global View, Ming-Image,
Higgs Audio v3, ZONOS2, XPUGraph, LocateAnything, Moss-TTS, static chunk ramp, CUDAGraphManager, MOPD, BC-250,
Swift 1.5, Muse, Nonobench, zen CPU SDPA, platform-owned RoPE, distributed Triton autotune, rank-skew calibration,
AlphaMoE NVFP4, cake_msa, cake_vsa, Q4SP, TurboMind C++20, checkpoint-engine, symmetric-memory LM-head all-gather,
piecewise CUDA graph prefill, Dlinfer, BuildSpec
<!-- 2026-09-29 新增（查证过的，含判定"不值得跟"的） -->
RLVR, P2P, EPLB, OpenEngine, openengine.v1, KvSessionRef, OPSD, MoRIIO, int32, HIP, GEMM2, DisaggregatedSet, ECR, TokenCast,
LSPD, JEPA, VLM, WAM, FullAttn, MALA, MassAlloc Attention, DPO, OpenShell, MoonEP, UltraEP, EPBuffer, EngramBuffer, PPBuffer,
BucketBuffer, bucket collectives, DeepJIT, lb_prefetch_weights, System One, DiffusionGemma, structured-read, openjev, Tetra,
Leech-lattice, Golay trellis, WavePP, Cartridges++, SANTA++, KV-streams, Telescopic LM, Foil, looped MoE, PRISM, PrimsTS,
Petit Gluon MegaMoE, bounded replay, OmniTyper, sleep-mode offload, TRTLLM_MTP_TAIL_TRIM, TRTLLM_CACHE_DIR, Holo4, ESP32 BitNet cluster,
Nemotron-Labs-3-Competitive-Coding, ToMoE v2, Ornith-1.5, Inferact
<!-- 2026-10-01 新增（查证过的，含判定"不值得跟"的） -->
LTX, LTX-2, LTX-2.5, BGMV, WebGPU, @huggingface/kernels, webgpu-kernels, TTL, CTA, GEN, TRTLLM-GEN, MHA, SGD, DP-SGD, TypeSafe, CEO, GLM5, GLM5-Next,
DGX, DGX Spark, Magnitude, Galahad, Taliesin, Blaise, ThunderEP, KVTether, Herschel, WUSH, WUSH-KV, UBTree, RATIO, Inference Auctions,
Loop Scaling Laws, looped MoE, Fork-dLLM, GrammarRL, Ascend 950, dav-3510, DeepGEMM-Ascend, DeepEP-Ascend, FlyDSL, KCP, MITO,
F1 cache reuse, agentic routing preset, x-dynamo-disable-caching, Spyre, Torch Spyre, CRCR, cuObject, SCADA, HSTU, Kumo Tabular,
TensorRT Model Connect, NeMo Relay, Modal Clusters, AutoDeploy, Helix, Helix speculative verification, YuE2, Ming-Omni-TTS,
Cosmos3-Multiview, res_multistep, Strix Halo, llama-halo-hybrid, FastFlowLM, Ryzen AI Max 400, Victoria, Maple, Qwen3.8-Flash-Next,
Nemotron 3 Diarization, NemotronH Omni, AOSC, PyTorch stable ABI, warp specialization, gemm_blockscaled, DFlash, ThunderEP,
Strata, Spotlight, Percepta, DwarfStar, DwarfStar 4, STP, single-token prediction, Nimble, Nimble decision model, /v1/systemone, /v1/decisions, Decisions API,
TLX, Triton Low-level Extensions, Jagged Flash Attention, 4over6, Four Over Six, MoE-CORE, ePACT, LoopCD, VETO, LLM2Jev, block-causal attention,
Motif-3, Motif-3-NVFP4, UMBP, Unified Cache, KVCM2, modeling_v2, MegaMoE, Rubin GenPhase, Kimi K3 AttnRes, FrogNano, UnifoLM-WLA,
EOS, NaN, PVC, CNN, ICL, CTX
<!-- 2026-10-07 新增（查证过的，含判定"不值得跟"的） -->
DGD, DGDC, DGDR, DynamoGraphDeployment, AgentX, AgentX draft slot, EmbeddingGemma, EmbeddingGemma2, IoT, MLP, MSVC, UNREAL, DCR, NeMo-DCR, SSR,
Sparse Segment Reduction, MetaInfer, VibeQwen, Sammie, LiLiCorr, Lachesis, HBF, High-Bandwidth Flash, SlimWise, ECO, AFD energy, HLA, Hybrid Linear Attention,
PHBA, Prefix-State Hybrid Block Attention, TRACE, FP4 RL rollout, DySCo, LQEC, DIPrune, vllm preload, weight-cache daemon, vllm snapshot, CRIU,
Mega-Gate, --max-num-active-seqs, --trust-request-mm-kwargs, Humming, K2 Horizon, MoVA, pplx-decider, PLaMo-3, XIELU, Mistral Large 4, Octop,
AICR, Together Link, FBTriton, frozen-predecessor KV takeover, lease-safe takeover, ThunderAgent, Cosmos3 attention, Prims-TS, cuDNN auto backend,
EPD receive pool, HiSparse ROCm, Lookup-table LM
<!-- 2026-10-08 新增（查证过的，含判定"不值得跟"的） -->
LiquidAI, d1, d1-3B, d1-omni-600M, CRTC, concurrent radix tree compressed, OpenCode, PyNvVideoCodec, LayerNorm, PRO, RTX PRO 6000, StepFun,
PTO, GELU, Engram, EngramEdit, HBM, NVHBM, GLA, GDN, hipFILE, AMD Infinity Storage, ROCm 10.1, PageBroker, DLoop, STEPQuant, ResidualQuant,
EncBank, CoMem, YANchor, Kernaut, Kernel Autoresearch, TR-PTQ, RLT, Recurrent Looped Transformer, Cake, unified-memory pool, fused draft KV,
Rubin, SM107, sm_107a, Lamport A2A, MNNVL, GDP decode, MUSA, Hexagon, cmpunlocker, CMP 170HX, DFlash 2, Ternary Bonsai 2, Kandinsky 6.0
<!-- 2026-10-09 新增（查证过的，含判定"不值得跟"的） -->
QKV, OpenAPI, MLLM, THP, Transparent Huge Pages, PersonaPlex, RGB, QoS, AI QoS, CCCL, ViSkill, SpaceCast, SpaceCast-Bench, SparseDecoding, TokenRouter, LEGO,
SparseEngine, Chain Cache, Prefix-Cache Pruning, KvHint, Session-Prefix Indexer, programmatic KV cache, session_id, ThunderAgent scheduler, SanSi, System 1.5,
typed decision model, InfiLoop, VFold, Universal Attention, DiffuPlex, CARE, Mole, LiteTopK, KV cache lending, Red-green watermarking, Apertus 1.5, Saluki,
Halogen, Mellum2.1, mooncake-hkvm, Mooncake Conductor, FastH3, gfx1250, PrimTS MLA prefill, HyperQwen, torch-spyre, PrivateUse1, Granite 3.3, MC-Sparse, V-CoLA
<!-- 2026-10-10 新增（查证过的，含判定"不值得跟"的） -->
DYN, GEMV, NoF, NVMe-oF, SPDK, DCGM, POC, GSQ, RCO, GSQ-RCO, Gumbel-Softmax Quantization, Riemannian Constrained Optimization, Basalt, .basalt, NInfer,
ML Drift, LiteRT, tensor virtualization, Locality Domains, locality-aware MoE, green context, CUDA 13.4, MLPerf Inference v6.1, Velo, velo-ucx, ucx-rs,
response plane, DYN_RESPONSE_PLANE, PDMux, FDFO, decision-guided compaction, Pi compaction, galahad-kv, H2O-Lightning-4B, JevBench, Laya, GLiNER2.5,
--enable-structured-decisions, Qrita, dots3-note-prev, Kpool, CSA2, MoEEpLayer, NCCL-EP, NIXL-EP, MegaMoE SM107, dual-cache, GLM53-NoPE, hixl, MACA,
IBGDA, PTODSL, aibin, two-phase grouped prefill, Mamba prefix checkpointing, MC_RDMA_SIGNAL_INTERVAL, selective signaling, sparse KV offloading, open-slopware,
Qwen-Image-2.1-Turbo, Youtu-Parsing-Omni, LightOnOCR-3, GLM 5.3 Flash, Granite 4.2, Boogu-Image, DreamZero, SANA-WM, EasyMagpie, LLaDA2-Uni,
Full-Duplex MRv2, TPU7x, Cognition SGLang fork, Inferact MiniMax-M3-EAGLE3
<!-- 2026-10-11 新增（查证过的，含判定"不值得跟"的） -->
FC2, IKL, IKL-569, MarkovSampleStep, markov draft head, MegaGate, Mega-Gate, KVCR, KVCR HiCache hints, kv_hints, RESIDENT_BLOCKS, resident blocks,
snapshot-based retraction, retraction image, snapshot pool, slot-state blob, KV parallelism, kv-parallel-size, QCP, MLA 2, tokenspeed-mla 2.0, RATE pruning,
redundancy-aware token pruning, image-pruning-rate, mm_nvfp4_lora, mm_fp8_lora, quant LoRA GEMM, svdquant, MMQ, ggml_mul_mat_a8, int8 tensor-core MMQ,
DeviceTransferService, IBGDA route, collect_stage_metrics, Moshi, Hibiki, request-local Philox stream, swap_blocks_batch, shutdown_weight_transfer_engine,
frontend admission, freeze-gc-after-init, VMM CUDA IPC, KV cache manager V2, NIXL 1.5, DSpark adaptive verification, mixed-chunk, check_decode_mem,
open-jet, spec-cycle megakernel, ForgeMegakernel, club-170hx, MegaQwen, backburner, split prefill, dsv41-flash-offload, staged-DMA prefill, Infernix,
ninfer-offload, kyojin, ExLlamaV3, EXL3, gfx1151, MiMo-V2.6-Flash, Strata-DualGPU, strata-mlx, oQ4E, Lightning MTP, SSD N-gram Offload, MoE upcycling,
dense-to-MoE, Swift 1.5, BC-250, MegaCapybara, PS5LM, Foundry Adapter, K-EXAONE, FDB, 6.1-Sol, MiniCPM-V 4.7, Pi0.5, ReplaySSM
<!-- 2026-10-12 新增（查证过的，含判定"不值得跟"的） -->
UPDATE, GUI, Project Maya, Maya-S, Maya-M, Maya-S24, probabilistic MTP, UltraQuant, ARK, AutoRound ARK, Glm4MoeLitePlusPlus, HybridEP,
device-sync shared-memory carveout, USRBIO, LSA, GIN, NCCL device route, ADXL, Ascend Direct, MindIE-SD, FIA, EQBSA, AesCode, Whistle,
Decision 3.0, Jev Decision Index, LLMxRay, SoloQ, dLLM quantization, PreSTO, PowerMH, power sampling, GraphDecisionBench, VoxCPM2,
cake_qkv_norm_rope_exchange_overlap, cake_dsa_indexer, pull-style MegaMoE, eplb-max-rebalance-count, Reflection AI, AirLLM, overfit inference engines
<!-- 2026-10-14 新增（查证过的，含判定"不值得跟"的） -->
FMA, Fast Model Actuation, KEDA, scale-from-zero, VisualGen, tp_layout, token-sharded tensor parallelism, MPI, Open MPI ob1, TP4, ATOM, MoRI-IO, MoRIIO, AVX, AVX2, DoubtLess, CoT, ReVeR, GRPO,
A2B, LFM2.5-24B-A2B, FastEEP, intra-instance elastic scaling, DynamicEPLB, DoSA, Dots Sparse Attention, KSA, Kwai Summary Attention V2, MultiAlloc, SP2ec,
CSNB, Cauchy-Schwarz Norm Bounds, SDC, ABFT, PureKVA, Iris, Lamport all-reduce, MI455X, gfx1250, gfx950 Gluon, cake_msa, MSA Top-K, SiTU experts, Motif-3, Motif-3-NVFP4,
KDA RecoverSSM, use-replayssm, Glm5NextProcessor, Jeva, VideoJev, Jev-Guard, Jevcrawl, Consus, MaixStation, Lemonade, Spyre Inductor, Tremulant, Orrery,
resident-weight recovery, warm standby, Fault-Tolerance Framework, passive Mooncake store capacity, KVCS, tebench, tier-based sleep, Level-Zero IPC, Full-Duplex-Bench,
ATOMesh, SGLang-ATOM, vLLM-ATOM, Smart Turn VAD, PiD, Pixel Diffusion Decoder, Chatterbox TTS, Granite Switch, vllm-rs, Rust Frontend, Run:AI Apache-2.0, airllm, cursor plugins
<!-- 2026-10-15 新增（查证过的，含判定"不值得跟"的） -->
CIFAR, MiB, SIMT, SIMT VF, OCP, OCR, MRI, MIMIC, KVP, SM89, DisaggregatedSets, CriticOPD, LatentLoop, looped MoE, Radiance, vllm-radiance, .rad, RDNA4, gfx1201, R9700, R9600D,
Telperion, TelperionAI, GLA-g2, Grouped Latent Attention, MLA retrofit, token-rush, ninfer-4090, E8 4-bit KV, Nemotron Bolt 3.5, Step-5-Preview, Ling-3.1-flash, Tessera-27B-B-CJK, Sabi-Noema,
NIXL push connector, push-based KV transfer, online acceptance estimator, GDN MMA, spec-draft-n-ubatch, Breezeblue-tts-2
JSSA, Joint Subspace Sparse Attention, Latent Compaction, KVZip+, TreeSpark, ReaDy, KV4-RL, The COUNT, NatScale, SpectrumQuant, NixlPushConnector, Biren, Moore Threads, E/P/D, E/PD,
INT4 QuickReduce, singleflight cold read, fp4_allreduce, NVFP4-transport all-reduce, Nemotron 3.5 Bolt, Nemotron 3.5 Bolt E4B, Responses API Foundations, PipelineEpdPrefillAdmission
<!-- 2026-10-16 新增（查证过的，含判定"不值得跟"的） -->
OOT, out-of-tree, A12B, A9B, A6.8B, MLE, MPT, market-based post-training, AutoSFT, MaLoW, HyperNetwork, CIM, compute-in-memory, ABNAT,
Muse Spark, Muse Spark Open, Muse Glimmer, Muse Model License, latent MoE, pooler/unpooler, Reflection Beam, Beam, Kolibri, Kolibri 1, Ling 3.0, Ling 3.0 Flash, BailingHybrid,
Nemotron 3.5 Super VL, Nemotron-3.5-Super-VL-120B-A12B, Nemotron-3.5-Lightning, MAI Code, MAI Code 1.1 Flash, maion-coder, Mistral Medium 3.5, Timestral, Jais 3, FLUX.3 Klein,
UnlimitedOcr, R-SWA, Reference Sliding Window Attention, UltraBERT, MOSS-Transcribe-Diarize, voxtral-realtime, mtmd_audio_stream, Granite Switch 4.1, aLoRA, Activated LoRA,
cuDNN Frost, Frost MoE, CudnnFrostNvfp4Config, cake backend, cake_fused_moe_prepare_workspace, PowLU, Prims-TS GEMM, tmem_overlap, DFlash V2, block verification, TITO, R3,
Rollout Routing Replay, RDC, Router Drift Control, TorchTPU, SGLang-TorchTPU, TPU v7, moe-cache-mib, MoE expert cache, common_chat_session, port 9931, Symphony parser,
jaccl, Thunderbolt 5 RDMA, MLX distributed, M5 Ultra, MTIA, affinity, AFF_ALLOW_NRANK, Janas, Janas-LLM, capy-flash, ninfer-tp2, FP16 partial sums, TP partial-sum rounding,
ALoDLM, ALoDLM-8B, adaptively looped diffusion, nano-vLLM, QUASAR, QUASAR-QAT, QAD, quantization-aware distillation, Qwen3.8-Flash-Next-FP4-Local, Ternary Bonsai 2,
Prime Inference, Prime Intellect, BLHNC, LBHNC, block-major KV layout, SpecAgent, trajectory-level speculation, PN-Mix, pair-norm, Conditional Program, Gaussian trellis,
Close Enough is Nowhere Near, tolerable set, internal-state sharing, Speculative Forcing, LongLive, Lingbot-World 2.0, JevAgentHarness, AgentDecisionBench, AgentDecision-4B,
DecisionGym, Intern-Decision, EdgeWise, Hy-Memory, LCT, Losslessly Compressed Tensors, BitSparse, RoleQ, SIRS, TIPS, makespan bounds, GPipe homogeneity bias,
GDN MTP replay V2, KDA MTP replay, First-N/Last-N mixed-precision KV, KVCM V2, MemFabric, MemFabric Transport, striped object route, train-inference consistency, bitwise-consistent RL,
CSA2 candidate blocks, length-aware top-k, Iris all-reduce, MI450, gfx1250 MXFP4 MoE, AgentX PD recipe, unified cache external linker, monokernels, A5 explicit-state backend,
Expert LoRA, Pluggable KV Cache Data Types, routed experts return, DSV4 MegaMoE decode instance, Kimi K3 MI355X, DCP8, FlyDSL, Snapdragon X1, Adreno X1-45
<!-- 2026-10-17 新增（查证过的，含判定"不值得跟"的） -->
FA2, GeForce, ORL, On-Policy Residual Learning, dlmrt, residual context, entropy contraction, TPF, tokens per forward, LLaDA-2.1-mini, LLaDA2.1-mini, QwenDLM, QwenDLM-4B,
DiffusionGemma-26B-A4B, deepseek-recipe, DeepSeek-V4.1-Flash-1017, Beam-1.0, Beam-1.0-501B-A23B, SSMax, Scalable Softmax, NoPE, sandwich norm, depth-scaled residuals,
sigmoid output gate, FP32 router, BF16x3 GEMM, DFlash2, adaptive verification, latency_specialized, decode_backend, fast-track model optimization RFC, AI-usage trailer,
Tyger, Llmspeed, Hy-Memory-30B-A3B, Nemotron-Labs-Dory, Dory1.0-4B, MOSS-Image, GYRO, Gyro-GGUF, bodhi37, adaptive KV streaming, Zephon, RTX Spark, DMA-BUF,
Granite Switch Decision, decision_chat, prompt_cache_key, gvr v2, admission barrier, EngramStore, shared NVMe KV backend, AIMD congestion control, HRRN,
frozen-KV MTP, encoder-free text serving, MegaAttention, encoder bounded replay, SM8x GDN prefill, FP16-accumulate MMA, BGMV, QkvNormRopeExchangeOverlap,
Ming-TTS MLX, LTX 2.5 text-to-audio, MAGI-2, technology export catalog, HVX softplus, Mellum2.1 MTP
<!-- 2026-10-18 新增（查证过的，含判定"不值得跟"的） -->
GAIE, Gateway API Inference Extension, agentgateway, gateway_ab, Xolotl, Strata-DSV4.1, Strata-DS4, IndrasMirror, pipelined speculation,
heterogeneous device chain, PCIe SDMA, llama-cpp-rdna-boosts, sibling activation reuse, RadixValue, PageValue, suffix continuation insert,
deslop, CAKE deslop, oracle drafter, spec decode ceiling, FROST low-latency, frost_low_latency, FrostLowLatencyConfig, ue8m0_g32_inline,
fp8_dsv41_inline, inline-scale KV, footer-scale KV, Store reshard, KV cache reshard, ModelSemanticDomain, session_ids, num_serve_frontends,
KvCacheRetentionConfig, cold_tier_offload_min_priority, unified kv cache manager, DFlash unified KVCache, MonoKernel authoring guide,
natural checkpoints, junction cut, CacheBoundaryKind, b12x, clef-omni, EmbeddingGemma 2, MiniCPM-V 4.7, Nemotron 3.5 ASR, FlashKDA,
decoder_replay_trim_threshold, enable-hc-sp, response_template, hf tool parser, vllm download-kernels, preload-autotune, ultraquant_4bit,
MoE LoRA, lora_cutedsl, lora_triton, lora_marlin, triton_v2 LoRA, Kolibri-1, Fish Audio Drama 3, AutoTrust, AITER default
<!-- 2026-10-19 新增（查证过的，含判定"不值得跟"的） -->
DWDP, Distributed Weight Data Parallelism, DWDP8, Kapitsa, nace-ai, kapitsa doctor, recurrent-state checkpoint, ANE prefill, Neural Engine prefill, SonicBoom, Boom IR, HardenedLinux,
eidola, eidola-engine, salted prefix cache, byte-reproducible kernel build, CPU reference executor, PegaFlow, Intel Inference Microservices, Agens Engine, Agens Volundr, Volundr 32B,
Blockway, Agens-Volundr-32B-v1-Engine-16GB, session continuation, HybridAgent, Hybrid Reasoning Agents, HybridAgents, latent reasoning agents, Harness2, STROT, Strot, strot-ai,
IQ2_K, IQ3_K, IQ4_K, IQ5_K, IQ6_K, TensorSharp, TensorSharp Video Studio, TensorAgent, amber-8, AuroraASR, AuroraASR-1M, strata-nvfp4, sparkDash, cmp170hx-qwen38-flash-next,
Le Chonk, Mistral Large 4, DLite, history-free speculative decoding, CarryOn, continuation carrier, object-oriented context, Speculative Sampling, interactive video generation,
frozen vocabulary, 512-bit codes, embeddings-are-overpriced, LEV, looped decision models, DAGFormer, prelude-recurrent-coda, Sol-H3, LTX-2.3, Wan1.3B
<!-- 2026-10-20 新增（查证过的，含判定"不值得跟"的） -->
ComfyUI, headroom, headroomlabs-ai, PEFT, OpLog, OpLogApplier, SMG, tokenspeed-smg, LCM padding, OpenVLHarness, KronLSTM, Kronecker Delta Rule, TorchNeuron, torch-neuronx, NKI-lib,
adaptive eager mode, vLLM Neuron, dsx, dsx-2bit, DSX_ADAPT, berth, Maxwell, code execution model, CEM, proof gadgets, CompileIQ, Advanced Control File, ACF, booster pack,
helion-booster-pack, autotune_search_acf, sgl-nvidia-mega, sgl-amd-mono, SGLang Low-Latency Mode, NIXL EP, async preparation, Elastic EP near-zero downtime,
QCP, KVP, DCP, EngramPrefetcher, engram prefetch, moe_fence, decoder-swa-bounded-replay, radixshmem, RadixShmemStorage, KV checksums, kv_checksum, mxfp4_mla,
decode-to-prefill KV reuse, kv.fetch hint, ThunderAgent idle reservation, dynamicPD, dynamic P/D disaggregation, vllm-torchtpu, vLLM Torch TPU, llm-d-api-extensions,
llm-d-pd-utils, llm-d-prism, probabilistic admitter, turn-priority scoring, program-aware fairness, MNNVL two-shot, TokenGate, token-gated attention, ReAnchor, DScout,
Parallel Language Models, PLM, variational decoding, streaming generation, time-to-answer, Heartbeat Thinking, LatComm, latent communication, ECHO, Dynamic Depth Sampling,
SparkInfer, TensorFold, tqLLM, lynx-gt, hipfire, Lucebox, Paiton, fngine, LocalMaxxing, tinkerbox, d1-3B ANE, Ming-3.0-audio-flash, Ming-3.0-audio-tiny, MiniMax-M3.1-Flash,
North Micro Vision, Command A+, North Mini Code, Physis Same-Step, VibeVoice-1.5B, SenseNova-U1.5, HSDP data parallel, Voxt, adaptive-thinking, Tess-4.5-27B, CEMA-Router,
<!-- 2026-10-21 新增（查证过的，含判定"不值得跟"的） -->
DRAM, SiLU, MPS, CacheConfig, EAGLE-4, EAGLE-Harness, LlamaForCausalLMEagle4, low-rank candidate head, TreeRejectionSampler, KFlash, best-first tree verify, Gufo, Narwhal, role hot-swap, role-free fleet, open_rknpu2_lm_infer, RKLLM, RK3588 NPU, AKV, cache engineering, KV drop/repos, Token-Energy Law, AMTP, Adaptive Multi-Token Prediction, BitMTP, KPage, Specter, speculative expert offloading, Lafa, Large Flow Language Model, EdgeKernelBench, REMORY, residual memory tokens, Fisher-MoE, Less-is-MoE, OneStreamer, VideoChat3, DeepInfer, DEEPINFER_BATCH_INVARIANT, YoCo prefill truncation, SWA bounded replay, confidence-scheduled verification, mtp_varlen, cachedMoE, leCore, PlatformBiren, T-HEAD SAIL, index_k_tp_shard, latency_specialized decode, UMBPStoreConnector, prefix_affinity_weight, KV DC Relay, SubscribeServingLoad, Pylon, Stargate, DSpark online cost correction, enable-state-checkpoint-chunk-cut, prefill-graph-max-tokens 8192, Gluon decode megakernel, tagged mailbox, NVFP4 4over6 KV writer, Respan, SpyreCode, KTIR, AnyLanguageModel, Pocket TTS, Phonon, Intel Arc Pro B65, ISTA prefiller, Qwen3.8-27B-NVFP4-prefiller, MoE down-proj per-expert scaling, POST /tts, realtime transcription API, agency-agents, cursor/plugins
<!-- 2026-10-22 新增（查证过的，含判定"不值得跟"的） -->
FMHA, fused multi-head attention, AuxOutput, indexer replay, profile-based replay, KPool, CANN, asc_float2bfloat16_rn_v2, DeepEvolve, TraceForge, KVCompass, minimal perfect hashing, MPH, discovery plane, cross-region prefix cache, LES, Lookahead Expert Scheduling, llama.cpp-omni, MiniCPM-V 4.7, iPhone 18 Pro Max, VocabX, vocabulary specialization, macro tokens, sub-word layer, HAWK, GPU-NPU phase disaggregation, tensor-layout-aware RDMA buffer, UlaCache, unified logical addressing, PB-LRU, RISK-KV, selective KV reconstruction, cross-layer ridge regression, RCSD, SPARE, routing entropy, Flint, flint-40B-A2.5B, Recursive SI, Eureka Machine, mostly-local attention, 513-token sliding window, learned attention sinks, RFC 0002, ts-host, Rust control plane, ts-scheduler, ts-mooncake, Attention-FFN disaggregation, 8A+8F, Direct MegaMoE M2N, compact beam execution, VBWS, KV cache lending API, Modeling V2 target, KV cache manager V2, Python KV cache transceiver, progressive host tier filling, cold-page compression, ragged DSpark verification, DataManagerV2, Tiler/Block, selective signaling, CQE, soft-pin, EGM-backed Mooncake Store, MooncakePullConnector, LAW, Loopholing All the Way, UDLM, Looped Uniform Diffusion, 2-bit draft + residual verifier, Kitten-TTS 2, 1.58-bit TTS, Gyro-S, Gyro-M, GPU roles Main/Helper/Off, rx6000 engine package, answer speed, Granite Speech 5.0, MemT-1.0, OvisOCR3, Sage-A1.5, NVIDIA Sentry, inference-time abliteration, HTI, half-tile interleaved, AOTriton 0.14.2b, FlyDSL attention, Kumo Relational, TorchTitan TitanRL, Modal Dojo, nobodywho（llama.cpp 封装 SDK，老仓，不跟）, headroom（agent 上下文压缩代理，应用层，不跟）, cursor/plugins（不跟）, ComfyUI（不跟）, QSA mask fused op, Nemotron-3 Ultra, MiniMax-M3 decode index scoring, Boogu-Image, frozen-KV drafts, npu_memcache, Engram shards over NVLink, A5 explicit-state, C4 state, XMX, Intel XMX, Arc Pro B70, multi-column mul_mat_vec_q, TTR, TTR-Compressor, test-time regression compression, VQA, AgentVQA, SCOPE, SplitNorm, Stable SplitNorm, IQuest-Q1, OpenAttention, tail proxies, count-aware mean proxy, ErrorGate, QGC, QGS, SARIA, selective admission and reload, RIFT, decode staleness, BeNice!, KV-shareability, OPTIC, PLE compression, Meta Expert, RCR, Rate-Controlled Refresh, SQuAT, Low-Bit N-Gram Embeddings, HALO-R, HALO-Q, per-layer dynamic EPLB, EvenMoE, Waterfill, LPLB, helix_a2a, Planner Gym, uncached-pool-split, pluggable flow control, MSA, MiniMax Sparse Attention, QMUL4, MiniMax-M3.1-Flash, Ling-3.0-flash-Sante, Ling-3.0-tiny-UBTree, Spindle（Modal 训练 API，不跟）, Kokoro TTS, AuroraTTS-100K, Carbon-X（DNA 语言模型，不跟）, CATT（agent 测试工具，不跟）, gr8, rec, recursive-oss, FlashMap, flow map speculative decoding, condor, woodcock, kindi, Nemotron-3.5-Embed, DFlash2 drafting, Strata v0.2.3, KVShard, ZOS, zero-overhead scheduling, GpuArena, MooncakeLink, P2PHANDSHAKE, mxfp8_nvfp4, EAGLE-Harness exec mode, speculators-format DSpark, state checkpoint in forward, KDA q|k|v copy, Intel XPU dma-buf RDMA, MTYPE_XPU, TTFT-percentile GEN admission, KV lending row leases, PageLayout, correlated KV transfer profiler, SGLang Trainium plugin, NKI, vLLM Simulator, nano-lmcache, SpecFit, crucible-strix-halo, GSQHalo.cpp
<!-- 2026-10-24 新增（查证过的，含判定"不值得跟"的） -->
GPQA（评测集，不跟）, LDAP（不跟）, LDAPS（不跟）, SSO（不跟）, gpu-unlock, Zagitta, speed selector, SS0, SS1, function-level reset, FLR, GA102 Tensor Core 限速, Tensor Core issue-rate limit, Virtual Head Attention, VHA, Q Premix, Linear Postmix, MFA, impossible triangle, Maya-XS, IQ1_S experts, Slipstream（lvgale 自写编排，娱乐向，不跟）, lvgale, Infernix 横评, ninfer-ext, seven-engine benchmark, t-head/pla, Qwen4.0-Max, Qwen4-27B NVFP4, IteraCompute, remote draft placement, RFC #42109, own-KV draft, standalone draft GPU, CUDA IPC feature transport, PoolRelay, Pool Relay, Global Discovery Service, McsPoolDirectory, MCS API, Karmada, EndpointSliceReplicaDirectory, engine-owned retune, RetuneController, AISimulate, aisimulate recommend, KVCR, kv.fetch source credit, island filter, UlyssesCommunicator pcie, FLASHINFER_ALLOW_EXPERIMENTAL_AUTO_BACKENDS, ReplayCoverage, strict_replay, persistent finalize, FinalizeMode.PERSISTENT, num_valid_tokens_tensor, HiCacheEngramStorage, unified Engram store, Qwen4-Exp PLE, enable-return-aux-hidden-states, CNCL, Cambricon MLU, CNDRV dma-buf, MLU RDMA-Direct, getBatchTransferStatus, Fp4MlaV2CacheLayoutPolicy, MambaHybridCacheManagerV2, TLLM_KIMI_K3_FP8_KV_LAYERS, kv_cache_bounce_size_mb, Per View KV head transfer, agent-flow, trtllm_modeling_v2, RBLN SDK 0.12.0, rbln-serve, Torch TPU io backend, hicache-io-backend torch_tpu, page_first_fused, PlatformNeuron, trn2.48xlarge, NEFF cache, torch-neuronx model support, Soprano TTS, Soprano-1.1-80M, Vocos, gen-only mmproj, MAX License, source available, Modular Accelerated, Nemotron-3.5-Bolt-E4B-4GB, Bolt-E4B, FireRedTTS3, PersonaPlex, Fun-CosyVoice3, MOSS-TD, Cosmos3 VAE, LTX tiled VAE decode, decode-parallel ranks, breakable CUDA graphs, host-sync test guards, Frost FP16 FMA, Frost per-tensor FP8, E4M3 weight-only, MXFP8/MXFP4 CuTe DSL MegaMoE, cake_msa evict-first, QSA auto backend, deslop(kda), TIRx backend, RecoverSSM records, kq_mask-free QSA, PCP, DCP, Hybrid HiSparse, pressure-driven memory tier, sparse_mla_force_mqa, V-shaped sharding, GLM-5.3 Part 2, Jev hype（评测话题，不跟）, Inference Cooperative（inference.coop，不跟）, Corgi（agent 多路复用器，不跟）, LithosAI（不跟）, ZSE（`Zyora-Dev/zse`，2026-02 Show HN 的老项目，不跟）, Z Server Engine（不跟）, Claude-Red（安全 skills，不跟）, gunbc（不跟）, Living House（不跟）, RootMode（不跟）, Cloudflare obsessive inference optimization（应用层 API 成本，不跟）, Magnitude（已知，10-01 挂入）
<!-- 2026-10-26 新增（查证过的，含判定"不值得跟"的） -->
VoiceChat, Nemotron VoiceChat, GLU（通用门控线性单元，不跟）, MacBook（硬件名，不跟）, DSpine, adjacent-causal-injection drafts, TWIG, Tree-structured Weights with Inherited Gates, DuoLM, virtual token IDs,
held-release, selective FP8 paged MQA TopK, indexer-throwaway topk, repair-bot, trtllm-agent, modeling_v2 per-family libraries, JoyAI duplex, ConvRot, EP_RDMA_GBS, xFile, Intel xFile,
cuda-checkpoint, GKE Pod Snapshots, ai-dynamo/snapshot, checkpoint prepare/resume, dynamo-multimodal, sglang-processor, RoutingHost, OffloadingConnector P2P tier, llm-d Coordinator, conditional-decode,
deepseek41, 2FP4, SWA scratch reuse, Strata Faster mode（6 专家走 5 个）, global Host LRU, drop-dead-state-checkpoints, GDN chunked chain verify, ts-l3, ts-pd, RFC 0002 Rust control plane,
DecodeBenchConnector, vllm bench forward, mirror/lag replay, EPLB balancedness, recursive-doubling CPU all-reduce, Engram 2MB pages, P2P unlock（RTX 3080 20GB）, reBAR unlock, Swift-1.5, cache read pricing
NVIDIA Flare, flare-local-inference, Ignition（Flare 构建期）, Helios（Flare Rust 运行时）, PROMETHEVS, compress-then-correct, correction plane, PolyStrata, VecSzn, incoai/splash, Splash 1.4.0, splash-24gb,
cache-aware expert routing, KV spill to SSD, NemotronLabs VoiceChat-11B, multi-session duplex, max_sessions, MMQ gate/up fusion, M5 MacBook Air, Lure-TTS, Lure-TTS-Turbo, Tesslate（模型，不跟）,
Nanbeige4.3-33B（模型，不跟）, CVE-2026-116096（安全公告，不跟）, Pocket-TTS, Lumabri, ROCm Infera, AMD-AGI/Infera, AMD Infinity Context, rocm-aic, Anemone（1★，不跟）, lean-qwenflash, mini-deepinfer,
token-exchange-neocloud-in-a-box（不跟）, TrustedRouter（不跟）, Disaggregated Quantization, ODP, Optical KV Cache Network, FPoT, Mercury 3, jax-linear-attention, dspark-local-bench, KVTC（2026-03，非新）, AbliteratedOutTheBox（不跟）
<!-- 2026-10-27 新增（查证过的，含判定"不值得跟"的） -->
RMS（RMSNorm 缩写，不跟）, EEG（脑电，不跟）, S3AC（RL 算法论文，不跟）, cross-request KV cache exposure, KV pool vs context length check, set_finish_with_abort, deferred KV release, disaggregation-enable-kv-checksum, KV checksum, kv-canary, KV page tags, zero KV pages on release, abort-ACK, bounded Mooncake transfer batch, sFNX, position-split attention K/V, in-graph PCIe ring reduce, non-power-of-2 TP, FlashHead（Embedl，2025 老项目，已有 vLLM 插件，不跟）, TensorRT Edge-LLM, Embedl, velox-inferer（`Oceania2018/velox-inferer`，Rust 消费卡引擎 + CPU oracle，信号弱，不跟）, ConvFill（语音 agent 快慢双模型，应用层，不跟）, Zest（Lemonade + Pi 打包 GUI，应用层，不跟）, hallmark / TradingAgents / SkillSpector / claude-seo / andrej-karpathy-skills（Trending 上的 agent skill 类，不跟）, Qwen investigation traces（Cohere 的模型行为调查，不跟）, neocloud collapse（不跟）, 4-way hyper-connection（Qwen4-27B 传闻）, dSpark schedule distillation（VILA-Lab dLLM 方法，和 DeepSeek DSpark 重名）, LoopFold, WorldPager, megakernel composition, megakernel-stable / receding / advancing / averse, Triage tile tiers, miniTE, Stateful Streaming Generation

<!-- 2026-10-28 新增（查证过的，含判定"不值得跟"的） -->
LFM3, LFM3-1.7B, LFM3-VL-2B, LFM3-Audio-2B, LFM3-Omni-2B, d1-2B, d1-omni-2B, tri-hybrid（gated short conv + SWA + global attention）, gated short convolution, head-wise gated attention, partial RoPE, sandwich normalization, SRAM（存储器，不跟）, MSE（均方误差，不跟）, PDRVLA（VLA 模型，不跟）, IOI（信息学竞赛基准，不跟）,
Delta Inference Engine, delta-inference-engine, molten, Qml-router（3★，不跟）, KvSpy（0★，不跟）, nanoserve（教学仓，不跟）, qwen38-flash-next-flare, Survival LLM（产品，不跟）, Hob（on-device 助手，不跟）, llmrun（不跟）, Ubicloud, tool-strict-level, XGrammar structural tag, KV share over Ethernet, replica delta,
Channel Selection for MoE Decoding, ternary sketch, top-k channel selection, Prox（通道选择基线）, Morph（Request-Adaptive hybrid execution）, request-adaptive layout, prefill-oriented gating, hybrid-aware context caching, DCKV, learned KV codec, transform coding KV, PipeLink, contract-guided linking, kernel component contract, CRISP（MoE 剪枝+调度）, TAO（tool-aware scheduling）, tool-return readiness, EdgePace, CoS-VQ, shared-scale VQ, MSLA（Multi-State Linear Attention）, second-order routing, Metacognitive Decoding, TDLM, temporal self-conditioning, HiLo-RD, On the SPOT, commit-order prediction, p-DCIM（Ising machine，不跟）, floorsweeping, wave-aware clustering, DSMEM, SLICE-CiM（不跟）, Heads of Security（不跟）,
NEXTN, Humming MXFP4 backend, SGLANG_ENABLE_FP8_LM_HEAD, online FP8 LM head, KVCM2, sparse attention arena, host-backed sparse pool, nvMMH, nvMatmulHeuristics, autotuner tactic pruning, Gated DeltaProduct, GDP chunked prefill, Householder sub-step, cake_gdp, Lamport transport, NVLinkOneSidedAlltoAll, only_ops autotune, screened lm_head, FP8 screen, Tetris（vLLM 内部基准，不跟）, cprr（AITER cp round-robin）, DCP fp8 gather, Host L2 write-back, kvstore-write-policy, EAGLE-Harness on AMD, tree attention cascade, draft LM head MXFP4, HY4 Preview（模型，不跟）, group32 W8A8, Marlin W8A16, Ming3-ASR（模型，不跟）, MiniMax-M3.1-Flash（模型，不跟）, Engram peer_read, in_one_nvlink_domain, SWA group metadata fill, PodCliqueSet, Grove orchestrator, Token-Aware Autoscaling, TPU v7 SGLang recipe, remote_accessible（EFA）, pipelined slice preparation, NVMe-oF initiator, residency affinity, seq-len bucketed graph variants, hicache-mamba-size, forward-pass decode interference metrics, multimodal routing labels（kv-events）, CPU-less HBM NUMA binding, SGLANG_CPU_MEM_BIND,
Ling-3.1-flash-1019（模型，不跟）, Spark-X2.6-1.7B（模型，不跟）, MiniCPM-OCR-Jev（模型，不跟）, Artificial Analysis Index v5（不跟）, Statistically Lossless GGUF, effectively lossless quantization, --models-memory-max, /v1/realtime（llama.cpp）, k-pool sparse selection, GGML_OP_TOP_K_MASK, Nvidia per-GPU software fee（新闻，不跟）, abliterated DeepSeek providers（不跟）

<!-- 2026-10-29 新增（查证过的，含判定"不值得跟"的） -->
DRA, Dynamic Resource Allocation, ResourceClaim, ResourceSlice, pcieRoot, matchAttribute pcieRoot, dra-driver-sriov, DRANET, GPU DRA, SR-IOV VF, hyperconverged CephFS, rook-cephfs, Rook, kvcache-fs, AudioVAE, AudioVAE NPUGraph, NPUExactGraphRunner, use_shared_pool, Int64（泛用，不跟）, Int64 flat slot, SVE（Arm 向量扩展，泛用）, SVE 256-bit q6_K GEMM, KleidiAI SVE,
Sakana Namazu, Namazu, nccl2, rewritten NCCL backend, flight recorder, TORCH_DIST_USE_NCCL2, NVGEMM, Cuspy, Tensor Data Mover, torch.distributed Transport（NIXL 后端）, MPS grouped_mm gemv, Nemotron-3.5-Transcribe-30B-A4B, Granary v2, NeMo-Speech.cpp, Artificial Analysis v5（不跟）, benchmarker's dilemma（不跟）, Miles（LMSYS RL 框架，已知）, Harbor（sandbox 编排，不跟）, E2B microVM（不跟）,
Global Frontend（Dynamo）, pool selection, session affinity policy, affinity selector, peakDecodeThroughput, decode calibration, rate matching P:D, Token-Aware Autoscaling（已 GA）, LPX GetLoad, worker withdrawal controls, LocalEngram, LocalEngramBuffer, DEEPINFER_ENGRAM_LOCAL, SharedTorchMemoryPool, copy_tensors group allocation,
ReqKvInfo, cp_kv_layout, KV layout registry, load_tp_by_experts, EP-to-TP transform, NixlTransport, MooncakeTransport, kv-canary pass-through, prompt KV weight versions, LoRA dual graph, SGLANG_ENABLE_LORA_DUAL_GRAPH, fp8_w8a16_mm_xe20, Xe2 W8A16, Arc Pro B70, AITER ASM MLA decode gfx1250, SGLANG_AITER_MLA_GFX1250_ASM, Gluon sparse MLA gfx950, SGLANG_OPT_DSV41_SMALL_BATCH_SPLIT_K, native block32 DeepGEMM SM120, Unlimited-OCR v2, Unlimited-OCR-2, DASH attention, page-aware RoPE, TeleOCR（模型，不跟）, StartLux Instant（模型，不跟）, Laya decision pooling,
mega_moe_v3 rank routes, cake_mega_moe_v3, PACKED_M64_N8, tinygemm_bf16, kimi_k3_fused_router, kimi_k3_latent_moe, cake_fmha _PX programs, Frost FP4 wide-load decoding, Frost invalid routes, ClampedRelu2, ghost tokens（autotune routing）, GDN prefill SM110, Jetson Thor GDN, QSA SM80-SM90 FP8/BF16 caches, prims-TS MoE regressions, Rubin MegaMoE decode, cuDNN tactic fallback profiling,
--min-kv-split, moe-cutlass-fused-finalize, mfma-schedule, Gluon buffer descriptors, per-page buffer descriptors, Triton variant warmup, GDN replay commit cp.async ring, moe_finalize_gate_add, fewer launches per decode step, eagle_chain_prologue, GroupTableStacks.fill_decode, EAGLE-4 shard top-k gfx950, HIP EAGLE-Harness, DeviceChain, RSAG signal pads, CCCL 2.7 routing, gluon_petit MegaMoE,
mirror_source, CPU offload region mirror, P2P KV-offload e2e matrix, async EPLB interval, Fast Start weight-cache daemon, CUTLASS block FP8 cache restart, GLM low-latency BF16 GEMM SM100, qwen4_exp skinny GEMM TP1, Muse Spark two-stage MoE API, column-sharded stage 2, VLLM_ROCM_MUSE_MOE_COLUMN_SHARDED_DOWN, FlyDSL QSA K1/K2, FlyDSL host launcher reuse, W4A16 scale/zero-point carrier, gfx1151 asymmetric W4A16, EPD metadata-only inputs GLM-5.3-Flash,
error-driven congestion control, byte-window admission, MLU DMA-BUF RDMA, read lease renewal on put, chain-head eviction, LeaseEvictionIndex, io_uring sub-batch drain, cross-logical-node P2P probing, P2PDMA kallsyms false positive, EFA handshake lock bound, client offboarding sweep,
Resumable prepare phase, SupportsResumablePrepare, latent cache continue_from, continue_overlap_frames, YuE2 AR KV reuse, NAR prefill CUDA graph, SAM 3 / SAM 3.1 segmentation（vllm-omni）, /v1/images/segmentations, VoxCPM2 weight_norm removal, pinned stop-mask D2H, vllm_queued_ms split, input wait vs schedule wait, NPUFishOmniModelState,
redux.sync warp reduction, concurrent JIT autotune compile, SM120 heuristic calibration, DG_JIT_FORCE_LAYOUT, compact recurrent state pool（lmdeploy）, Intern-Decision（已知）, MetadataExtension, ExtensionRegistry, AttentionMetadata extensions, dp_rank KV metrics, TRTLLM-Gen MoE leaves removal, Modeling V2 Pareto（Qwen3.8-Flash-Next GB300）,
mini-engine / llm-inference-engine / inference-engine（从零教学仓，不跟）, LLM-INFERENCE-ENGINE（Rust CPU 教学仓，不跟）, CSA2（已知）, SWA Bounded Replay（已知）, 1M context Qwen4（传闻，不跟）, Gemma 5（传闻，不跟）, RISC-V CPU inside Qwen weights（趣味，不跟）, Doom inside Qwen weights（不跟）, Mac Studio M5 Ultra 512GB（硬件新闻，不跟）, EmbeddingGemma-2 PCA head（不跟）, MOSS AMA（不跟）

<!-- 2026-10-30 新增（查证过的，含判定"不值得跟"的） -->
SDSA（FlashInfer 一头 indexer + MQA core 的稀疏注意力系列 PR）, single_head_paged_mqa_threshold_select, threshold Top-K, thresholds_from_sample, gather_key_sample, quantize_write_index_k_nvfp4, TaoMate-H3（淘宝直播 AIGC 基于 MiniMax-H3 的音视频联合流式生成 LoRA）, Self Forcing, WMMA（AMD 矩阵指令，不跟）, 64-deep WMMA, RDNA4_M（gfx1170/gfx1171）, MTE 直写（昇腾 Memory Transfer Engine）, URMA（昇腾 Unified Remote Memory Access）, SpecSlot（不跟）, GiB（单位，不跟）, ELR（Effective Learning Rate，训练，不跟）, DMD / sDMD（扩散蒸馏，不跟）,
Mistral Large 4 开源权重, Mistral-Large-4-1T-A52B, cross-layer KV sharing（9 层 NoPE 读第 35 层 latent KV）, LeRoPE, DSA top-2048 indexer 44 层, top-k 跨层复用, logit soft cap 30, HiSparse cross-layer, Decode Context Parallelism（DCP）, Prefill Context Parallelism（PCP）, PCP4×DCP4 prefill, MI350 a4w4 specialized decode, TPU v7x 16 chips, llama.cpp sdpark, deepseek-recipe RecipeEncoder,
PhOSv1, GPU-context deduplication, API remoting, model sleeping tax, Rimuru, memory views, elastic expert offloading, DolphinRouting（簇级二元路由 local/remote prefill）, DWISE（dLLM 按剩余去噪工作量调度）, dLLM-KVQ, TRACE reveal trajectories, GGA（Global Gradient-aware Allocation）, Pure-Write Sliding Window, Soft-MTP, KL gradient-recovery trick, TextSeal2（投机解码下不变的水印）, Glance（生成器自带 reranker、共享 prefill）, NORmal / 3D FeNOR flash main memory, LPDDR6 rank, Parallel Loop Transformer, Only Accepted Tokens Count（投机解码能耗核算）, decode length prediction limits, LOWN certificate-guided visual routing, Hessian-guided PTQ, Turing-20B-A2B（不跟）,
llm-scaling-manager, analytical autoscaler, warm pool, H-Net, dynamic chunking, Cartesia, SkyPilot Topology-Aware Scheduler, NVL72 16-node slice, in-place recovery, automatic defragmentation（SkyPilot 商业平台，不跟）, Qwenputer（RISC-V CPU inside Qwen3.5，已知不跟）, Sleep framework（Google 持续学习，不跟）, LLM Voice（Fowler，不跟）, Simantic（不跟）, Overtone（不跟）, Lasm（不跟）, MicroZig no-AI policy（不跟）,
tokenspeed QCP zigzag sharding, QueryShardPlan, numerics envelope, register_numerics_envelope, aligned State checkpoints, checkpoint_granularity, --chunk-prefill-kv-size, Prefill KV-page budget, WorkspacePool, Host load-back fence, layerwise_load_tracker, write-back eviction placement, vendored Kimi-K3 router, cutedsl FP8 blockscale autotune, M bucket, safe weight discard / reload, cpu_backup / discard policy, FlashInfer 0.7.3rc1, cake_causal_conv1d_kcp_multi, halo exchange, D576 sparse MLA head schedule, cake_warp_decode pre-wait-claims, Qwen 3.8 Flash-Next block extend/prefill, FROST block, cake_gemm_allreduce Lamport flags, FLASHINFER_FP4_GEMM_DISABLE_STREAM_K, stream-K nondeterminism, grouped_mm m_indptr 128-aligned, det suffix backend names,
vLLM PLE disk_offload, --engram-config, Rust Frontend gRPC Render, vllm.Render, DetokenizeStream, generate response envelope, EP group prefill/decode switching, pd_role, NCCL weight transfer empty_cache, kpool sparse indexer int copies, MRV2 draft kernel_block_sizes, verified token count, vllm:spec_decode_num_verified_tokens, --cancellation-rate, Mamba-1 LoRA rows, fused_deepseek_v4_qnorm_rope_kv_insert CuTe DSL, FlashInfer one-sided workspace teardown,
SGLang PendingFinishes, drain_pending_finishes, retire_finished_req, LFM3 SGLang, Hy-Nomas INT8 DiT / FP8 VAE, PixelUMM, Triton tensor descriptors（extend attention）, SGLANG_USE_TRITON_ATTN_TENSOR_DESC, Ascend EPLB, NZ layout, CBB（Compute Building Block，Xeon 核绑定）, NPU graph runner removal, minimax_decode_topk tie-breaking, aiter FP8 Q target_verify, ReplaySSM one stage gfx950, async_h2d_stack, argmax prefill draft, scheduler_iterations_total, ModelExpress object-store, remote_instance,
Dynamo KV events dynamo format default, image-aware KV routing EPP, mm-routing, Global Router DynamoDB session affinity, ReplicaSync gRPC, PoolRelay, DGDR Pareto search, deferred endpoint registration, policy-version taints, OpenEngine sidecar video, engine-metrics PodMonitor, recipe-based DeepSeek encoding,
TRT-LLM 4x CuTeDSL FP4 MLA decode, TRTLLM_FP4_MLA_4X_STATS_DIR, context-first BF16 KV transfer protection, TRTLLM_ENABLE_KV_TRANSFER_LIFECYCLE_ENFORCEMENT, per-encoder attention backend, encoder_attention_backend, breakable prefill CUDA graphs multimodal, MiniMax-M3 NVFP4 decode megakernel modeling_v2, RuntimeHooks, packed step inputs, step_inputs_scatter, h2d_cache, bounded context logits CPU fallback, Sol-Attn Morton / Hilbert token order, GDN bounded prefill state workspace 32 MiB, cu_seqlens_cpu, no-KV-cache runner FlashInfer, FORCE_CHUNK context limit,
Mooncake receiver-advertised credit, transport session fence, coro_rpc P2P handshake, batch lock shard fmix64, TCP GPU staging pool, cudaMemcpyBatchAsync, submit_gather_write, multiple SSD directories bucket offload, .mooncake_storage_roots, offload owner parallel read, MC_OFFLOAD_OWNER_READ_CONCURRENCY, io_uring ring reuse, TENT observability, Hygon DCU EP/PG, hsa_amd_portable_export_dmabuf, P2P Remove/RemoveAll, Mooncake v0.3.14-pre-2,
vllm-omni busy RTF, stall ratio, session.stats.get, host-side codec sampling, VLLM_OMNI_HOST_CODEC_SAMPLE, H3 image encoding Conv3D trim, npu_group_norm_silu, FL2VA OOM, CosyVoice3 reference coalescing, Wan chunk IPC/NCCL adapters, Qwen-Image-2.1 FlexAttention NPU, sglang-omni parallel video decoders, torchcodec keyframe groups,
DeepInfer DEEPINFER_ENGRAM_NUM_QPS, DEEPINFER_ENGRAM_RESTRICT_RD_ATOMIC, Engram QP count, index_attn topk_block assertion, SharedTorchMemoryPool oversized alloc, ZOS seqlens correction prompt step, finished_payload leak, DeepGEMM SM90 MegaMoE cooperative, 64×256 tiling, 3FS arm64 StampedPtr / crc32c, DeepEP-Ascend L2 flush, lmdeploy prefix cache decode save first, --prefix-cache-decode-save-first, llm-d TPU v7 / v5p SGLang HiCache overlays, hicache-io-backend torch_tpu, llm-d topology contract, DRANET pcieRoot matchAttribute, UCX_TLS rc_mlx5, UCX_IB_ROCE_REACHABILITY_MODE, topology-affinity plugins, hairpin RDMA, tilelang TF32 rn cast, region-based kill reorder, layout div/mod simplifier,
llama.cpp OCP FP8 E4M3 GGUF, b12000, tensor staging buffer direct-io, Metal MXFP4 mat-vec fp16 bit trick, OpenCL iq2 Adreno, Hexagon UPSCALE, Limite 1B Violetto（已知）, Strata 0.2.8, Arc Pro B65 pair, R9700 four-card, transformers v5.22.0, Granite Switch 4.1.1（已知系列）, Adapter SDK, Project ProtoStar（不跟）, AnySpeechRecognizer / AnyDecisionModel（Apple 平台，不跟）, Red Hat Quay sizing（不跟）,
Kokoro voice clone 600MB, UkisAI Swift, Swift Ornith 9B, Swift GLM5.3 GSQ-RCO, Heretic v2（不跟）, Apriel-Voice-27B-preview, Hemmingway-1.5（不跟）, SafeAgents（不跟）, Metatron v1（机器人，不跟）, Qwen4 next week（Apsara，传闻）, Dell 96GB workstation（硬件新闻，不跟）, RTX 5080 removed（不跟）, deepseek-v4.1-flash -1017 silent overwrite（API 供应商静默换模型）, 10 coding agents cache reuse（agent harness 对 prompt cache 友好度）,

<!-- 2026-10-31 新增（查证过的，含判定"不值得跟"的） -->
uzu, trymirai, Weaver（trymirai/weaver 56.7M 适配器）, rollback-free tree verification, Trees from Marginals, lalamo（uzu 模型转换器）, QEngine（bpx03）, lookup drafts, PolyForm Noncommercial, vram-lend, /vram/lend, VRAM lease, Project Maya（GLM-5.3-Flash / DSv4.1 引擎）, Berth broker, talus（Strix Halo Strata 分叉）, h3-metal（MiniMax-H3 Mac 引擎，9★，不跟）, flash3090（GLM-5.3-Flash 1–2×3090 引擎，2★，不跟）, Pithos（LFM2 C 引擎，不跟）, tunguzka-llm（不跟）, Gufo（已知）,
AICR, NVIDIA AI Cluster Runtime, KAI Scheduler, NVSentinel, NodeWright, AgentGateway, Dynamo 1.4.2, NATS removed from default discovery, NemoClaw（NVIDIA agent 栈，不跟）, Nemotron Halloween（不跟）, Jev decision models（Red Hat / Apache Camel，不跟）, Ansible GitOps（不跟）, PipSqueak 3 / ShortSqueak（Character.AI 产品，不跟）, Black October（Interconnects 安全评论，不跟）,
WCX, compressed expert weights, wcx_max_tokens, FLASHINFER_SM90_CAKE_BF16_WCX_MAX_TOKENS, swap-AB early-start FC1/FC2, balanced MLA decode scheduling, PrimsTS balanced scheduler, admission gate（PrimsTS）, MIS（multi-item scoring）, prefetch_skip_step, next_kv_idx_base, page-table load overlap FA2 FP8 decode, cvt.rs stochastic rounding, fp16 subnormals SSM state, mHC（manifold-constrained hyper-connections）, mega_mhc, fast coefficient chain, cake_mhc non-deterministic autograd, cake_moe_grouped_gemm non-det, cuDNN engine 0 exclusion SM107, b_descale orientation, block-scale shape validation mm_fp4, device global scales（PrimsTS）, CTA-parallel static scheduler（SM120 MQA logits）, RTX PRO 6000 routes, runtime-batch MegaMoE policy, fixed-tile policy, W4A8 MegaMoE EP16, Rubin MegaMoE autotune v2 kernel_variant auto, short-KV one-stage FP8 paged context,
tokenspeed four-deep page pipelining gfx950, select_kv_splits 64, CuTe DSL K3 prefill conv tactics, parallel tactic / rolling tactic, Gluon EAGLE-4 gfx950, eagle4_shard_topk, eagle4_candidate_tail, packed FP8 MoE alignment（gfx950）, greedy top-k fast path（top_k=1）, bounded Host history eviction scan, KV events at completed prefix boundary, persistent MoE down projection gfx1250, 16-head DSA decode workgroups, FP16 split partials, DSpark draft attention Gluon gfx1250, write-back eviction placement（已知）, checkpoint retention, InferenceX BS64 hit rate, weight-memory-policy discard（已知）, weight-update commit protocol 2, check_weight_update, capacity victim scheduled this round, kRetractionSafeSteps, default decode ladder 160, --max-cudagraph-capture-size, supports_aux_capture, require_aux_capture, EAGLE3 aux taps, rank sort runtime loop（TOPK 2048 编译 33→1 s）, 16-column head tile FP8 QSA Rubin, Triton specialization gaps, static all-to-all dispatch map placement, DeepSeek V4 removed from tokenspeed,
MoRI EPv2, --all2all-backend mori, VLLM_MORI_EP_V2, CCO symmetric-memory window, LSA team, InterNodeV1LL, resolve_activation_dtype（AITER）, a16w4 / a8w4 / a4w4, batch-invariant DeepSeek V4（BI）, VLLM_BATCH_INVARIANT indexer sort, BI compressor, separate K/V head slots, flashinfer_separate_kv_head_slots, LBHNC, PP push prefill indexer layers, draft_lm_head_quantization DSpark, share_target_lm_head, fused AR+norm+quant Qwen3.5 TP>1, 192 quant kernels fused, fused norm+quant MXFP8 MiniMax-M3, restore_routed_experts_rows, max_whitespace_cnt, runaway whitespace FSM,
SGLANG_OPT_DSV4_INDEXER_TP_SHARD, indexer TP shard, 1M prefill 6.8 s index logits, direct linker layer-wise loads, batch_get_into_multi_buffer_ranges, batch_get_session_start, stores_to_linker, linker_offload_skip_prefix_len, PD decode KV write to linker, 2shot_push fused MoE finalize all-reduce, int64 extend attention KV offsets（2^31 wrap）, AITER Gluon chunk_kda gfx950, Inkling MTP draft state linker, JIT softmax / argmax（MyGO agent）, Nomas KV budget memory_reserved, Ascend dynamic EPLB（已知）, get_mla_decode_shape_support, _MLA_ASM_CPRR_NATIVE_QLENS drift, SGLANG_OPT_DSV41_TARGET_METADATA_EARLY candidate_filtered, StreamExecutor deadlock, DSpark compact mode NPU, token-tiered graph replay,
Dynamo Global Discovery Service, pool_discovery, PoolDirectory / ReplicaDirectory / PoolRegistrar, --pool-discovery registrations|karmada|mcs, --registration-storage, EDF queues, earliest-due-first policy class, indexed cancellation, controlled delay, class TTFT budget expiry, Guard-backed KVCR linker, --kvcr-state-agent-owner, inventory_lifetime=guard, router.prefetch（Mooncake KV 预热）, programmable KV, update_session / close_session, soft-unpin observed blocks, non-transferable Mooncake prefill results, FINISHED_LENGTH_CAPPED, Metrics Catalog（Dynamo）,
Mooncake byte-range Get, ranges_per_key, cpu_local_refs, chunk-mode CPU block announcements reference count, io_uring ring reuse（已知）, URMA module lifetime, XPU SYCL queue per copy, etcd TLS / mTLS, GIL release register_memory, Mooncake v0.3.14-pre-3, hicache-fs shared-storage tier, HICACHE_STORAGE_BACKEND, Mooncake DMA-BUF RDMA on GKE COS, precise-prefix-cache-routing TPU v7 overlay, CPU inference simulator（llm-d optimized-baseline）, KVCM2 sparse KV offload（DSv4 Flash / GLM5.2 decode-only）, pinned host history, GPU sparse arenas, TRTLLM_OPENENGINE_MEDIA_PREPARATION_LIMIT, LlmRequest fields removed,
vllm-omni OpenTelemetry tracing, pipeline/stage spans, --diffusion-offload-config block_paths, LayerwiseAwareStager, MAGI-2 27B text encoder offload, VAE module-level CPU offload, vllm_varlen_version_kwargs cache, MindIE-SD MXFP8 BF16 prefix fallback, prefix_bf16_steps, DLO lifecycle, vLLM 0.33.0rc2 alignment, Audio8 TTS Realistic 0.6B, Drama 3 speaker limits, DeepGEMM-Ascend 28/32/36-core MegaMoE, Ascend 950DT, constant-capacity modulo ring,
Strata 0.2.9, UD-IQ1_S / UD-IQ1_M DeepSeek sets, Strix Halo prompt 1.8x, Qwen3.6 warmup overflow, llama.cpp b12020, opencl fwht（已知）, opencl q2_0 Adreno, kv-cache rotation constants on GPU, batched tensor copy API（ggml）, gemma4 token_embd order, reasoning budget end tag, transformers v5.22.1（文档修补，不跟）,
Unsloth Dynamic v3.1, UD v3.1 preview, DeepSeek-V4.1-Flash-1017 GGUF, GSQ-RCO quants comparison（已知系列）, DFlash2 +17%（PSA）, vLLM PLE disk offload nightly（已知）, SenseNova-Loop-9B-Preview（模型，不跟）, Gemma-4-31B-Humanlike-Chat（不跟）, Fable 5 gguf（不跟）, Lawyer with too many GPUs part 3（2×DGX Spark + 3090，DSv4.1-Flash 2600 tok/s prefill / 322 tok/s structured）, Multidimensional Butterfly Effect（Cohere Qwen3.8-Flash-Next 评测质疑，不跟）, Qwen3.8 27B 16GB setup（不跟）, LFM3-Omni-2B WebGPU（已知）, PCB shortage（硬件新闻，不跟）, Radeon price increase（不跟）, Local AI in space（不跟）, ultra low temperature coding（不跟）, Swift 1.5 Flash Next / Heretic v2 / ReverseEngineer quants（不跟）, MOSS AMA（已知不跟）, PostgreSQL 19 AI burden（不跟）, Fishoid（不跟）, expo/skills / claude-seo / TradingAgents / karpathy-skills（Trending 噪声，不跟）, MERGE（CI 门控词，噪声）
Betelgeuse（Betelgeuse-AI，llama.cpp 分叉）, bel-cli / bel-server, VRAM expert slot pool, host victim cache, gate pruning（路由权重低就丢冷专家，Betelgeuse 已弃）, routing bias（Basalt flag）, tail skip（Basalt flag）, skip rank, engine lobotomy / 引擎级精度税, Ladders / Facts 任务评测（Basalt）, WebAI（Opera 本地模型 Web 标准）, Opera One WebAI early access, ik_llama.cpp PQ2_0（QK=128）, TQ2_0 / TQ1_0 / PTQ1_0, -rtr / --run-time-repack（ik_llama.cpp 8 行交错在线重排）, repack_ternary_to_prism.py, Hadamard sign tensors（Bonsai 2）, OpenBonsai（预告，不跟）, vast.ai Strata 并发基准（2×EPYC 7642 + 2×3090，8 流近线性）, Mage-VL-Cowork（microsoft，模型，不跟）, CrowdGPT（不跟）, Orkas（桌面 agent 应用，不跟）, hallmark / claude-seo / andrej-karpathy-skills / TradingAgents / AstrBot（应用层，不跟）, HunyuanImage-3 AR decode FULL CUDA graphs, emulate_precision_casts, DDR4（硬件噪声词）, elastic-ep scale-down, deactivate_ranks（Mooncake）, active_ranks bitmask, PREPARE → DRAIN → NIXL_RETIRE → FLIP_MASK, Dynamo DEP #13121, paged-experts auto（--paged-experts-num-resident auto）, cutedsl_h16（DSv4 native H16 sparse prefill）, H64-padded query, NIXL KV packing TP-heterogeneous, TEP4 prefill → TEP8 decode, cake_msa_icp_indexer, flashinfer.msa_ops, index context parallelism（ICP）, MSA indexer CP contract（vllm-project/MSA#46）, P128 / P256 page sharding, cake_alpha_moe round-4, cake_deepgemm_dense_mqa fp4:le32:short, WCX mid-round windows, Cluster Launch Control（KCP fwd_o）, retain_running_prefixes（vLLM CPU tier）, KVCR demote CPU-tier copies, valkey secondary tier, FlashInferCuteDSLW4A16Experts, GELU-tanh+Mul fused FP8 quant, CSF-compressed NVFP4 block scales, sleep/wake/reload model loader hooks, native generate request migration（Dynamo vLLM）, format migration hooks, structural-tag parser capabilities, KVP MLA prefix-history fused all-gather（GB300 NVLink multicast）, PrefixHistoryGather, epd freeze startup heap / aligned full GC, ROCr InterceptQueue, gfx1250 tiles per XCD, GLM-5.2 Wide-EP DEP8 recipe, p1w1d1w1 topology, hicache direct 100 GB/rank, coordinator alerting rules（llm-d）, IPP dashboard, mixed GPU generations NIXL handshake, b12021–b12032, opencl iq3_s / iq3_xxs Adreno, hexagon DMA 24-bit strides, LFM3 tensor split, Gemma 4 no letterbox resize, shared decision prefixes cap, Executor host path（TRT-LLM RL）, packed attention-DP synchronization, DMA-BUF MR wrap, TENT cross-subnet NIC pairs

<!-- 2026-11-02 新增（查证过的，含判定"不值得跟"的） -->
tandem.cpp, ewhacc/tandem.cpp, -cmoe, --moe-cache-mib auto, --moe-cache-margin-mib, Strata 精确模式 vs tail-skip 对照表, KV splice, session-level KV splice, STRATA_DS4_REORDER, STRATA_DS4_PROMPT_RESIDENT, resident-only routing, prompt-resident routing, 系统提示 diff 缓存, key sketch, rank-64 key sketch, sparse-per-step vLLM patches, HyperQwen ce9615c（已知仓）, TokenGate 前置剪 token（已知，被证明伤 agent 追问）, iqr quants（Radiance，已知引擎）, Radiance --max-num-seqs 1 thinking budget, gpu-unlock gpu_unlock.targets=all（已知）, Ampere FP16/BF16 issue throttle,
MyGO, Make your GPU-kernel Optimal, moe_route_warp, one-warp-per-token MoE router, Batcher network compile-time sort, redux max lane heads, agent-generated kernel PR 署名, Infernix AI disclaimer, Infernix windows-2026.11.01, Infernix WebUI Launcher, NVIDIA QAD FP4 Qwen3.8-Flash-Next-Infernix, --a4-activations, Infernix speed without precision shortcuts 表, Basalt 6-bit dense / 8-bit activations / 2-bit head screen（Infernix 的指控）, Ornith 1.5 122B NVFP4（已知系列）,
mailbox chain, Lamport mailbox kernel chain, k3_decode CuTe DSL chain（tokenspeed vendored）, TP8 decode MoE one chain, DSpark probabilistic drafting, --enable-block-rejection, block verifier（Sun et al. 2024 arXiv:2403.10444）, synthetic acceptance, dflash2_sample_path, verify_rows_no_filter_from_pools, verify_chain_row_decisions, IrisBackend.install_ordinary_all_reduce, reduce_ordinary, LAMPORT_TWO_SHOT_MAX_ELEMENTS, fp8_probability_shift, fp8_lse_shift, V_MFMA_F32_32X32X64_F8F6F4, --enable-frequent-state-checkpoints, --max-unproven-state-checkpoints, unproven checkpoints, plan_prefix_chunks, Chunks.boundaries, rope_pad_query in-place tail rotate, Qwen4-Exp GDN inside prefill graphs, --enable-state-checkpoint-in-forward, scrub_padding, triton_qsa_block_scores ragged slices, radix-sort closed-prefix candidates（Folly StableRadixSort）, tokenspeed:prefix_cache_queries / prefix_cache_hits, capacity victim quiescent rule, maybeRetractForCapacity, kRetractionSafeSteps, beam_kernels() SM90, BF16x3 router SM90, tl.num_programs persistent, tokenspeed-wire 0.2.0, cumulative probability C（--enable-output-cumulative-probs）, visual MoE routing bias_alt token mask,
SM120 dsa_indexer backend, backend="sm120", sampled-threshold scan + exact rescan, L2-resident row select, H512 FP8-Q/NVFP4-KV decode（Gemma 4）, runtime-split MLA reducer fixed windows, routing_metadata slot, TrtllmMoERoutingMetadataSlot, trtllm_moe_allocate_routing_metadata_multi_tile, populate_trtllm_moe_routing_metadata_, prims_ts_fp4_block_scale_routed_moe_precompile, untuned_moe_tactics, concentrated live routes resample（全零 warm-up autotune 偏差）, redundant expert slots（FlashInfer SM90 MXFP4 MegaMoE 动态 EPLB）, in-kernel planner, in-kernel weight copy, fp8_ue8m0_paged_mqa_logits_decode / prefill, cake_fp8_ue8m0_paged_mqa_logits, token-queue persistent programs, cluster launch control（_clc）, bitonic merge network candidate merge, msa_icp_decode_score_publish, finalize:n128_q8i_mlp16, AlphaMoE round-5 deep-ring pair kernel, ssm_state_indices small-bh, cute.sym_int64 stride, FMA contraction online softmax NaN, __fmul_rn / __hmul2_rn, cake_gdn_det_train_kcp, use_qk_l2norm_in_kernel, b12x compact inline MXFP4 CSF N128,
SGLANG_DSV4_TOKEN_PARALLEL_PREFILL, token-parallel prefill（ROCm DSV4）, attn_tp_input_scattered（已知）, w8a8_fp8 DeepSeek-V4 ROCm per-channel, fnuz 240 saturation, SGLANG_OPT_FP8_WO_A_FUSED_INVROPE CUDA UE8M0, MoRI-IO weight seed, --remote-instance-weight-loader-start-seed-via-mori, miles MoRI-IO P2P weight update, fastokens, FastTikTokenTokenizer, dynamo-tokenizers 3.1.0, U+017F 长 s 分歧, prefill_launched_reqs, leave_prefill_launched, PrefillBudget.available_chunk_tokens, MiniMax-M3.1-Flash AgentX 48/56 并发崩, Qwen4ExpMxfp8Embedding, PLE MXFP8 table, intel-ai AutoRound Qwen3.8-Flash-Next-MXFP4-BF16Attn-MXFP8MTP-PLEMXFP8-CT, Kimi-K3 NPU DCP compact AllToAll, npu_memcache DSV4 L3 C128, MambaPoolHost XPU SYCL, transfer_kv_mamba_lf_pf, sglang.kernels.arch, StartLux-Decision（已知）, /v1/systemone lodestar-letter-readout-v1, cosmos3 Sim-Bimanual KV（不跟）, MiniMax-H3 encoder SiLU padding fuse,
--monokernel（已知）, latency_specialized decode backend, qwen4_exp/amd/specialized_decode, RFC #60904 specialized decode, Kimi-K3 K1/K2 + MLA M1a/M1b FlyDSL, Engram gate sharding, wkv value slice all-gather, VLLM_ROCM_USE_AITER_FLYDSL_MXFP4_INDEXER, FlyDSL MXFP4 indexer scorer, fused_compress_quant indexer K writer, V4.1 decode metadata fuse + final HC collapse RMSNorm, Qwen3NextAttention prequantized FP8 attention, ROCM_AITER_FA FP8 Q/K/V, Mega kernels under batch invariance, Mega mHC fixed split, Mega Gate deterministic, cross-TP cache reuse namespaces, topology-specific direct layouts, TieringOffloadingSpec staged loads bound, drain_jobs AbortFetch, P2PSecondaryTierManager, _ABORT_ACK_TIMEOUT_S, FSOffloadingWorker ABC, GDS / cuFile offload worker, store_threshold once per request, vllm:kv_offload_stores_skipped, Muse Spark DSpark _context_kv_proj 回归, FlashAttention KV views cache data_ptr,
egm_strict, strict MNNVL EGM Store, transports/mnnvl/egm_strict, fork-egm, KVCS watermark eviction OpLog, MemoryEviction::OpLogReclaimer, --offloading_queue_use_bytes, --offloading_queue_limit_bytes, ≤1GiB iovecs io_uring_register_buffers（Linux 5.4 SZ_1G）, io_uring_prep_read_fixed degrade, MC_DEVICE_API_P2P_ALLOW_CROSS_LOGICAL_NODE, MemFabric SDMA Store, MF_STORE_PROTOCOL, XPU prepare_for_device_copy pin, TENT transport selection / admission metrics（RFC #4940 R5）, HP-TCP observability,
availability() Ready/NotReady/Lost, recover() worker re-register, withdraw endpoint keep model card, --grpc-startup-deadline-secs, --grpc-connect-attempt-timeout-secs, vllm.Inference NOT_SERVING liveness（vLLM #63870）, is_broken_stream, backend.disconnected, SIGTERM 截断报 finish_reason stop, format-owned migration hooks, GenerateExchange::migrate, Bound.migration, RequestContinuation, ENGINE_INFO_KEY, Migration::for_generate, dynamo-two-tier-cost-fn default（Dynamo 1.8）, dynamo-default-cost-fn, DYN_ROUTER_WORKER_SELECTION_POLICY,
startup failure categories（TRT-LLM config_input/resource/unsupported/model_load/runtime…）, _StartupTimer / _WarmupTimer, encoder admission bound（encoder_max_num_tokens）, DSv4 metadata torch.compile recompile, nondeterministic mHC split-K（trtllm-bench 14.3% spread）, _compute_gen_compressed_position_ids, Muse Spark Open NVFP4 core perf（TRT-LLM）,
CosyVoice3 packed flow FA2 / FlashInfer, COSYVOICE3_PACKED_ATTENTION_BACKEND, Flow hop prefix cache, HiFT batching, --enable-submodule-offload, SubmoduleOffloadBackend, OffloadStrategy.SUBMODULE, block-sparse attention adapters FA4（vllm-omni, 4.0.0b33, 75% sparsity experimental）, OmniPlatform.resolve_diffusion_attn_backend, MiniCPM-o capacity 32 MRv2, VoxCPM2 MRV2 default, DRVEXO Speech 8B（模型，不跟）, hift_cuda_graph_capture_shapes, murmur_hash32 seeded DSpark draws（Fun-CosyVoice3）, MirroredMarkovHead.draw_block, ExactVerifyExecutor,
DLC, Discrepancy-Lag Correction, training-inference mismatch two sources（engine numerics vs stale weights）, per-prefix score centering, ESS 50% resync, System-1/System-2 conditional interaction, predict-gate-execute-update, Apriel Voice 27B Preview（已知）, Mellum2.1-12B-A2.5B-Thinking-MTP（已知，num_nextn_predict_layers 1，1.4–1.8x）, b12034 webgpu scratch monotonic, GGML_SCHED_NO_REALLOC,
lmdeploy kv_connector lookup prefetch window, 103 ms admission latency, 3FS posix_fallocate shm（SIGBUS → ENOSPC）, hf3fs_iovcreate / hf3fs_iorcreate, DeepInfer anyres ImageLayout cache, tilelang PPU PDL gate, sm_12x shared-memory budget examples,
XQ / GSQ V2 quants（IndrasMirror）, DeepSeek-V4.1-Flash-1017-XQ-Uncensored, Qwen3.8-Flash-Next-Swift-1.5-XQ, pack-qfn45, IST-DAS 1.75 bpw, ISTA-DASLab IQ3_S GGUF, Threadripper 3990X 四通道 128GB（硬件，不跟）, EPYC 7443 H12SSL-NT（硬件，不跟）, iommu=pt prefill +3.5%, APBDIS SOC P0, PCIe Ten Bit Tag, -ub 1024 relay halving, ipmitool fan thresh（不跟）, exl 3.5bpw（已知系列）,
Heretic 2.0（已知不跟）, GLB-3D-Coder（不跟）, Silencio-2 18M TTS（不跟）, Ava in-browser LFM3-Omni WebGPU avatar（不跟）, LFM3 Omni 2B（模型）, QwenBend（不跟）, llama2.c on iPod（不跟）, GLM 5.3 Flash hilarious（不跟）, Gemma 4 E4B assistant（不跟）, Coding is solved（不跟）, hardware buying attention（不跟）, 109M image-text alignment（不跟）, DeepSeek super-agent design（agent，不跟）, FreeToken（已知，15.7k★ 今日 trending 不计新）, AiSOC / hallmark / claude-seo / karpathy-skills / TradingAgents / ghostty（trending 非 infra，不跟）
<!-- 2026-11-03 新增（查证过的，含判定"不值得跟"的） -->
ACLNN（昇腾 CANN 的算子 API 前缀 aclnn，已知生态不跟）, HALOps, PaddlePaddle/HALOps, --linear-backend halops, group_wise_quant, MXFP8 MegaMoE online quantization, Latent Sparse Attention, LSA（Latent Sparse Attention，区别于 NCCL LSA）, D-LSA, Prefrontal-AI, 10M-token attention, Engram RDMA GET provider, Engram EGM sharing across P/D, node-sharded Engram CPU storage, Global Frontend replica sync, --replica-sync, ReplicaHub, HeadroomPicker, session affinity global router, decode terminal no longer waits for prefill, QCP（query context parallelism）, KVP/DCP for PD, control round 17x（tokenspeed Rust control thread）, unified host/device eviction planning, confidence verification（DSpark --speculative-verify-policy confidence）, segmented CUDA graphs, TP-split draft fc multicast all-gather（SGLANG_OPT_DFLASH_SPLIT_FC）, paged-experts no staging copy, Paged Experts（SGLang opt-in）, SGLang low-latency mode（megakernel / monokernel 插件）, sgl-nvidia-mega, sgl-amd-mono, quantized MoE LoRA engine, XPress refiner, FLy lossy verification, draft_lm_head_quantization, lookahead block hashes, ROCM_OCTAVE 3-4 bit KV, /v1/embeddings late chunking, output_mode derender, vllm-openai efa image, legacy NVFP4 NCCL GIN N2R2, N72/N80 token tiles（SM90 MegaMoE）, nvMMH tactic pruning, DFlash TRTLLM drafter attention cold-page compression, DeepInfer SM90 H20-3E RFC, AICPU JIT URMA/UBMEM（DeepJIT）, reserve step budget for waiting cached-KV requests, lmdeploy top_k default off, Model Integration Contracts（MIC，transformers 测试规范）, Ray on Accelerators SIG, MAServeBench, ProVe proposer-verifier decoding, BYOD AR-to-diffusion conversion, FLAMIA（训练侧 MX attention）, Wave Forcing（视频生成，不跟）, Library of Layers（LoL）, KVARK Sparkle（模型，不跟）, Qwen4 open-source statement（新闻，不跟）, weight-space programming（研究争论，不跟）, Amazon GPU 订单取消（新闻，不跟）, DeepSeek V5 Ascend 预训练（新闻）, capy-flash 9 bugs eval（已知引擎）, Maya-XS / SAGE-EXL3（M3.1 Flash 量化，不跟）
<!-- 2026-11-04 新增（查证过的，含判定"不值得跟"的） -->
LeanSparse, coarse-to-fine indexing, indexer key offload, ExactLoop, looped LM serving, Ouro, Huginn-0125, rounding fences, LoopVQ, loop-axis KV redundancy, workload-static OCS, optical circuit switching, OCS, GXNET, SpecPilot, ForgeKernel（kernel agent 跨轮积累知识，归入 Kernel Autoresearch 线）, ToolSched（本机多 agent 的 Shell MCP 调度，应用层，不跟）, LoCo（推理压缩训练法，不跟）, SSSM, semantic state space models（「不需要长上下文」论文的概念，不跟）, DeepMem（字节级多尺度 LM 架构，不跟）, MFU（已知指标）, MBU, RAII（C++/Rust 惯用法，不跟）, AdamW（训练，不跟）, Muon MoE balance（训练，不跟）, just_in_time decode allocation, spec_kv_layout, DWDP Level Zero VMM backend, kv-canary XPU fallback, dynamo retained GPU KV reuse（D04–D31 栈）, donor hints, certified transfer source, FABRIC banks, CUDA IPC cache banks, boundary tree RAII holds, owner copy-in blocks, 3FS USRBIO L3（tokenspeed）, Eagle drafter prefill CUDA graph replay, PDL decode glue kernels, Cake MegaMoE W4A4 SM120, msa_ops ICP indexer, unified GEMM API（GemmConfig / GemmLayer）, hexagon LIGHTNING_INDEXER, hexagon TOP_K_MASK, llama.cpp NCCL multi-node TP, MTP hidden state save/restore, chatterbox TTS（模型，不跟）, Metis-1.6（模型，不跟）, Nemotron 3.5 Transcribe（模型，不跟）, gemma4 graph optimizations（llama.cpp #31356）, Basalt v0.2.1, NVFP4-DQ8, .basalt v2, Hydrogen-1.0（GLM-5.3 科研微调，不跟）, NemotronLabs RE-USE（语音增强模型，不跟）, Hy4（模型，不跟）, Revolut self-hosted（新闻，不跟）, Alchemy Inference（托管开源模型 API，商业服务，不跟）, StateBench（评测，不跟）, KVCache Meetup Korea, XCENA（CXL 内存创业公司，看是否出开源）, Route Anything（模型路由综述，不跟）, Maru（xcena-dev/maru）, remote_cxl backend, CXL shared KV pool, LMCache MP Mode, Furiosa-LLM, RNGD buckets
<!-- 2026-11-05 新增（查证过的，含判定"不值得跟"的） -->
Kinference, Kinference-AI, Buoyant（Linkerd 厂商）, token rate limiting, tenant cost tracking, inference policies, Together Compiler, TKCC, Polymorphic Inference, continual compilation, persistent engine hot-reload forward pass, mlxcel, lablup/mlxcel, Lablup, GPUWorks, flitai-io, flash-comm, self-synchronizing transfers, readiness-carrying data blocks, custom AR v2, D3D, Decoupled Diffusion Drafting, asynchronous speculative decoding, SpecCompact, slot-parallel semantic speculation, context compaction, SafeStart, active expert reduction safety cost, Systolic Linear Attention（TPU 上的 GDN/KDA 改写，区别于其他 SLA）, tile-grouped gated delta attention, SpecOPD, branch-parallel on-policy distillation, non-prefix KV reuse repair budget, combined sparse attention（sliding window + pinned prefix + top budget，hybrid 模型免训练）, Visual Token Routing, LooM, loop-invariant memory, Kimi K3.1 Pro（2.8T / 104B active，69 KDA + 24 DSA 层，1M 上下文）, Kimi-K3.1, token-sharded prefill, exact multicast top-k merge（SGLang DCP decode）, DCP8, NVFP4 latent + MXFP4 index keys, Aaronson-Gumbel watermarking, DSPARK watermark, RequestRetirer, QiuMike weight_cache（不跟）, MLOPart（DeepGEMM 启动握手组件）, SDAA（太初元碁加速卡软件栈，DeepInfer #274 WIP 平台骨架）, Rebellions RBLN NPU, RBLN SDK 0.12.0, mthreads（摩尔线程）RDMA/SR-IOV P/D overlay, FMA v0.8.0, coord-disaggregation DisaggregatedSet, GKE Pod Snapshots, Raptor（tokenspeed 指标面）, --prefill-decode-interval, CommManager（tokenspeed 通信抽象重构）, iris two-shot all-reduce, mora logprob order（不跟）, cuda_ipc_pool, mm_tensor_ipc, UMBP standalone mode, Mooncake Data manager v2, Store-RS parallel tensor read, UB batch submission all-or-nothing, x-dynamo-disable-caching（已知）, dynamo-kv-router crate split, CPU backpressure, cake_* kernels（FlashInfer Cake 程序族，已知系）, batch_invariant mm_fp4 / mm_mxfp8 / bmm_fp8, b12x MXFP8 linears SM12x, flash_attn_ext_rows, OCP FP8 E4M3 saturating ftype, ggml NCCL multi-node TP, DSV4_HC_PRE / DSV4_HC_POST（OpenCL）, drama-3 TTS, Chatterbox TTS, Nemotron 3.5 Transcribe, SSE（server-sent events，泛词不跟）, FPGA（泛词不跟）, TurnWise（流式视频 RL，不跟）, OFDM（无线通信，不跟）, PyRUA（机器人数据采集，不跟）, Ripple-65B-Preview（模型，不跟）, Axera 256-TOPS 盒子（硬件，不跟）, Hy4（腾讯，权重未出）, worktrunk（git worktree CLI，不跟）, auto-ontology（NVIDIA 语义图检索，应用层不跟）, spec-kit / gstack / hallmark / claude-seo / OpenMontage（agent 应用层，不跟）

<!-- 2026-11-07 新增（查证过的，含判定不跟的） -->
InferaSim, anchor-defining / transferable parameters（锚点定义与可迁移参数）, reduce-measure-restore（缩小实测后恢复多节点成本）, InferaSim mix planner（按延迟档位选配置）, XLA Serving Engine, XSE, XLA SavedModel, ZML llmd（既有引擎补源）, PrimusClaw（agent runtime，本轮不跟）, Redis Iris（agent context 产品，本轮不跟）

AOT（提前编译，已知技术不作新方向）, SIGS（llm-d 工作组文档，非推理机制）, ClassLRU（llama.cpp #31233 专家缓存八档衰减热度）, LRFU（缓存近期性与频次结合，既有算法）, SHA（哈希校验，泛词不跟）, DeltaNet（既有线性注意力架构）, SNR（信噪比，本文无线通信噪声不跟）, Saber（GGZ14/saber-engine）, StrataFlux（低比特基础加选择性精度流）, SpecCTMC（扩散语言模型精确投机采样）, SiliconForge（PD / AFD 部署成本模型）, HST（Hybrid State Transfer，跨模型 FA/REC/Conv 状态迁移）, DictLLM（跨层共享字典压缩）, PSI（Precision-Preserving Subtensor Inference，子块流式卸载）, Reshard collective（DTensor 到 DTensor refit）, NCCL M2N Reshard, REINFORCE Zero（对齐 kernel 后无裁剪 IS 校正权重滞后）, XM-Sparse（X-Mem + HiSparse，GPU 内存银行模拟原型，非量产芯片实测）, torch-abi-audit（LibTorch 稳定 ABI 审计）
KVGuard（KV cache safety checker）, KV shadow ownership / initialized-entry tracking（缓存块归属与已写位置检查）

<!-- 2026-11-08 新增（经一手来源查证） -->
ZYFA, Zyphra FlashAttention, lean P（以线性近似 FP8 编码替代指数计算概率）, two-wave ping-pong schedule（MI355X 汇编调度）, rounded row-sum normalization, HELIX（算子粒度异构划分，区别于固定 PD/AFD）, heterogeneous subgraph executors
RDNA3（AMD 既有 GPU 架构，不作新方向）, MageVL（MageVL-Cowork 模型名缩写，既有模型不作新方向）, Clef decision heads（Dynamo 原生 head 执行器）, decode_session_tokens（SGLang 容量感知会话放置）, per-band page ledger（统一内存页面占用记录）, reload_forward（tokenspeed 开发态代码热重载）, stream_window_batch_size（Drama3 流式窗口批处理上限）

<!-- 2026-11-09 新增（经一手来源查证） -->
Caminus, TrnRT, NKI layer megakernels（Trainium2 层级融合）, Superfluid（basecompute/superfluid，10 月既有 serving daemon，补记不作今日新项目）, baseRT（独立许可本地运行时）
Flide, exact state forking（决策推理状态分叉）, Confucius4-R2T2（稳定流式 ASR，模型研究，暂不跟源）, Longest Stable Prefix（LSP，ASR 稳定输出前缀）
ForkAttention（Flide 的 GPU 分支依赖索引）, NVKE（dsx-ai-factory/nvke，GPU 裸金属 Kubernetes 管理面 preview，未见直接推理机制，本轮只记术语）, NICo（NVIDIA Infra Controller，NVKE 当前基础设施 provider）
DeepEP Magic（PCIe EP 的 magic-value 完成协议）, DTPS（DiT-load-aware Type-Priority Scheduling，AR 队列按 DiT 负载重排）, PrefillAwaitingDestination（tokenspeed 的先算后等 D 分配状态）, group_peers_by_host（vLLM P2P 可选 host 故障域）, KvWriteDurabilityPolicy（Mooncake HA 写确认策略）, KvWriteResult（Mooncake 提交与未知结果区分）, SM107 QSA FP8 prefill（tokenspeed 额外 Q/P 舍入路径）, tencent/Qwen3.8-27B-DSpine-b16（11-07 草稿权重，11-09 社区浮出，非新算法）

<!-- 2026-11-10 新增（经一手来源查证；21 组术语/概念记录，别名合并） -->
Multi-layer Indexer, MLI（DSA 索引扫描与 attention 跨层重叠）, lagged indexer selection, clap.cpp, CLAP / CLaMP3 / MERT / MuQ（音频 embedding 模型族）, FlashOffloading（11-05 论文，Ascend910C 上 host-DRAM-centric KV offload，既有 vllm-ascend 源不重复挂）, Drex（既有决策模型族，10-14 发布，11-05 技术报告，不作今日新模型）, EnMaaS（Red Hat 内部 MaaS 试点，11-09 博客）, Praxis（既有 Rust AI gateway，9 月 CNCF 贡献，不作今日新引擎）
llama-modchip, Fractal-64（自定义 GGUF tensor，不兼容未打补丁的 llama.cpp）, Stockfish-PVS（llama-modchip 草稿路径）, SwiGLU-H2（llama-modchip 专家压缩/剪枝组合）, Intent-Aware Caching, IAC（按意图学习续聊概率与等待时间的 KV 驱逐策略，11-06 论文，补记术语，未作今日首发）
MoEShift, LES（Lookahead Expert Scheduling，继承 llama.cpp-omni 的 SSD 专家调度）, COO（coordinate 稀疏张量布局，Mooncake Reshard tiled-coordinate/value ranged read，既有格式不作新方向）, HOPE（Higher-Order Pruning of Experts，二阶专家交互剪枝）, Siris（系统仿真误差是否改变 serving 设计选择的评测）, sonic sampling backend（tokenspeed vendored sonic-sampler，top-128 候选采样）, K0 spec-window slot release（高 batch K=0 释放 hybrid speculative state 窗口，opt-in）, PageTableSpec（TRT-LLM KV 页布局描述，Open）

<!-- 2026-11-12 新增（经一手来源查证；先记拓源搜索发现） -->
Kinetic, RAD-1（本地精确投机解码）, Warm Start（Kinetic 持久化 recurrent 状态缓存）, Zero Wait（输入时提前 prefill）, Jacq, .jac（模型与 kernel 描述 DSL）, Hy4 Preview（Tencent/Inferact 11-11 公告：原生 vLLM 支持仍共同开发，不作已合入断言）
HellaSwag（常识续写基准，既有评测不作新方向）, MMLU（多学科知识基准，既有评测不作新方向）, SVD（奇异值分解，SinkState 用于压缩 recurrent state）, AUC（ROC 曲线下面积，既有指标不跟）, PTX（NVIDIA 虚拟指令集，既有技术不作新方向）, daily_stock_analysis（股票应用，不跟）, auto-ontology（既有应用层，不跟）
NVIDIA Snapshot（初始化 GPU 进程恢复）, PodSnapshot（Snapshot checkpoint CRD）, SnapshotJob（启动后创建 checkpoint 的 CRD）, SinkState（自适应低秩 recurrent state）, linear attention sink（线性层低维子空间现象）, REAL loss（直接优化真实接受长度的草稿训练目标）, Rao-Blackwellization（既有降方差方法，不作新方向）, EngineAgent（层级索引驱动端侧模型适配）, Functional Cache Divergence（跨模型版本 KV 复用的行为偏差）, SteerDistill（闭环教师引导的 agent 量化蒸馏）, SFU-Sim（MUFU 逐位数值模拟）, MUFU（NVIDIA 特殊函数指令，既有技术）, tritify（全整数确定性推理 runtime）, TorchTPU（既有 PyTorch TPU 后端，本轮补记）
MACaQ（层独立的 calibrated quantization）, MACaQ-R（保留标准 GGUF 格式的 code refinement）, Flip-Refinement（Hessian-aware 相邻 FP4 code 坐标下降）, Model DHT（模型 torrent 发现服务，既有分发概念，本轮补记）

<!-- 2026-11-13 新增（18 组，经一手来源查证；别名合并，含不跟项） -->
SGLang-Neuron, MegakernelSpec, SGLang Consortium（协作机制，非新推理算法）, neuron-chunk（整块 prefix cache）, kimi-prompt（整轮 prompt prefix cache）, CBTS（coverage-based test selection，TRT-LLM CI，不跟）, SOAP（二阶训练优化器，不跟）, FOAM（Factored One-sided Adam-Moment，训练优化器，不跟）, ODE（常微分方程，既有泛词不跟）, LazyWeights, Optical Broadcast Memory / OBM, Tap-and-Amplify, MOSCA, SoScale, Snoopie（NVBit 多 GPU 通信分析器）, CAAS（Chain-Advancing Action Scheduling）, KQuant（Nace/Kapitsa MLX 权重量化包，3.7x 指 KL 改善，非任务准确率）, SO-Arena（决策模型能力与可靠性基准）

<!-- 2026-11-14 新增（经一手来源查证；4 组，含不跟项） -->
inferlab（速度与量化质量联合评测，硬件表待首跑）, HMX（Hexagon Matrix eXtension，高通既有矩阵扩展，不作新方向）, APU（Accelerated Processing Unit，既有 CPU/GPU 集成处理器术语，不作新方向）, open-code-review（alibaba/open-code-review，代码审查应用，不跟推理源）

<!-- 2026-11-15 新增（novelty 搜索，经一手仓库查证） -->
Tokspur, Pack v3（Tokspur planar 权重布局，模型专用格式，不等同通用 GGUF 支持）
tiny-voca, Dizione（英语 phonemizer）, LLVQ / Tetra（既有 Leech-lattice 项目的新布局与结果，非新算法首发）, QADD（Disaggregated Quantization 的量化感知蒸馏，既有方向补记，不重复报道）

<!-- 2026-11-16 新增（novelty 搜索，经一手仓库/发布页查证；7 组，含不跟项） -->
HRX / hrx-loom（Hip Runtime Extended，ROCm/hrx-system，10-29 既有发布补源）, inferzero / arcinferzero（11-10 改名，Intel Level Zero 原生引擎）, QVB8 / QVB8R（逐元素 L∞ 有界权重与 KV 压缩）, certified KV cache（QVB8 跨 GPU 架构状态恢复，非通用输出等价保证）, FlashProve（anthropics/FlashProve，11-02 既有可证明推理研究原型，明确不维护，记术语不挂长期候选）, exact-match / clipped-gap acceptance policy（FlashProve 证明契约，非真实性证明）, DP4a（既有整型点积指令，inferzero 路径，不作新发明）

<!-- 2026-11-16 补记（8 组，脚本新词及本轮一手核对） -->
ACL（Ascend Computing Language，tokenspeed #3480 的 NPU 虚拟内存 API，既有技术不作新方向，PR 关闭未合入）, VNNI（既有 x86 向量神经网络指令，llama.cpp b12418 的 Q2_0 dot product，不作新方向）, cudamemcpy-tuner / CMT（pageable copy 的多线程多 staging-buffer 调参）, MMFlash（视觉依赖加权草稿训练，arXiv:2611.18482，11-13 提交）, inside-llm（GGUF lockstep / free token 与采样链可视化）, FlashState / mamba-frontier-checkpoint / GreedyDual-Size prefix eviction（vLLM #66881 开放集成，论文链接格式未独立核实，不作正式论文入选）, VBMI（既有 x86 向量位操作指令，Q2_0 unpack 路径）, stitch-skills（Google Stitch MCP 的 agent skills，应用层不跟）

<!-- 2026-11-17 新增（novelty 搜索，一手页面查证） -->
RightNow（GPU kernel lab 的开放模型托管 API，商业补源，非新开源引擎）, ELDR / expert-locality-aware decode routing（7 月既有论文，ATC 11-17 议程补获，非今日首发）

<!-- 2026-11-17 补记（脚本新词与论文一手核对，8 组） -->
CFG（Classifier-Free Guidance，既有扩散技术，不作新方向）, HalfCheetah（既有 RL 仿真环境，不跟推理源）, OpenRouter（既有模型 API 路由平台，今日 HF 集成，非新引擎）, MiSTiQ / MX-Hash（trellis KV 与 MX 元素重建）, SURMA / Network Per Path Ordering（细粒度 scale-up RMA 引擎与路径序）, GNoF（GPU-native NVMe-oF 完成路径）, LoopFill（looped LM 多 token 流水投机）, ffmpeg-skill（FFmpeg 编辑工具/MCP，应用层不跟）

<!-- 2026-11-18 新增（novelty 搜索，一手仓库查证） -->
Mjolnir / Mjölnir（Thor 专用 vLLM decode 后端，既有 11-03 测量，本轮补源）, fp6_e2m3（Mjolnir 6-bit KV 格式）, Garlic LLM（PS4 专用原生推理，本轮补源）, PM4（AMD GPU 命令包，既有技术不作新方向）

<!-- 2026-11-18 补记（脚本新词与一手论文/PR，10 组；APU 已知不重复计） -->
LaTeX（排版系统，Voxt 展示能力，不跟推理源）, NVLS（NVLink SHARP，多播归约 barrier，既有技术补记）, G2P（grapheme-to-phoneme，既有 TTS 前端技术补记）, TPHC（Tensor-Parallel Grouped Hyper-Connections，训练架构研究，暂不跟源）, PPO（Proximal Policy Optimization，既有 RL 算法不跟）, Spool（混合 VLM 逐帧仿射变换复合缓存）, LaFlash / CDA / Capacity-Driven Acceleration（QLC-HBF 活跃与休眠状态容量协同）, AscendGYM / STS / Speedup-Token Score（NPU kernel 优化预算评估）, Gemma 4 compact K=V cache（640 元素重叠 strided views，原型不等于上游合入）, quantization noise floor（引擎/重启/batch/kernel 漂移基线，2611.15671）

<!-- 2026-11-19 新增（novelty 搜索，经一手仓库/官方公告查证；3 组） -->
TokenWing / Run My AI（llama.cpp 派生 MoE SSD 流式专家引擎）, two-layer router prediction（TokenWing 未来两层专家预测与优先级 I/O，非新通用投机解码算法）, ElastiCache distributed KV caching / Valkey large-object L2（11-18 GA，LMCache + EFA/RDMA，共享 KV 层）

<!-- 2026-11-19 补记（核心盘论文与脚本新词，经一手论文核对；11 组） -->
Tideway（phase-aware RAM/VRAM 统一池）, LoopCache（cyclic loop KV cache 与 confidence-guided draft updating）, Cap-and-Track（refusal-driven dispatch，异步生产流量）, QDA（closed-loop quantization recipe search，非已释放工具断言）, Late Entry / Wake verification（深上下文缓存配合末端循环验证）, PQRS / Per-Query Routed Sparse Attention（逐 query 路由 key cluster）, experts_offload（Transformers #50717 实验接口，非默认已发布功能）, CriticNPU（硬件设计空间搜索的机理 critic，仿真研究，本轮不挂长期源）, DSE（design-space exploration，既有术语不作新方向）, CurvDelta / CurvLoRA（能力保留与遗忘的参数适配，训练侧不跟）, TSFM / PACT（time-series foundation model 与局部残差适配，时间序列训练侧不跟）

<!-- 2026-11-20 新增（novelty 搜索，经一手仓库/作者博客查证；4 组） -->
ANEMLL Forge hybrid / V8.2 / SPLIT+GPU（M6 上 ANE FFN 与 GPU mixer 分块流水，研究构建）, Kiln / kiln-webgpu / converted-weight cache（原始权重加载时量化，OPFS 缓存转换后字节，11-08 已发布，本轮补源）, Tensward（既有本地 serving 诊断与逐项调参 CLI，非新引擎，记术语暂不挂候选）, MAPLE / Manifold-Activated Pruning of Latent Experts（AmSach/maple，MoE 专家剪枝配合低比特 GGUF，区别于既有 Maple 同名记录；质量证据有限，本轮记术语不选入日报）

<!-- 2026-11-20 补记（脚本 9 个词候选合并为 7 组 + 研究及博客概念 9 组，经原论文/PR/官方博客核对） -->
DuplexEval / Omni-DuplexEval（omni 双工评测，judge 帧大小限制，非新推理机制）, DrainJob（Mooncake 已有排空迁移任务，本轮已合入 hard-pin 保留迁移）, HAR（Human Activity Recognition，IMU 应用，不跟）, AutoMaster / Skill-FT（后训练 teacher 干预系统，不跟推理源）, MoBA / FlashMoBA / LightningMoBA（既有块稀疏注意力与新 KV-centric 路由执行）, CRL（Continual Reinforcement Learning，训练侧不跟）, RHEL（Red Hat Enterprise Linux，既有操作系统不作新方向）, TideCache / Transparent Cache Pool / Cache Streamer（固定虚拟地址后的异构缓存物理页重分配）, FrontierReplay / state-only replay（结构边界精确 recurrent checkpoint，避免切断 prefill）, Aggron / Summarization Queue（队头等待期间择机局部摘要）, NariQ（agent 轨迹校准的 trellis 低比特量化）, AscMLA（MLA 单份 FP4 载荷的 K/V 非对称缩放）, NarrowSpec（草稿 residual stream 窄化）, compact update-log GDN migration（2611.26153，同权重 recurrent 请求精确追赶，摘要补记）, CompoundingKernel（2611.19230，kernel agent 逐问题档案与复合搜索，既有 11 月研究补记）, Together Storage Accelerator / TSA / ASTRA（集群 NVMe 对象缓存，权重/数据分发，区别于推理 KV cache）


<!-- 2026-11-22 新增（novelty 搜索，一手仓库查证；2 组） -->
Superlinked Inference Engine / SIE（既有多任务模型按需加载与 LRU 驱逐服务，补源）, FreeVideo / VDN-H3 / Video DeltaNet（既有低显存视频推理栈，10 月开源，11-10 v0.5.0，补源）

<!-- 2026-11-22 补记（脚本 2 个新词，一手发布说明/PR 查证；均不跟） -->
DIP（device-independent pixel，Voxt 分隔栏宽度单位，界面术语不跟）, OWNERS（llm-d 目录维护者配置，CI 告警归属，不是推理机制）

<!-- 2026-11-22 补记（本轮模型卡、官方博客及 PR 查证；8 组概念） -->
Inkling 2 Mini / inkling2_loop（共享循环权重、逐 visit KV 与 conv cache）, TML-d24-varloop-research / loop_num_passes / loop_share_cache（单 checkpoint 可变循环数与跨 pass KV 共用，研究用途）, tokenspeed kDisk（Device/Host 之下的进程内 NVMe 前缀层，不等于持久 L3）, KVCacheKind / kv_cache_kind_evict（Mooncake 按异构状态类型驱逐，Open）, prefix_cache_decode_retention_interval（vLLM 在 prefix_match_unit 哈希边界保留 decode state，Open）, access_mode read/write/readwrite（vLLM 分层 connector 读写角色）, Strata SQ-64 / SQ-96 / SQ-128（Hy4-Flash 专用量化包）, pool saturation Value target（llm-d 全池饱和率 HPA 目标，区别于 AverageValue）

<!-- 2026-11-23 novelty 搜索查证；含既有概念与别名，避免重复发现 -->
Ignis / ignis-webgpu（浏览器 JS/WGSL 推理运行时）, .ignis（分片权重打包格式）, OPFS embedding externalization（既有 OPFS 逐行外置词表机制）, Oceanus / Adaptive KV Cache Streaming V3（共享 ring 与多 slot KV 工作集）, a100-inference-hillclimb（K8s 噪声校准调参）, paired confirmation re-runs（配对复测，既有统计方法）

<!-- 2026-11-23 核心盘与 discover 复核 -->
Gall（Inkling 2 Mini 的 Rust/Metal 引擎）, MemOnce（最终层紧凑记忆与跨层一次稀疏索引）, HCCL（Huawei Collective Communication Library，既有昇腾集合通信库，不是新发明）

<!-- 2026-11-24 novelty 搜索，经仓库提交与版本说明查证；3 组 -->
JustFit 2.7 / justfit-llm（Splash 派生 Apple silicon 引擎，11-23 更新，既有项目补源）, LeapQuant GDN state compression（INT8 + rank-4 recurrent state，非逐字输出等价保证）, TQ4 window KV（首尾 BF16 页与中间 norm-corrected 4-bit codes）

<!-- 2026-11-24 核心盘与 discover 补记；24 组，经原论文/官方博客/PR 查证，含不跟项 -->
OpenDAL（既有统一对象存储库，Omni #10901 的 S3/presigned 下载，非新推理机制）
ReLU / clamped_relu2（既有激活函数；SM107 MegaMoE 新路径，不作算法首发）
YaRN（既有 RoPE 扩展，tokenspeed #3771 缩小 draft 位置表）
CLIP（既有双塔视觉文本模型，训练/检索侧不跟）
SSL（self-supervised learning，2611.31225 训练侧，不是 TLS）
LoopRes（loop-aware key 与 residual window，模型微调架构，暂不挂推理源）
IDM / FDM / LAM（inverse/forward dynamics model 与 latent action model，2611.30898 机器人训练侧不跟）
WSP / Weight-Space Programming（WeightCode，2611.25476，权重编辑研究，本轮不挂推理源）
ERNIE 5.5 Flash Preview（模型既有 ERNIE 名称，不作今日新术语发明）
vLLM-GR / beam session / BeamAttn（生成式推荐单请求多路径执行）
FlashIndexer（稀疏 indexer head 路由与阈值预筛，需轻量训练）
HCA / Heavily Compressed Attention（ERNIE 5.5 注意力结构）
Multi-Router Latent MoE（ERNIE 的多路 router 与 latent expert 结构）
MultiMax output head（分段 logits 变换与单 pass 融合）
TOP / True On-Policy RL（SGLang/Miles trainer-rollout 数值契约，权重滞后仍需处理）
CPA / Corrective Prefix Attention（预计算候选交互后按因果前缀选并行草稿）
DECAL / commitment risk / parallelism tax（dLLM W4A4 在真实缓存解码器下的校准与提交温度）
NFA / Near-Far Attention（按区域检索的稀疏注意力）
GC-MoE K3（双 Green Context role graph，单层合成形状实验）
ANOR / Early Streaming Buffer / ESB（GPU 热 KV + PNM miss 与 KV 回填解耦）
NoHairCache（一次模型校准的幂律 KV 驱逐，小模型质量实验）
KernelShift（CPU kernel agent 面向 Neon/SVE/SVE2/SME2 的适应性基准）
Feedback Shortcut（latent feedback Transformer 的 state alignment 与流水纠正，小模型研究）
Loop-PP（depth-recurrent 模型循环 stage 的 pipeline schedule，训练 1F1B，不作 serving 加速）

MixFold, output-channel grouping（面向移动 NPU tile 的混合精度分组）

<!-- 2026-11-26 novelty 搜索，一手仓库查证 -->
inkling-4090-engine / Astral SM89 port（非官方 Inkling 2 Mini RTX 4090 分支）, legacy/non-blocking stream upload ordering（既有 CUDA 流同步正确性问题，非新算法）

<!-- 2026-11-26 discover 与一手论文/发布说明复核；12 组，含不跟项；NVLS 已于 11-18 记入，不重复新增 -->
LongCat（既有模型族；Omni #11236 为 tiny-diffusion 启动修复，不作新方向）
UTF / UTF-8（既有字符编码，vLLM #63668 的增量 detokenization 边界，不跟源）
RAON / RAON-1-mini（llama.cpp v1.1.0 支持的模型，非新推理机制）
MoLT / MoLA / U-MoLT / MoL-Hybrid（循环间 KV 选择性记忆与单遍解码，2611.34923，小模型架构研究）
LiDAR（既有激光雷达术语，2611.34724 为重建应用，不跟推理源）
DocSEAM（Document Selective Enrichment via Anchored Masking，2611.34420，多页 VLM 训练适配，本轮不跟推理源）
DFly2 / index sharing（草稿共享 target 稀疏位置选择与 KV，无独立草稿 cache）
PipeAxes / layer-sliced prefill（计算批宽、层切片深度与传输行组解耦）
Any-Rate / coded bit-planes（扩展 Hamming code 位平面实现半 bit 嵌套量化）
FlyingStart（冻结 recurrent-depth 模型的跨 token 线性 warm start）
Libtt / libtt.so（Tenstorrent PJRT 共享库与 XLA 框架接入）
inference-optimisation hillclimb（HF Inkling 实验的 control-candidate-control 配置搜索协议）

<!-- 2026-11-27 novelty 搜索，一手发布说明查证；2 组 -->
FLYX / flyx（enwove 的 C++/CUDA 单文件本地引擎，自动 GPU/RAM KV 放置）, RustingStrata（RustingStudio 的既有 Rust 引擎，1.4.x 新增批量服务及 GPU vision，区别于 Niko1221/Strata）

<!-- 2026-11-27 核心盘一手查证；4 组，连同 novelty 2 组共新增 6 组 -->
Stable Gated DeltaNet-2 / symmetric erasure（2611.34051，需模型训练配合，非引擎即插即用补丁）, ShowNow / single-latent commitment / shared-history tree execution（2611.34693，动作条件世界模型的播放期间预计算）, RLNumericsPolicy（tokenspeed #3862，按模型注册 rl-bitwise 数值契约）, VMI / T.vmi（TileLang v0.1.16 的 Ascend 950 虚拟机指令和自动向量化）

<!-- 2026-11-28 novelty 搜索，一手仓库与发布说明查证 -->
openset-llm（PrismML 分支上的三元权重 CPU 引擎，11-25 首发）, Bonsai-2-27B（PrismML 三元 Qwen3.8 权重，模型量化来源非本引擎发明）, agent-loop resume（openset 的磁盘前缀状态恢复，既有缓存概念补记）
llm.asm（alesha-pro 的 Qwen3-0.6B 汇编/裸机实验，权重另占约 614 MiB；学习与研究用途，本轮不挂长期候选）, .asmbin（该实验的独立权重格式，非通用 GGUF）
DataProto（Mooncake 的结构化批数据/字段分片传输对象，非新推理算法；#5837 修复 NumPy 字节复制，#5796 支持多 rank 分片写回）
GGUF Radar / gguf-radar（静态模板与模型制品检查、规范重建）, chat template poisoning（既有提示注入手法，11-27 报告观察到尾随 GGUF 载荷与延后模板激活组合，不是加载即自动执行）

<!-- 2026-11-29 novelty 搜索，一手仓库与提交查证；4 组，均为补源或既有工程术语 -->
NInfer-all（iamwavecut/ninfer-all，NInfer 多分支整合，不作全新引擎首发）
request parking / prefill-stall-budget-ms round（该引擎的 KV 容量让渡和按 decode round 约束 prefill，既有调度思路）
WDDM elastic expert-cache copy ordering（该引擎专家缓存伸缩采用 delivery kernel 队列，既有 CUDA 执行次序问题）
bnk / BNK_DS_PF_HELP（V100 专用引擎及默认关闭的双卡 prefill helper；新源而非新算法）

<!-- 2026-11-29 discover 候选查证；2 组均为既有名词，不新增候选源 -->
UMT5 / umT5（Google UniMax 多语预训练模型，既有模型；SGLang #53723 为 Wan BF16 文本编码器适配，非新推理方向）
AIME（既有数学竞赛评测名；DeepInfer #336 的多采样共识准确率统计，非 serving 机制）

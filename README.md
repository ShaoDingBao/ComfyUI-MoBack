<div align="center">

<p>
  <a href="https://orange-3dv-team.github.io/MoBack/">
    <img src="https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/MoBack-horizontal.webp" alt="MoBack" width="420">
  </a>
</p>

# ComfyUI-MoBack

**Official Native ComfyUI Nodes for [MoBack-Turbo](https://github.com/Orange-3DV-Team/MoBack)**  
*4-Step Mask-Free Video Background Replacement & Foreground Relighting (`Wan 2.2 14B` + `Qwen3-VL-8B`)*

<p>
  <a href="https://registry.comfy.org/publishers/shaodingbao/nodes/comfyui-moback"><img src="https://img.shields.io/badge/Comfy%20Registry-comfyui--moback-00C853?style=flat-square" alt="Comfy Registry"></a>
  <a href="https://github.com/Comfy-Org/ComfyUI/pull/18351"><img src="https://img.shields.io/badge/ComfyUI%20Core-PR%20%2318351-6E40C9?style=flat-square&logo=github" alt="ComfyUI Core PR"></a>
  <a href="https://github.com/Orange-3DV-Team/MoBack"><img src="https://img.shields.io/badge/Main%20Repo-MoBack-2C78FF?style=flat-square&logo=github" alt="Main Repo"></a>
  <a href="https://orange-3dv-team.github.io/MoBack/"><img src="https://img.shields.io/badge/Project%20Page-Video%20Demos-2C78FF?style=flat-square" alt="Project Page"></a>
  <a href="https://arxiv.org/abs/2612.03507"><img src="https://img.shields.io/badge/arXiv-2612.03507-B31B1B?style=flat-square&logo=arxiv&logoColor=white" alt="arXiv"></a>
  <a href="https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui"><img src="https://img.shields.io/badge/%F0%9F%A4%97%20HuggingFace-BF16%20%2F%20FP8-FFD21E?style=flat-square" alt="Hugging Face"></a>
  <a href="https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files"><img src="https://img.shields.io/badge/ModelScope-China%20Mirror-624AFF?style=flat-square" alt="ModelScope"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-FF8000?style=flat-square" alt="Apache 2.0"></a>
</p>

<p>
  <a href="https://orange-3dv-team.github.io/MoBack/">
    <img src="https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/teaser.webp" alt="MoBack Video Background Replacement and Relighting Showcase" width="100%">
  </a>
</p>

<sub>Watch full-resolution video comparisons on the <a href="https://orange-3dv-team.github.io/MoBack/">MoBack Project Page</a>. If you find these nodes useful, please star both this repo and <a href="https://github.com/Orange-3DV-Team/MoBack">Orange-3DV-Team/MoBack</a>!</sub>

</div>

---

## Why ComfyUI-MoBack?

Replace fragile 40-node **SAM2 + Matting + Inpainting + IC-Light** spaghetti graphs with a **single 4-step end-to-end node** — no green screen, no per-frame masks, and physically consistent foreground relighting out of the box.

- **4-Step Turbo Inference**: Distilled Wan 2.2 14B high/low-noise MoE experts with segment-aware Video Sparse Attention (VSA).
- **Single-File Scaled-FP8 & BF16**: Drop-in `15.48 GiB` Scaled-FP8 `.safetensors` checkpoints (`mean SQNR 31.5 dB`) cut disk usage, CPU RAM, and PCIe offloading transfer in half — runs on **12–24 GB consumer GPUs**.
- **True In-Process Native Execution**: Integrates directly with ComfyUI's progress bar, Cancel/Interrupt button, VRAM management, and optional CPU-RAM caching across prompt/seed iterations (zero subprocess cold starts).
- **Linux & Windows Out of the Box**: Uses fused Triton VSA kernels when available (`triton` / `triton-windows`) and automatically falls back to exact pure-PyTorch block-sparse SDPA when Triton is absent — **no `decord` required**.
- **Native `VIDEO` + `VHS` (`IMAGE`) I/O**: Works seamlessly with both ComfyUI's built-in `LoadVideo` / `SaveVideo` and VideoHelperSuite (`VHS_LoadVideo` / `VHS_VideoCombine`).

> **Native ComfyUI Core Support**: We have also submitted a PR for built-in ComfyUI core support at **[Comfy-Org/ComfyUI#18351](https://github.com/Comfy-Org/ComfyUI/pull/18351)**. Use this plugin today for immediate zero-wait access.

---

## Three Unified Editing Modes

| Task | Guidance Input | Best For | Drag-and-Drop Workflow |
| :--- | :--- | :--- | :--- |
| **Task A — Text-Guided** | Source video + text prompt | Fast creative scene replacement & automatic foreground relighting | [`task_a_text_edit.json`](example_workflows/task_a_text_edit.json) |
| **Task B — Background Reference** | Source video + 1–3 background images + anchor frames | Placing subjects into an exact studio, location, or product backdrop | [`task_b_bg_reference.json`](example_workflows/task_b_bg_reference.json) |
| **Task C — Keyframe Propagation** | Source video + 1–3 edited keyframes + anchor frames | Edit frame `0` (or `0,24,48`) with Flux / Qwen-Image-Edit inside ComfyUI and propagate across the whole clip | [`task_c_keyframe_propagation.json`](example_workflows/task_c_keyframe_propagation.json) |

```mermaid
flowchart LR
    V["LoadVideo / VHS_LoadVideo"] --> E["MoBack Extract Anchor Frames<br/>(Optional: Task C)"]
    E -->|"1-3 keyframes"| IMG["Flux / Qwen-Image-Edit<br/>(In-graph Edit)"]
    L["MoBack-Turbo Single-File Loader<br/>(Scaled-FP8 / BF16)"] --> M["MoBack-Turbo Video Edit<br/>(4-Step Task A / B / C)"]
    V -->|"source video"| M
    IMG -->|"edited keyframes"| M
    M -->|"VIDEO / IMAGE"| S["SaveVideo / VHS_VideoCombine"]
```

---

## Quick Start (3 Steps)

### Step 1 — Install the Nodes

**Option A: Comfy CLI / Comfy Registry (Fastest)**
```bash
comfy node install comfyui-moback
```

**Option B: ComfyUI-Manager**  
Open **ComfyUI-Manager** → **Custom Nodes Manager** → search **`ComfyUI-MoBack`** (`comfyui-moback`) → click **Install** and restart ComfyUI.

**Option C: Manual Git Clone (Linux & Windows)**
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/ShaoDingBao/ComfyUI-MoBack.git
cd ComfyUI-MoBack
pip install -r requirements.txt
```
*(Windows ComfyUI Portable: run `..\..\..\python_embeded\python.exe -m pip install -r requirements.txt`.)*

---

### Step 2 — Download Pre-Merged Single-File Weights

All single-file checkpoints include pre-merged LoRA + VSA `gate_compress` + segment embeddings and are mirrored on both **Hugging Face** and **ModelScope** (fast download in mainland China):

| Component | Recommended File(s) | Size | Hugging Face | ModelScope (国内镜像) |
| :--- | :--- | :---: | :---: | :---: |
| **DiT Experts (Scaled-FP8)** *(Recommended)* | `moback_turbo_high_fp8_e4m3fn_scaled.safetensors`<br>`moback_turbo_low_fp8_e4m3fn_scaled.safetensors` | `15.48 GiB` × 2 | [HF `comfyui/`](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui) | [ModelScope `comfyui/`](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files) |
| **DiT Experts (BF16 Full Precision)** | `moback_turbo_high_bf16.safetensors`<br>`moback_turbo_low_bf16.safetensors` | `28.57 GiB` × 2 | [HF `comfyui/`](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui) | [ModelScope `comfyui/`](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files) |
| **Query Conditioner** *(Required)* | `query_ema.safetensors` + `query_contract.json` | `~570 MB` | [HF Root](https://huggingface.co/ShaoDingBao/MoBack-Turbo) | [ModelScope Root](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo) |
| **VLM Backbone** *(Required)* | `Qwen3-VL-8B-Instruct` | `~17 GB` | [HF Qwen](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct) | [ModelScope Qwen](https://www.modelscope.cn/models/Qwen/Qwen3-VL-8B-Instruct) |
| **Wan 2.1 VAE** *(Required)* | `Wan2.1_VAE.pth` or `wan_2.1_vae.safetensors` | `~508 MB` | [HF Wan2.2](https://huggingface.co/Wan-AI/Wan2.2-T2V-A14B) | [ModelScope Wan2.2](https://www.modelscope.cn/models/Wan-AI/Wan2.2-T2V-A14B) |

Place files in your standard `ComfyUI/models/` tree (also respects `extra_model_paths.yaml`):

```text
ComfyUI/models/
├── diffusion_models/                           # (or moback/MoBack-Turbo/)
│   ├── moback_turbo_high_fp8_e4m3fn_scaled.safetensors
│   └── moback_turbo_low_fp8_e4m3fn_scaled.safetensors
├── moback/
│   └── MoBack-Turbo/
│       ├── query_contract.json
│       └── query_ema.safetensors
├── text_encoders/                              # (or LLM/)
│   └── Qwen3-VL-8B-Instruct/
└── vae/
    └── Wan2.1_VAE.pth                          # (or wan_2.1_vae.safetensors)
```

---

### Step 3 — Drag & Drop a Workflow

Drag any JSON file from [`example_workflows/`](example_workflows/) straight onto your ComfyUI canvas, pick your downloaded weights in **`MoBack-Turbo Single-File Loader (BF16/FP8)`** (or **`MoBack-Turbo Model Loader`**), and hit **Queue Prompt**!

---

## Nodes Reference

| Node | Description |
| :--- | :--- |
| **`MoBack-Turbo Single-File Loader (BF16/FP8)`** | Selects standalone `high_noise` and `low_noise` single-file `.safetensors` from `diffusion_models/` or `moback/`, plus `query_ema.safetensors`, `Qwen3-VL-8B-Instruct`, and Wan VAE. |
| **`MoBack-Turbo Model Loader`** | Loads a full `MoBack-Turbo` bundle folder (either original sharded Diffusers folders or single-file `.safetensors`). |
| **`MoBack-Turbo Video Edit`** | Runs 4-step **Task A** (Text), **Task B** (Background Reference), or **Task C** (Keyframe Propagation). Accepts `VIDEO` or `IMAGE` and outputs both `VIDEO` and `IMAGE`. |
| **`MoBack Extract Anchor Frames`** | Extracts 1–3 anchor frames (e.g. `0` or `0,24,48`) as an `IMAGE` batch for in-graph Task C keyframe editing. |
| **`MoBack Clear RAM Cache`** | Optional pass-through node to immediately release CPU-RAM cached MoBack weights between heavy runs. |

---

## GPU VRAM & Memory Modes

`memory_mode` defaults to **`auto`**, which automatically picks the best tier for your GPU:

| Mode | Recommended GPU VRAM | Typical GPUs | Strategy |
| :--- | :---: | :--- | :--- |
| **`auto`** *(Default)* | Any CUDA GPU | All | Auto-selects from detected free VRAM |
| `resident` | `>= 80 GB` | H100 / H200 / RTX PRO 6000 | Resident Qwen3-VL, then resident DiT expert |
| `offload_dit` | `48–79 GB` | A6000 / L40S | Resident Qwen3-VL + double-buffered 1-block DiT streaming |
| `low_vram` | `24–47 GB` | RTX 3090 / 4090 / 5090 | Streams Qwen3-VL layers + 1 DiT block at a time (pair with FP8) |
| `ultra_low_vram` | `12–23 GB` | RTX 4070 Ti / 4080 / 5070 Ti | `low_vram` + CPU VAE temporal cache offloading (**use Scaled-FP8**) |

---

## FAQ & Troubleshooting

<details>
<summary><b>Do I need Triton or decord on Windows?</b></summary>

No. `ComfyUI-MoBack` uses `PyAV` (`av`) instead of `decord`, and automatically falls back to an exact pure-PyTorch block-sparse SDPA kernel whenever Triton is not installed. Installing `triton-windows` is purely optional for extra speed.
</details>

<details>
<summary><b>BF16 vs. Scaled-FP8: which checkpoint should I download?</b></summary>

For almost all ComfyUI users, download the **Scaled-FP8** pair (`moback_turbo_high_fp8_e4m3fn_scaled.safetensors` + `moback_turbo_low_fp8_e4m3fn_scaled.safetensors`, `15.48 GiB` each). In verification against the full BF16 weights, Scaled-FP8 achieves `31.53 dB` mean SQNR while cutting disk footprint, host RAM usage, and PCIe offloading time nearly in half.
</details>

<details>
<summary><b>Can I export my own single-file checkpoints from the sharded weights?</b></summary>

Yes — use `scripts/export_single_file.py` in the [main MoBack repository](https://github.com/Orange-3DV-Team/MoBack) to export BF16, FP8, or Scaled-FP8 single-file checkpoints with optional GPU quantization and built-in SQNR verification.
</details>

<details>
<summary><b>How does MoBack work under the hood?</b></summary>

<p align="center">
  <img src="https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/moback_method.webp" alt="MoBack Architecture" width="100%">
</p>

MoBack pairs a LoRA-adapted **Qwen3-VL-8B** multimodal query conditioner (512 learned video queries + zero-centered RMSNorm/MLP connector) with an in-context **Wan 2.2 14B** DiT that concatenates `[reference, target, source]` latent tokens with frame-aligned 3D RoPE, segment-aware 4×4×4 VSA, and last-block pruning.
</details>

---

## Citation & License

Released under the [Apache License 2.0](LICENSE). If you use MoBack or `ComfyUI-MoBack` in your work, please cite:

```bibtex
@misc{moback2026,
  title         = {MoBack: End-to-End Video Background Replacement with Versatile Guidance},
  author        = {Orange-3DV-Team},
  year          = {2026},
  eprint        = {2612.03507},
  archivePrefix = {arXiv},
  primaryClass  = {cs.CV},
  url           = {https://arxiv.org/abs/2612.03507}
}
```

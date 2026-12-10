<div align="center">

# ComfyUI-MoBack

**Official Native ComfyUI Nodes for [MoBack](https://github.com/Orange-3DV-Team/MoBack)**  
*4-Step Mask-Free Video Background Replacement & Foreground Relighting (`MoBack-Turbo`, Wan 2.2 + Qwen3-VL)*

<p>
  <a href="https://github.com/Orange-3DV-Team/MoBack"><img src="https://img.shields.io/badge/Main%20Repo-MoBack-2C78FF?style=flat-square&logo=github" alt="Main Repo"></a>
  <a href="https://orange-3dv-team.github.io/MoBack/"><img src="https://img.shields.io/badge/Project%20Page-Demos-2C78FF?style=flat-square" alt="Project Page"></a>
  <a href="https://arxiv.org/abs/2612.03507"><img src="https://img.shields.io/badge/arXiv-2612.03507-B31B1B?style=flat-square&logo=arxiv&logoColor=white" alt="arXiv"></a>
  <a href="https://huggingface.co/ShaoDingBao/MoBack-Turbo"><img src="https://img.shields.io/badge/%F0%9F%A4%97%20Weights-MoBack--Turbo-FFD21E?style=flat-square" alt="HF"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-FF8000?style=flat-square" alt="Apache 2.0"></a>
</p>

</div>

Replace messy 40-node **SAM2 + Matting + Inpainting + Relight** spaghetti graphs with a single 4-step end-to-end **MoBack-Turbo** node — no green screen, no per-frame masks, and automatic foreground relighting.

> If you find these nodes useful, please also star the main research repository: **[Orange-3DV-Team/MoBack](https://github.com/Orange-3DV-Team/MoBack)**!

---

## Highlights

- **True In-Process Native Execution**: No subprocess cold-starts; integrates directly with ComfyUI's progress bar, cancel/interrupt button, VRAM cleanup, and optional CPU-RAM caching across prompt/seed iterations.
- **Linux & Windows Ready**: Automatically uses fused Triton VSA kernels when available (`triton` on Linux or `triton-windows` on Windows), and seamlessly falls back to exact pure-PyTorch block-sparse SDPA when Triton is absent — no `decord` required!
- **Single-File BF16 & FP8 Support**: Loads both the original sharded BF16 bundle and pre-merged single-file **BF16 / FP8 / Scaled-FP8** `.safetensors` (FP8 keeps block weights quantized in CPU RAM and halves disk size, host RAM, and PCIe transfer during block offloading).
- **Native `VIDEO` + VideoHelperSuite (`IMAGE`) Compatible**: Accepts either ComfyUI's native `LoadVideo` (`VIDEO`) or `VHS_LoadVideo` (`IMAGE` batch), and outputs both `VIDEO` and `IMAGE`.
- **End-to-End Task C Inside ComfyUI**: Includes **`MoBack Extract Anchor Frames`** so you can extract frame `0` (or `0,24,48`), edit it with Flux / Qwen-Image-Edit inside the same graph, and propagate the edit across the entire video.

---

## Installation

### Option 1: ComfyUI-Manager (Recommended)
Search for **`ComfyUI-MoBack`** (`comfyui-moback`) in **ComfyUI-Manager** and click **Install**.

### Option 2: Manual Install (Linux & Windows)
```bash
cd ComfyUI/custom_nodes
git clone https://github.com/ShaoDingBao/ComfyUI-MoBack.git
cd ComfyUI-MoBack
pip install -r requirements.txt
```
*(Windows ComfyUI Portable: run `..\..\..\python_embeded\python.exe -m pip install -r requirements.txt`.)*

---

## Model Weights

Place weights in your standard `ComfyUI/models/` directories (also supports `extra_model_paths.yaml`):

```text
ComfyUI/models/
├── moback/
│   └── MoBack-Turbo/
│       ├── high_noise_model/                  # OR single-file moback_turbo_high_fp8_e4m3fn_scaled.safetensors
│       ├── low_noise_model/                   # OR single-file moback_turbo_low_fp8_e4m3fn_scaled.safetensors
│       ├── adapters/                          # only needed for unmerged sharded experts
│       ├── query_contract.json
│       └── query_ema.safetensors
├── text_encoders/ (or LLM/)
│   └── Qwen3-VL-8B-Instruct/
└── vae/
    └── Wan2.1_VAE.pth (or wan_2.1_vae.safetensors)
```

- **Single-File BF16 / Scaled-FP8 Checkpoints (Recommended for ComfyUI)**: [Hugging Face (`comfyui/`)](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui) · [ModelScope (`comfyui/`)](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files)
  - `moback_turbo_high_fp8_e4m3fn_scaled.safetensors` (`15.48 GiB`) & `moback_turbo_low_fp8_e4m3fn_scaled.safetensors` (`15.48 GiB`) — **Recommended for 16–48 GB GPUs**
  - `moback_turbo_high_bf16.safetensors` (`28.57 GiB`) & `moback_turbo_low_bf16.safetensors` (`28.57 GiB`) — Full-precision pre-merged reference
- **Companion Query Conditioner (`query_ema.safetensors` + `query_contract.json`)**: [Hugging Face (`ShaoDingBao/MoBack-Turbo`)](https://huggingface.co/ShaoDingBao/MoBack-Turbo) · [ModelScope (`lalaalla/MoBack-Turbo`)](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo)
- **Qwen3-VL-8B-Instruct**: [Hugging Face](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct) · [ModelScope](https://www.modelscope.cn/models/Qwen/Qwen3-VL-8B-Instruct)
- **Wan 2.1 VAE**: [Hugging Face (`Wan-AI/Wan2.2-T2V-A14B`)](https://huggingface.co/Wan-AI/Wan2.2-T2V-A14B)

> **Custom exports**: You can also re-export custom single-file checkpoints from the sharded weights using `scripts/export_single_file.py` in the [main MoBack repo](https://github.com/Orange-3DV-Team/MoBack).

---

## Nodes & Workflows

| Node | Purpose |
| :--- | :--- |
| **`MoBack-Turbo Model Loader`** | Loads a `MoBack-Turbo` bundle folder (sharded or single-file), `Qwen3-VL-8B-Instruct`, and Wan VAE. |
| **`MoBack-Turbo Single-File Loader (BF16/FP8)`** | Directly selects standalone `high_noise` and `low_noise` `.safetensors` from `diffusion_models/` or `moback/`. |
| **`MoBack-Turbo Video Edit`** | Runs 4-step Task A (Text), Task B (Background Ref), or Task C (Keyframe Propagation). Supports `VIDEO` & `IMAGE` I/O. |
| **`MoBack Extract Anchor Frames`** | Extracts 1–3 anchor frames as an `IMAGE` batch for in-graph Task C keyframe editing. |
| **`MoBack Clear RAM Cache`** | Optional pass-through node to release CPU-cached MoBack weights. |

Drag any workflow JSON from [`example_workflows/`](example_workflows/) straight into ComfyUI:
- [`task_a_text_edit.json`](example_workflows/task_a_text_edit.json) — Text-only background replacement & relighting
- [`task_b_bg_reference.json`](example_workflows/task_b_bg_reference.json) — Replace background with 1–3 reference background images
- [`task_c_keyframe_propagation.json`](example_workflows/task_c_keyframe_propagation.json) — Edit 1–3 keyframes and propagate across the full video

---

## Memory Modes (`memory_mode = "auto"` by default)

| Mode | Recommended GPU VRAM | Behavior |
| :--- | :--- | :--- |
| **`auto`** *(Default)* | Any CUDA GPU | Automatically selects the best mode below from your GPU VRAM |
| `resident` | `>= 80 GB` (H100 / H200 / RTX PRO 6000) | Resident Qwen3-VL, then resident DiT expert |
| `offload_dit` | `48–79 GB` (A6000 / L40S) | Resident Qwen3-VL + double-buffered 1-block DiT streaming |
| `low_vram` | `24–47 GB` (RTX 3090 / 4090 / 5090) | Streams Qwen3-VL layers + 1 DiT block at a time |
| `ultra_low_vram` | `12–23 GB` (RTX 4070 Ti / 4080 / 5070 Ti) | `low_vram` + CPU VAE temporal cache offloading (pair with FP8 checkpoints) |

---

## License & Citation

Apache License 2.0. See [Orange-3DV-Team/MoBack](https://github.com/Orange-3DV-Team/MoBack#citation) for the paper (`arXiv:2612.03507`) and BibTeX citation.

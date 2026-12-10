<div align="center">

<p>
  <a href="https://orange-3dv-team.github.io/MoBack/">
    <img src="https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/MoBack-horizontal.webp" alt="MoBack" width="400">
  </a>
</p>

# ComfyUI-MoBack

**ComfyUI Custom Nodes for [MoBack-Turbo](https://github.com/Orange-3DV-Team/MoBack)**  
*4-Step Mask-Free Video Background Replacement & Foreground Relighting*

<p>
  <a href="https://registry.comfy.org/publishers/shaodingbao/nodes/comfyui-moback"><img src="https://img.shields.io/badge/Comfy%20Registry-comfyui--moback-00C853?style=flat-square" alt="Comfy Registry"></a>
  <a href="https://github.com/Orange-3DV-Team/MoBack"><img src="https://img.shields.io/badge/Main%20Repo-MoBack-2C78FF?style=flat-square&logo=github" alt="Main Repo"></a>
  <a href="https://orange-3dv-team.github.io/MoBack/"><img src="https://img.shields.io/badge/Project%20Page-Demos-2C78FF?style=flat-square" alt="Project Page"></a>
  <a href="https://arxiv.org/abs/2612.03507"><img src="https://img.shields.io/badge/arXiv-2612.03507-B31B1B?style=flat-square&logo=arxiv&logoColor=white" alt="arXiv"></a>
  <a href="https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui"><img src="https://img.shields.io/badge/%F0%9F%A4%97%20HuggingFace-Weights-FFD21E?style=flat-square" alt="Hugging Face"></a>
  <a href="https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files"><img src="https://img.shields.io/badge/ModelScope-Weights-624AFF?style=flat-square" alt="ModelScope"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-FF8000?style=flat-square" alt="Apache 2.0"></a>
</p>

<p>
  <a href="https://orange-3dv-team.github.io/MoBack/">
    <img src="https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/teaser.webp" alt="MoBack Showcase" width="100%">
  </a>
</p>

</div>

---

## Features

- **Mask-Free Background Replacement & Relighting**: Replace video backgrounds in **4 steps** with consistent foreground lighting — no green screen or manual rotoscoping required.
- **Three Editing Modes in One Node**:
  - **Task A (Text-Guided)**: Describe the new background and lighting with a prompt.
  - **Task B (Background Reference)**: Supply 1–3 background images to place the subject into an exact scene.
  - **Task C (Keyframe Propagation)**: Edit 1–3 frames (e.g., with Flux or Qwen-Image-Edit inside ComfyUI) and propagate the edit across the entire video.
- **FP8 & BF16 Single-File Checkpoints**: Ready-to-use Scaled-FP8 checkpoints run on **12–24 GB GPUs** with automatic VRAM offloading.
- **Linux & Windows Ready**: Compatible with both native `LoadVideo` / `SaveVideo` and VideoHelperSuite (`VHS`).

---

## Example Workflows

<p align="center">
  <img src="assets/comfyui_workflow.png" alt="ComfyUI-MoBack Workflow" width="100%">
</p>

Drag any workflow JSON from [`example_workflows/`](example_workflows/) directly into ComfyUI:

| Mode | Workflow | Description |
| :--- | :--- | :--- |
| **Task A** | [`task_a_text_edit.json`](example_workflows/task_a_text_edit.json) | Text-guided background replacement & relighting |
| **Task B** | [`task_b_bg_reference.json`](example_workflows/task_b_bg_reference.json) | Replace background using 1–3 reference background images |
| **Task C** | [`task_c_keyframe_propagation.json`](example_workflows/task_c_keyframe_propagation.json) | Propagate 1–3 edited keyframes across the full video |

---

## Installation

### Option 1: ComfyUI-Manager / Comfy CLI (Recommended)

Search for **`ComfyUI-MoBack`** (`comfyui-moback`) in **ComfyUI-Manager**, or install via Comfy CLI:

```bash
comfy node install comfyui-moback
```

### Option 2: Manual Install

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/ShaoDingBao/ComfyUI-MoBack.git
cd ComfyUI-MoBack
pip install -r requirements.txt
```

*(Windows ComfyUI Portable: run `..\..\..\python_embeded\python.exe -m pip install -r requirements.txt`.)*

---

## Model Weights

Download the required weights from **Hugging Face** or **ModelScope**:

| Component | File(s) | Size | Download |
| :--- | :--- | :---: | :--- |
| **MoBack-Turbo DiT (FP8)** *(Recommended)* | `moback_turbo_high_fp8_e4m3fn_scaled.safetensors`<br>`moback_turbo_low_fp8_e4m3fn_scaled.safetensors` | `15.5 GB` × 2 | [Hugging Face](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui) · [ModelScope](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files) |
| **MoBack-Turbo DiT (BF16)** *(Optional)* | `moback_turbo_high_bf16.safetensors`<br>`moback_turbo_low_bf16.safetensors` | `28.6 GB` × 2 | [Hugging Face](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui) · [ModelScope](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files) |
| **Query Weights** *(Required)* | `query_ema.safetensors` + `query_contract.json` | `~570 MB` | [Hugging Face](https://huggingface.co/ShaoDingBao/MoBack-Turbo) · [ModelScope](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo) |
| **Qwen3-VL-8B-Instruct** *(Required)* | Full model folder | `~17 GB` | [Hugging Face](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct) · [ModelScope](https://www.modelscope.cn/models/Qwen/Qwen3-VL-8B-Instruct) |
| **Wan 2.1 VAE** *(Required)* | `Wan2.1_VAE.pth` or `wan_2.1_vae.safetensors` | `~508 MB` | [Hugging Face](https://huggingface.co/Wan-AI/Wan2.2-T2V-A14B) · [ModelScope](https://www.modelscope.cn/models/Wan-AI/Wan2.2-T2V-A14B) |

Place the files under `ComfyUI/models/` (`extra_model_paths.yaml` is also supported):

```text
ComfyUI/models/
├── diffusion_models/                           # or moback/MoBack-Turbo/
│   ├── moback_turbo_high_fp8_e4m3fn_scaled.safetensors
│   └── moback_turbo_low_fp8_e4m3fn_scaled.safetensors
├── moback/
│   └── MoBack-Turbo/
│       ├── query_contract.json
│       └── query_ema.safetensors
├── text_encoders/                              # or LLM/
│   └── Qwen3-VL-8B-Instruct/
└── vae/
    └── Wan2.1_VAE.pth                          # or wan_2.1_vae.safetensors
```

---

## Nodes

| Node | Description |
| :--- | :--- |
| **`MoBack-Turbo Single-File Loader (BF16/FP8)`** | Loads standalone `high_noise` and `low_noise` `.safetensors`, `query_ema.safetensors`, `Qwen3-VL-8B-Instruct`, and Wan VAE. |
| **`MoBack-Turbo Model Loader`** | Loads a `MoBack-Turbo` folder bundle (sharded or single-file), `Qwen3-VL-8B-Instruct`, and Wan VAE. |
| **`MoBack-Turbo Video Edit`** | Runs 4-step Task A, B, or C video background replacement. Accepts and outputs both `VIDEO` and `IMAGE`. |
| **`MoBack Extract Anchor Frames`** | Extracts 1–3 frames (e.g., `0` or `0,24,48`) for Task C keyframe editing inside ComfyUI. |
| **`MoBack Clear RAM Cache`** | Releases CPU-cached weights on demand. |

---

## Memory Modes

`memory_mode` defaults to **`auto`**, which selects the appropriate tier for your GPU:

| Mode | Recommended VRAM |
| :--- | :--- |
| **`auto`** *(Default)* | Automatically chosen based on available VRAM |
| `resident` | `>= 80 GB` (H100 / H200 / RTX PRO 6000) |
| `offload_dit` | `48–79 GB` (A6000 / L40S) |
| `low_vram` | `24–47 GB` (RTX 3090 / 4090 / 5090) |
| `ultra_low_vram` | `12–23 GB` (RTX 4070 Ti / 4080 / 5070 Ti, pair with FP8) |

---

## License & Citation

Apache License 2.0. See [Orange-3DV-Team/MoBack](https://github.com/Orange-3DV-Team/MoBack#citation) for the paper (`arXiv:2612.03507`) and BibTeX.

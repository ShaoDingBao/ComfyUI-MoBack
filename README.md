<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/"><img src="https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/MoBack-horizontal.webp" alt="MoBack" width="280"></a>
</p>

<h1 align="center">ComfyUI-MoBack</h1>

<p align="center">Replace video backgrounds and relight subjects in four steps, without a mask.</p>

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/start/?mode=comfy"><b>Get started</b></a> ·
  <a href="#example-workflows">Workflows</a> ·
  <a href="#model-weights">Weights</a> ·
  <a href="https://registry.comfy.org/publishers/shaodingbao/nodes/comfyui-moback">Comfy Registry</a> ·
  <a href="https://github.com/Orange-3DV-Team/MoBack">Python</a> ·
  <a href="https://arxiv.org/abs/2612.03507">Paper</a>
</p>

[![Compare four MoBack-Turbo edits with the original footage](https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/moback-preview.webp)](https://orange-3dv-team.github.io/MoBack/)

Use the same **MoBack-Turbo Video Edit** node for a text prompt, a background image or an edited keyframe. It works with native ComfyUI video nodes and VideoHelperSuite on Linux and Windows.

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

## Model Weights

Choose **one** high/low pair in the same precision. All three workflows also need both query files, Qwen3-VL and the Wan VAE. The single-file experts already include the Turbo adapters.

| Component | File(s) | Size | Download |
| :--- | :--- | :---: | :--- |
| **MoBack-Turbo DiT (FP8)** *(Recommended)* | `moback_turbo_high_fp8_e4m3fn_scaled.safetensors`<br>`moback_turbo_low_fp8_e4m3fn_scaled.safetensors` | `16.6 GB` × 2 | [Hugging Face](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui) · [ModelScope](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files) |
| **MoBack-Turbo DiT (BF16)** *(Optional)* | `moback_turbo_high_bf16.safetensors`<br>`moback_turbo_low_bf16.safetensors` | `30.7 GB` × 2 | [Hugging Face](https://huggingface.co/ShaoDingBao/MoBack-Turbo/tree/main/comfyui) · [ModelScope](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo/files) |
| **Query Weights** *(Required)* | `query_ema.safetensors` + `query_contract.json` | `~845 MB` | [Hugging Face](https://huggingface.co/ShaoDingBao/MoBack-Turbo) · [ModelScope](https://www.modelscope.cn/models/lalaalla/MoBack-Turbo) |
| **Qwen3-VL-8B-Instruct** *(Required)* | Full model folder | `~17.5 GB` | [Hugging Face](https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct) · [ModelScope](https://www.modelscope.cn/models/Qwen/Qwen3-VL-8B-Instruct) |
| **Wan 2.1 VAE** *(Required)* | `Wan2.1_VAE.pth` or `wan_2.1_vae.safetensors` | `~508 MB` | [Hugging Face](https://huggingface.co/Wan-AI/Wan2.2-T2V-A14B) · [ModelScope](https://www.modelscope.cn/models/Wan-AI/Wan2.2-T2V-A14B) |

The workflows use **MoBack-Turbo Model Loader**. Place the two experts from the download’s `comfyui/` directory beside the query files, as shown for FP8 below. Restart ComfyUI, load a workflow, select the model folder and choose your source clip.

```text
ComfyUI/models/
├── moback/
│   └── MoBack-Turbo/
│       ├── moback_turbo_high_fp8_e4m3fn_scaled.safetensors
│       ├── moback_turbo_low_fp8_e4m3fn_scaled.safetensors
│       ├── query_contract.json
│       └── query_ema.safetensors
├── text_encoders/                              # or LLM/
│   └── Qwen3-VL-8B-Instruct/
└── vae/
    └── Wan2.1_VAE.pth                          # or wan_2.1_vae.safetensors
```

If you already store the two experts in `models/diffusion_models/`, use **MoBack-Turbo Single-File Loader** to select them individually. Keep the query files in `models/moback/MoBack-Turbo/`. Both loaders support `extra_model_paths.yaml`.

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
| **`auto`** *(Default)* | Automatically chosen based on total GPU memory |
| `resident` | `>= 80 GB` (H100 / H200 / RTX PRO 6000) |
| `offload_dit` | `48–79 GB` (A6000 / L40S) |
| `low_vram` | `24–47 GB` (RTX 3090 / 4090 / 5090) |
| `ultra_low_vram` | `12–23 GB` (RTX 4070 Ti / 4080 / 5070 Ti, pair with FP8) |

---

## License & Citation

[MoBack: End-to-End Video Background Replacement with Versatile Guidance](https://arxiv.org/abs/2612.03507) · [BibTeX](https://github.com/Orange-3DV-Team/MoBack/blob/main/guides/research.md#citation) · [Apache 2.0](LICENSE)

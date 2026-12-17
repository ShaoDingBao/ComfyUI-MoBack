<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/"><img src="https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/MoBack-horizontal.webp" alt="MoBack" width="240"></a>
</p>

<h1 align="center">ComfyUI-MoBack</h1>

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/"><img src="https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/badges/project.svg" alt="Project Page"></a>
  <a href="https://github.com/Orange-3DV-Team/MoBack"><img src="assets/badges/github.svg" alt="GitHub · MoBack"></a>
  <a href="https://arxiv.org/abs/2612.03507"><img src="https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/badges/arxiv.svg" alt="arXiv 2612.03507"></a>
  <a href="https://huggingface.co/ShaoDingBao/MoBack-Turbo"><img src="https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/badges/huggingface.svg" alt="Hugging Face Models"></a>
  <a href="https://www.modelscope.cn/models/lalaalla/MoBack-Turbo"><img src="https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/badges/modelscope.svg" alt="ModelScope Models"></a>
  <a href="https://registry.comfy.org/publishers/shaodingbao/nodes/comfyui-moback"><img src="https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/badges/registry.svg" alt="Comfy Registry v1.0.1"></a>
</p>

<p align="center">Replace video backgrounds and relight subjects in four steps, without a mask.</p>

<p align="center">
  <a href="https://orange-3dv-team.github.io/MoBack/start/?mode=comfy"><b>Get started</b></a> ·
  <a href="#example-workflows">Workflows</a> ·
  <a href="#model-weights">Weights</a>
</p>

[![Compare four MoBack-Turbo edits with the original footage](https://raw.githubusercontent.com/Orange-3DV-Team/MoBack/main/assets/moback-preview.webp)](https://orange-3dv-team.github.io/MoBack/)

Use the same **MoBack-Turbo Video Edit** node for a text prompt, a background image or an edited keyframe. It works with native ComfyUI video nodes and VideoHelperSuite on Linux and Windows.

## News

- **2026-12-14** — Released **v1.0.1** on [Comfy Registry](https://registry.comfy.org/publishers/shaodingbao/nodes/comfyui-moback), improving Transformers compatibility and adding FP8 weight checksums.
- **2026-12-10** — Released **v1.0.0** with native ComfyUI nodes, BF16 and FP8 checkpoints, and three ready-to-use workflows.

## Installation

In ComfyUI-Manager, search for `comfyui-moback`. Click the version number on the card and select **1.0.1 or newer**. If the card still shows 1.0.0, choose **Latest (1.0.1)** in the menu. Click **Install** in that menu and restart ComfyUI.

For a manual install, activate ComfyUI’s Python environment and run these commands **from the ComfyUI directory**.

```bash
git clone https://github.com/ShaoDingBao/ComfyUI-MoBack.git custom_nodes/ComfyUI-MoBack
python -m pip install -r custom_nodes/ComfyUI-MoBack/requirements.txt
```

On Windows Portable, replace `python` with `..\python_embeded\python.exe`. Keep only one copy of the plugin in `custom_nodes/`.

---

## Example Workflows

<p align="center">
  <img src="assets/comfyui_workflow.png" alt="ComfyUI-MoBack Workflow" width="100%">
</p>

After placing the [weights](#model-weights), restart ComfyUI. For a first run, drag **Task A** from [`example_workflows/`](example_workflows/) into the canvas, upload [this sample clip](https://github.com/Orange-3DV-Team/MoBack/blob/main/examples/media/silk.mp4) in **Load Video** and click **Run**. The default workflow saves 49 frames to `output/video/`.

| Mode | Workflow | Description |
| :--- | :--- | :--- |
| **Task&nbsp;A** | [`task_a_text_edit.json`](example_workflows/task_a_text_edit.json) | Text-guided background replacement & relighting |
| **Task&nbsp;B** | [`task_b_bg_reference.json`](example_workflows/task_b_bg_reference.json) | Replace background using 1–3 reference background images |
| **Task&nbsp;C** | [`task_c_keyframe_propagation.json`](example_workflows/task_c_keyframe_propagation.json) | Propagate 1–3 edited keyframes across the full video |

For B and C, load a reference image with the same width and height as the source video. The default anchor `0` refers to the first frame. For C, use an edited full frame that includes the subject.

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

The workflows use **MoBack-Turbo Model Loader**. Place the two experts from the download’s `comfyui/` directory beside the query files, as shown for FP8 below. Select `MoBack-Turbo` in the loader.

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

<details>
<summary>FP8 checksums and tested Linux setup</summary>

Tested on an RTX 4090 (24 GB) with ComfyUI 0.48.0, Manager 4.6, Python 3.10, PyTorch 2.7.1+cu126 and Transformers 4.57.6. If Triton reports a missing `Python.h`, install the development headers for ComfyUI’s Python version.

Run this from the ComfyUI directory. For a Manager install, use the installed folder name (usually `comfyui-moback`) in place of `ComfyUI-MoBack`. All four published files should report `OK`. Local re-exports can have different [checksums](MoBack-Turbo-FP8.sha256).

```bash
(cd models/moback/MoBack-Turbo && sha256sum -c -) < custom_nodes/ComfyUI-MoBack/MoBack-Turbo-FP8.sha256
```

</details>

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

[Dingbao Shao](https://github.com/ShaoDingBao) · [Bojun Xiong](https://ymxbj.github.io/) · [All authors](https://orange-3dv-team.github.io/MoBack/#authors)

[MoBack: End-to-End Video Background Replacement with Versatile Guidance](https://arxiv.org/abs/2612.03507) · [BibTeX](https://github.com/Orange-3DV-Team/MoBack/blob/main/guides/research.md#citation) · [Apache 2.0](LICENSE)

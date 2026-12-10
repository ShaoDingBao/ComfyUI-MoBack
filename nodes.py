"""Native ComfyUI custom nodes for MoBack-Turbo (Tasks A / B / C, BF16 & FP8, Linux & Windows)."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import folder_paths
import torch
from comfy import model_management as mm

from .moback_core.media import extract_comfy_video_frames, write_mp4_from_comfy_images
from .moback_core.models.loading import resolve_turbo_experts
from .runtime import MODEL_CACHE, MoBackModelSpec, run_moback_edit

# Register dedicated model folder while also allowing standard diffusion_models/ & LLM/ folders.
folder_paths.add_model_folder_path("moback", str(Path(folder_paths.models_dir) / "moback"))
folder_paths.add_model_folder_path("LLM", str(Path(folder_paths.models_dir) / "LLM"))

_MISSING_BUNDLE = "<Place MoBack-Turbo folder in ComfyUI/models/moback/>"
_MISSING_QWEN = "<Place Qwen3-VL-8B-Instruct in ComfyUI/models/text_encoders/ or models/LLM/>"
_MISSING_VAE = "<Place Wan2.1_VAE.pth or wan_2.1_vae.safetensors in ComfyUI/models/vae/>"
_MISSING_DIT = "<Place single-file moback_turbo_*.safetensors in ComfyUI/models/diffusion_models/ or models/moback/>"

TASK_CHOICES = [
    "A: Text-Guided Replacement",
    "B: Background Reference",
    "C: Keyframe Propagation",
]

MEMORY_CHOICES = ["auto", "low_vram", "ultra_low_vram", "offload_dit", "resident"]
ATTENTION_CHOICES = ["auto", "triton", "pytorch"]


def _parse_task(task_value: str) -> str:
    code = task_value.strip()[:1].upper()
    if code not in ("A", "B", "C"):
        raise ValueError(f"Expected task A, B, or C; got {task_value!r}")
    return code


def _parse_anchors(anchor_text: str) -> list[int]:
    if not anchor_text or not anchor_text.strip():
        return []
    try:
        return [int(item.strip()) for item in anchor_text.split(",") if item.strip()]
    except ValueError as exc:
        raise ValueError("Enter anchor_frames as comma-separated integers, e.g. '0' or '0,24,48'.") from exc


def _scan_model_directories(categories: tuple[str, ...], marker: str) -> dict[str, Path]:
    choices: dict[str, Path] = {}
    for category in categories:
        try:
            roots = folder_paths.get_folder_paths(category)
        except KeyError:
            continue
        for root_str in roots:
            root = Path(root_str)
            if not root.is_dir():
                continue
            if (root / marker).is_file():
                choices.setdefault(root.name, root)
            for directory in sorted(root.iterdir()):
                if directory.is_dir() and (directory / marker).is_file():
                    choices.setdefault(directory.name, directory)
    return choices


def _scan_single_file_experts() -> dict[str, Path]:
    choices: dict[str, Path] = {}
    for category in ("moback", "diffusion_models"):
        try:
            roots = folder_paths.get_folder_paths(category)
        except KeyError:
            continue
        for root_str in roots:
            root = Path(root_str)
            if not root.is_dir():
                continue
            for path in sorted(root.rglob("*.safetensors")):
                name = path.name.lower()
                if "query" in name or "lora" in name or "adapter" in name or "vae" in name:
                    continue
                rel = str(path.relative_to(root))
                choices.setdefault(f"{category}/{rel}", path)
    return choices


class MoBackModelLoader:
    """Load a MoBack-Turbo bundle (sharded BF16 or single-file BF16/FP8) + Qwen3-VL + Wan VAE."""

    CATEGORY = "MoBack"
    FUNCTION = "load"
    RETURN_TYPES = ("MOBACK_MODEL",)
    RETURN_NAMES = ("moback_model",)
    DESCRIPTION = (
        "Select a MoBack-Turbo bundle folder (supports both sharded BF16 and pre-merged single-file "
        "BF16/FP8 checkpoints), Qwen3-VL-8B-Instruct directory, and Wan 2.1 VAE."
    )

    @classmethod
    def INPUT_TYPES(cls):
        bundles = list(_scan_model_directories(("moback",), "query_contract.json")) or [_MISSING_BUNDLE]
        qwens = list(
            _scan_model_directories(("text_encoders", "LLM"), "video_preprocessor_config.json")
        ) or [_MISSING_QWEN]
        vaes = folder_paths.get_filename_list("vae") or [_MISSING_VAE]
        return {
            "required": {
                "turbo_bundle": (bundles,),
                "qwen3_vl": (qwens,),
                "vae": (vaes,),
                "cache_models_in_ram": (
                    "BOOLEAN",
                    {
                        "default": True,
                        "tooltip": "Keep VAE and CPU-offloaded experts warm in system RAM across runs.",
                    },
                ),
            }
        }

    def load(self, turbo_bundle, qwen3_vl, vae, cache_models_in_ram):
        bundle_map = _scan_model_directories(("moback",), "query_contract.json")
        if turbo_bundle not in bundle_map:
            raise FileNotFoundError(
                f"MoBack-Turbo bundle '{turbo_bundle}' not found. "
                "Download ShaoDingBao/MoBack-Turbo into ComfyUI/models/moback/MoBack-Turbo/."
            )
        qwen_map = _scan_model_directories(("text_encoders", "LLM"), "video_preprocessor_config.json")
        if qwen3_vl not in qwen_map:
            raise FileNotFoundError(
                f"Qwen3-VL directory '{qwen3_vl}' not found. "
                "Download Qwen/Qwen3-VL-8B-Instruct into ComfyUI/models/text_encoders/ or models/LLM/."
            )
        bundle = bundle_map[turbo_bundle]
        qwen_path = qwen_map[qwen3_vl]
        vae_path = Path(folder_paths.get_full_path_or_raise("vae", vae))
        high_path, low_path, high_lora, low_lora = resolve_turbo_experts(bundle)
        spec = MoBackModelSpec(
            high_path=high_path,
            low_path=low_path,
            high_lora=high_lora,
            low_lora=low_lora,
            query_dir=bundle,
            qwen_path=qwen_path,
            vae_path=vae_path,
            cache_models=bool(cache_models_in_ram),
        )
        return (spec,)


class MoBackSingleFileLoader:
    """Load pre-merged single-file BF16 / FP8 / scaled-FP8 MoBack-Turbo expert .safetensors directly."""

    CATEGORY = "MoBack"
    FUNCTION = "load"
    RETURN_TYPES = ("MOBACK_MODEL",)
    RETURN_NAMES = ("moback_model",)
    DESCRIPTION = (
        "Load standalone pre-merged high-noise and low-noise MoBack-Turbo .safetensors files "
        "(BF16, FP8, or scaled FP8) from diffusion_models/ or moback/."
    )

    @classmethod
    def INPUT_TYPES(cls):
        dits = list(_scan_single_file_experts()) or [_MISSING_DIT]
        conds = list(_scan_model_directories(("moback",), "query_contract.json")) or [_MISSING_BUNDLE]
        qwens = list(
            _scan_model_directories(("text_encoders", "LLM"), "video_preprocessor_config.json")
        ) or [_MISSING_QWEN]
        vaes = folder_paths.get_filename_list("vae") or [_MISSING_VAE]
        return {
            "required": {
                "high_noise_model": (dits,),
                "low_noise_model": (dits,),
                "query_conditioner": (conds,),
                "qwen3_vl": (qwens,),
                "vae": (vaes,),
                "cache_models_in_ram": ("BOOLEAN", {"default": True}),
            }
        }

    def load(
        self,
        high_noise_model,
        low_noise_model,
        query_conditioner,
        qwen3_vl,
        vae,
        cache_models_in_ram,
    ):
        dit_map = _scan_single_file_experts()
        if high_noise_model not in dit_map or low_noise_model not in dit_map:
            raise FileNotFoundError(
                "Single-file MoBack experts not found. Place exported moback_turbo_{high,low}_*.safetensors "
                "in ComfyUI/models/diffusion_models/ or ComfyUI/models/moback/."
            )
        cond_map = _scan_model_directories(("moback",), "query_contract.json")
        if query_conditioner not in cond_map:
            raise FileNotFoundError(
                "Query conditioner folder (query_contract.json + query_ema.safetensors) not found in models/moback/."
            )
        qwen_map = _scan_model_directories(("text_encoders", "LLM"), "video_preprocessor_config.json")
        if qwen3_vl not in qwen_map:
            raise FileNotFoundError(
                "Qwen3-VL-8B-Instruct directory not found in models/text_encoders/ or models/LLM/."
            )
        vae_path = Path(folder_paths.get_full_path_or_raise("vae", vae))
        spec = MoBackModelSpec(
            high_path=dit_map[high_noise_model],
            low_path=dit_map[low_noise_model],
            high_lora=None,
            low_lora=None,
            query_dir=cond_map[query_conditioner],
            qwen_path=qwen_map[qwen3_vl],
            vae_path=vae_path,
            cache_models=bool(cache_models_in_ram),
        )
        return (spec,)


class MoBackExtractFrames:
    """Extract 1-3 anchor frames from VIDEO or IMAGE batch for in-ComfyUI Task C keyframe editing."""

    CATEGORY = "MoBack"
    FUNCTION = "extract"
    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("keyframes", "anchor_frames")
    DESCRIPTION = (
        "Extract specific anchor frame(s) (e.g. '0' or '0,24,48') so you can edit them with any "
        "image editing workflow (Flux, Qwen-Image, etc.) and pipe them straight into MoBack Task C."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "anchor_frames": (
                    "STRING",
                    {"default": "0", "tooltip": "Comma-separated 0-based frame indices, e.g. 0 or 0,24,48."},
                ),
                "clip_start_frame": ("INT", {"default": 0, "min": 0}),
                "frame_stride": ("INT", {"default": 1, "min": 1}),
            },
            "optional": {
                "video": ("VIDEO",),
                "images": ("IMAGE",),
            },
        }

    def extract(self, anchor_frames, clip_start_frame, frame_stride, video=None, images=None):
        anchors = _parse_anchors(anchor_frames)
        if not anchors or len(anchors) > 3:
            raise ValueError("Provide 1 to 3 anchor frame indices, e.g. '0' or '0,24,48'.")
        frames, _ = extract_comfy_video_frames(video=video, images=images, indices=anchors)
        return (frames, anchor_frames)


class MoBackVideoEdit:
    """Run 4-step end-to-end video background replacement & relighting (Tasks A / B / C)."""

    CATEGORY = "MoBack"
    FUNCTION = "edit"
    RETURN_TYPES = ("VIDEO", "IMAGE")
    RETURN_NAMES = ("video", "images")
    DESCRIPTION = (
        "Mask-free 4-step video background replacement & foreground relighting. Accepts native VIDEO "
        "or VideoHelperSuite IMAGE batches and outputs both VIDEO and IMAGE."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "moback_model": ("MOBACK_MODEL",),
                "task": (TASK_CHOICES,),
                "prompt": (
                    "STRING",
                    {"multiline": True, "default": "Replace the background with a sunlit garden."},
                ),
                "seed": (
                    "INT",
                    {"default": 42, "min": 0, "max": 0xFFFFFFFFFFFFFFFF, "control_after_generate": True},
                ),
                "num_frames": ("INT", {"default": 49, "min": 1, "step": 4}),
                "clip_start_frame": ("INT", {"default": 0, "min": 0}),
                "frame_stride": ("INT", {"default": 1, "min": 1}),
                "anchor_frames": (
                    "STRING",
                    {
                        "default": "",
                        "tooltip": "Tasks B/C: 0-based frame indices matching reference_images batch, e.g. 0 or 0,24,48.",
                    },
                ),
                "resolution_mode": (["original", "max_side", "fixed"],),
                "max_side": ("INT", {"default": 720, "min": 16}),
                "width": ("INT", {"default": 832, "min": 16, "step": 16}),
                "height": ("INT", {"default": 480, "min": 16, "step": 16}),
                "memory_mode": (MEMORY_CHOICES,),
                "offload_vae_cache": ("BOOLEAN", {"default": False}),
                "attention_backend": (
                    ATTENTION_CHOICES,
                    {"tooltip": "'auto' uses Triton VSA when available and falls back to pure-PyTorch SDPA on Windows."},
                ),
                "fps": (
                    "FLOAT",
                    {
                        "default": 24.0,
                        "min": 1.0,
                        "max": 120.0,
                        "step": 0.5,
                        "tooltip": "Used when connecting an IMAGE batch (ignored when using native VIDEO).",
                    },
                ),
            },
            "optional": {
                "video": ("VIDEO",),
                "images": ("IMAGE",),
                "reference_images": ("IMAGE",),
            },
        }

    def edit(
        self,
        moback_model: MoBackModelSpec,
        task: str,
        prompt: str,
        seed: int,
        num_frames: int,
        clip_start_frame: int,
        frame_stride: int,
        anchor_frames: str,
        resolution_mode: str,
        max_side: int,
        width: int,
        height: int,
        memory_mode: str,
        offload_vae_cache: bool,
        attention_backend: str,
        fps: float,
        video=None,
        images=None,
        reference_images=None,
    ):
        task_code = _parse_task(task)
        if (num_frames - 1) % 4:
            raise ValueError("num_frames must be 4k+1 (e.g. 9, 25, 49, 81).")

        anchors = _parse_anchors(anchor_frames)
        ref_count = 0 if reference_images is None else int(reference_images.shape[0])
        expected_counts = (0,) if task_code == "A" else (1, 2, 3)
        if ref_count != len(anchors) or ref_count not in expected_counts:
            raise ValueError(
                "Task A takes no reference_images or anchor_frames. "
                "Tasks B and C require 1–3 reference_images and one matching anchor index per image."
            )

        sample_indices = [clip_start_frame + i * frame_stride for i in range(num_frames)]
        index_set = set(sample_indices)
        if len(set(anchors)) != ref_count or any(a not in index_set for a in anchors):
            raise ValueError(
                "Each anchor frame must be a distinct frame index on the sampled clip "
                f"({sample_indices[0]}..{sample_indices[-1]} step {frame_stride})."
            )
        anchor_local = [(a - clip_start_frame) // frame_stride for a in anchors]

        source_frames, source_fps = extract_comfy_video_frames(
            video=video,
            images=images,
            indices=sample_indices,
            fallback_fps=fps,
        )
        effective_fps = source_fps / frame_stride

        device = mm.get_torch_device()
        out_images = run_moback_edit(
            moback_model,
            source_frames=source_frames,
            fps=effective_fps,
            task=task_code,
            prompt=prompt,
            seed=seed,
            reference_frames=reference_images,
            anchor_local_indices=anchor_local,
            resolution_mode=resolution_mode,
            max_side=max_side,
            width=width,
            height=height,
            memory_mode=memory_mode,
            offload_vae_cache=offload_vae_cache,
            attention_backend=attention_backend,
            device=device,
        )

        # Also materialize a lazy VIDEO output so SaveVideo works seamlessly alongside VHS_VideoCombine.
        temp_dir = Path(folder_paths.get_temp_directory())
        mp4_path = write_mp4_from_comfy_images(
            temp_dir / f"moback-{uuid4().hex}.mp4", out_images, effective_fps
        )
        try:
            from comfy_api.latest import InputImpl

            video_out = InputImpl.VideoFromFile(str(mp4_path))
        except Exception:
            video_out = str(mp4_path)

        return (video_out, out_images)


class MoBackClearCache:
    """Release cached MoBack models from CPU RAM."""

    CATEGORY = "MoBack"
    FUNCTION = "clear"
    RETURN_TYPES = ("IMAGE",)
    RETURN_NAMES = ("images",)
    DESCRIPTION = "Pass-through utility that frees MoBack models cached in CPU RAM."

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"images": ("IMAGE",)}}

    def clear(self, images):
        MODEL_CACHE.clear()
        return (images,)


NODE_CLASS_MAPPINGS = {
    "MoBackModelLoader": MoBackModelLoader,
    "MoBackSingleFileLoader": MoBackSingleFileLoader,
    "MoBackVideoEdit": MoBackVideoEdit,
    "MoBackExtractFrames": MoBackExtractFrames,
    "MoBackClearCache": MoBackClearCache,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "MoBackModelLoader": "MoBack-Turbo Model Loader",
    "MoBackSingleFileLoader": "MoBack-Turbo Single-File Loader (BF16/FP8)",
    "MoBackVideoEdit": "MoBack-Turbo Video Edit",
    "MoBackExtractFrames": "MoBack Extract Anchor Frames",
    "MoBackClearCache": "MoBack Clear RAM Cache",
}

from typing import Any, Optional

from .ve_cli import (
    DEFAULT_CLI_PATH,
    check_connection,
    execute_ve_feature,
    resolve_candidate_cli_path,
)

CATEGORY = "Visual Enhancer"

FPS_CHOICES = [
    "23.976",
    "25",
    "29.97",
    "30",
    "50",
    "59.94",
    "60",
    "90",
    "119.88",
    "120",
    "144",
    "165",
    "180",
    "240",
    "360",
    "480",
]

MULTIPLIER_CHOICES = ["2x", "3x", "4x", "5x", "6x", "7x", "8x"]

SCALE_CHOICES_MAP = {
    "Source (Original)": 1.0,
    "1600%": 16.0,
    "800%": 8.0,
    "400%": 4.0,
    "300%": 3.0,
    "200%": 2.0,
    "175%": 1.75,
    "150%": 1.5,
    "125%": 1.25,
    "75%": 0.75,
    "50%": 0.5,
    "25%": 0.25,
}

VSR_QUALITY_MAP = {
    "4 - Ultra": 4,
    "3 - High": 3,
    "2 - Medium": 2,
    "1 - Low": 1,
}

RTX_SCALE_MAP = {
    "1×": 1.0,
    "1.5×": 1.5,
    "2×": 2.0,
    "3×": 3.0,
    "4×": 4.0,
}

AI_IMAGE_SCALE_MAP = {
    "1×": 1,
    "2×": 2,
    "4×": 4,
    "6×": 6,
    "8×": 8,
}

AI_VIDEO_SCALE_MAP = {
    "2×": 2,
    "4×": 4,
}

VIDEO_SCALE_WITH_1X_MAP = {
    "1×": 1,
    "2×": 2,
    "4×": 4,
}

STANDARD_UPSCALE_VARIANTS = [
    "Performance",
    "Performance Sharp",
    "Quality",
    "Quality Sharp",
]

RELIGHT_PRESET_CHOICES = [
    "Original",
    # Small (3-Light)
    "Classic Portrait",
    "Softbox",
    "Rembrandt",
    "Beauty / Clamshell",
    "Dramatic",
    "Golden Hour",
    "Cyberpunk",
    "Film Noir",
    "Window Light",
    "Moonlight",
    # Standard (5-Light)
    "High-Key White",
    "Editorial",
    "Product Studio",
    "Neon Studio",
    "Luxury Gloss",
    "Sunset Glow",
    "Cinematic",
    "Runway",
    "Cozy Evening",
    "Color Pop",
    # Large (9-Light)
    "Infinity Cove",
    "Showroom",
    "Hollywood Set",
    "Concert Stage",
    "Group Studio",
    "Red Carpet",
    "Sci-Fi / Holo",
    "Sunbeams",
    "Art Gallery",
    "360° Dome",
    # Custom
    "Custom",
]

AI_VIDEO_TARGET_MAP = {
    "640x480 (480p)": "640x480",
    "1280x720 (720p)": "1280x720",
    "1920x1080 (Full HD)": "1920x1080",
    "2560x1440 (QHD)": "2560x1440",
    "3840x2160 (4K)": "3840x2160",
    "7680x4320 (8K)": "7680x4320",
}

LUT_RES_MAP = {
    "33³": 33,
    "65³": 65,
    "129³": 129,
}

MASK_BLEND_MODE_MAP = {
    "Replace": 0,
    "Average": 1,
    "Min": 2,
    "Max": 3,
}

ONE_X_VIDEO_MODELS = {
    "Honed",
    "MotionNext",
    "ResolveNext",
    "ResolveNext Lite",
}


def _optional_media_inputs() -> dict[str, Any]:
    return {
        "connection": ("VE_CONNECTION", {"tooltip": "Optional connection from the Visual Enhancer Connection node."}),
        "image": ("IMAGE", {"tooltip": "Input image or batch of images (used in Image mode)."}),
        "video": ("VIDEO", {"tooltip": "Input video from Load Video (used in Video mode)."}),
    }


class VE_Connection:
    """Visual Enhancer CLI Connection node. Auto-checks %LOCALAPPDATA%\\Programs\\Visual Enhancer\\VE_CLI.exe."""

    CATEGORY = CATEGORY
    FUNCTION = "connect"
    RETURN_TYPES = ("VE_CONNECTION",)
    RETURN_NAMES = ("connection",)
    OUTPUT_TOOLTIPS = ("Active Visual Enhancer CLI connection state.",)
    DESCRIPTION = (
        "Connects ComfyUI to Visual Enhancer (VE_CLI.exe). Automatically checks "
        "%LOCALAPPDATA%\\Programs\\Visual Enhancer\\VE_CLI.exe on open, or lets you choose VE_CLI.exe directly."
    )
    SEARCH_ALIASES = ["visual enhancer connection", "ve cli", "dlss connection"]

    @classmethod
    def INPUT_TYPES(cls):
        default_path = resolve_candidate_cli_path(str(DEFAULT_CLI_PATH))
        return {
            "required": {
                "ve_cli_path": (
                    "STRING",
                    {
                        "default": default_path,
                        "multiline": False,
                        "tooltip": "Path to VE_CLI.exe (auto-detected at %LOCALAPPDATA%\\Programs\\Visual Enhancer\\VE_CLI.exe).",
                    },
                ),
                "gpu": (
                    ["auto", "0", "1", "2", "3"],
                    {
                        "default": "auto",
                        "tooltip": "GPU device selection for VE_CLI.exe (--gpu auto or NVIDIA GPU index).",
                    },
                ),
            }
        }

    def connect(self, ve_cli_path: str, gpu: str = "auto"):
        status = check_connection(ve_cli_path)
        if not status.get("connected"):
            raise RuntimeError(
                status.get("message")
                or f"Could not find or validate VE_CLI.exe at '{ve_cli_path}'. Input a valid path or click 'Select VE_CLI.exe' on the Connection node."
            )
        return (
            {
                "cli_path": status["cli_path"],
                "gpu": gpu,
                "connected": True,
                "version": status.get("version", ""),
                "devices": status.get("devices", []),
            },
        )


# ============================================================================
# FREE PROCESSING FEATURE NODES (Listed First)
# ============================================================================


class VE_DLSSNeuralRendering:
    """DLSS Neural Rendering processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Processed image (Image mode) or preview frame.", "Processed video (Video mode).")
    DESCRIPTION = "DLSS 5 Neural Rendering enhancement for images and videos via VE_CLI.exe."
    SEARCH_ALIASES = ["dlss 5", "neural rendering", "dlss nr", "visual enhancer"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "nr_style": (["Style 0", "Style 1", "Style 2"], {"default": "Style 0", "tooltip": "NR Style (--style 0|1|2)."}),
                "nr_preset": (["Preset A", "Preset B"], {"default": "Preset B", "tooltip": "NR Preset (--nr-preset a|b)."}),
                "nr_intensity": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "max": 2.0, "step": 0.05, "display": "slider", "tooltip": "NR Intensity (--strength 0..2)."},
                ),
                "nr_passes": (
                    "INT",
                    {"default": 1, "min": 1, "max": 4, "step": 1, "display": "slider", "tooltip": "Number of Neural Rendering passes (1..4)."},
                ),
                "local_tone_strength": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "max": 2.0, "step": 0.05, "display": "slider", "tooltip": "Local Tone Strength (--tone 0..2)."},
                ),
                "local_structure_strength": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "max": 2.0, "step": 0.05, "display": "slider", "tooltip": "Local Structure Strength (--structure 0..2)."},
                ),
                "automatic_mask": (
                    "BOOLEAN",
                    {"default": False, "tooltip": "Enable Automatic Mask for skin structure control."},
                ),
                "skin_structure_strength": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "max": 2.0, "step": 0.05, "display": "slider", "tooltip": "Skin Structure Strength when Automatic Mask is active (--skin 0..2)."},
                ),
                "optical_flow_quality": (
                    ["High", "Medium", "Low"],
                    {"default": "High", "tooltip": "Video NVOFA Optical Flow Quality."},
                ),
                "external_motion_vectors": (
                    "BOOLEAN",
                    {"default": False, "tooltip": "Use external optical flow motion vectors (Video mode)."},
                ),
                "external_flow_path": (
                    "STRING",
                    {"default": "", "multiline": False, "tooltip": "Optional motion vector file (.exr/.flo/.npy) or folder (Video mode)."},
                ),
                "vector_format": (
                    ["Standard", "Blender EXR"],
                    {"default": "Standard", "tooltip": "External motion vector format convention."},
                ),
                "flip_x": ("BOOLEAN", {"default": False, "tooltip": "Flip external motion vector X axis."}),
                "flip_y": ("BOOLEAN", {"default": False, "tooltip": "Flip external motion vector Y axis."}),
                "protect_graphics": (
                    "BOOLEAN",
                    {"default": True, "tooltip": "Protect flat text and title cards from neural darkening (--protect-graphics 0|1)."},
                ),
                "skip_black_bars": (
                    "BOOLEAN",
                    {"default": False, "tooltip": "Skip letterbox/pillarbox black bars during Neural Rendering (--skip-black-bars)."},
                ),
                "grade_preservation": (
                    "FLOAT",
                    {"default": 0.8, "min": 0.0, "max": 1.0, "step": 0.05, "display": "slider", "tooltip": "Preserve original lighting and color grade (--grade-preservation 0..1)."},
                ),
                "temporal_stabilization": (
                    ["Off", "Standard", "Bidirectional"],
                    {"default": "Bidirectional", "tooltip": "Video residual temporal stabilization (--temporal-stabilization off|standard|bidirectional)."},
                ),
                "external_control_mask": (
                    "BOOLEAN",
                    {"default": False, "tooltip": "Enable external control mask image or per-frame mask sequence folder."},
                ),
                "control_mask_path": (
                    "STRING",
                    {"default": "", "multiline": False, "tooltip": "Optional control mask image path or per-frame mask sequence folder (--mask PATH)."},
                ),
                "mask_blend_mode": (
                    ["Replace", "Average", "Min", "Max"],
                    {"default": "Replace", "tooltip": "How the external control mask combines with Automatic Mask (--mask-blend 0..3)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        nr_style: str,
        nr_preset: str,
        nr_intensity: float,
        nr_passes: int,
        local_tone_strength: float,
        local_structure_strength: float,
        automatic_mask: bool,
        skin_structure_strength: float,
        optical_flow_quality: str = "High",
        external_motion_vectors: bool = False,
        external_flow_path: str = "",
        vector_format: str = "Standard",
        flip_x: bool = False,
        flip_y: bool = False,
        protect_graphics: bool = True,
        skip_black_bars: bool = False,
        grade_preservation: float = 0.8,
        temporal_stabilization: str = "Bidirectional",
        external_control_mask: bool = False,
        control_mask_path: str = "",
        mask_blend_mode: str = "Replace",
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        style_num = nr_style.replace("Style ", "").strip()
        preset_letter = "a" if nr_preset.endswith("A") else "b"
        ext_flow_clean = external_flow_path.strip().strip('"')
        ext_flow_active = bool(external_motion_vectors and ext_flow_clean)
        mask_clean = control_mask_path.strip().strip('"')
        mask_active = bool(external_control_mask and mask_clean)
        mask_blend_int = MASK_BLEND_MODE_MAP.get(mask_blend_mode, 0)
        effective_automask = False if (mask_active and mask_blend_int == 0) else bool(automatic_mask)
        grade_clamped = max(0.0, min(1.0, float(grade_preservation)))

        settings = {
            "nr_style": nr_style,
            "nr_preset": nr_preset,
            "nr_intensity": float(nr_intensity),
            "nr_passes": int(nr_passes),
            "local_tone_strength": float(local_tone_strength),
            "local_structure_strength": float(local_structure_strength),
            "automatic_mask": effective_automask,
            "skin_structure_strength": float(skin_structure_strength),
            "nr_protect_graphics": bool(protect_graphics),
            "nr_skip_black_bars": bool(skip_black_bars),
            "nr_grade_preservation": grade_clamped,
            "nr_temporal_stabilization": temporal_stabilization,
            "nr_mask_blend_mode": mask_blend_int,
            "nr_optical_flow_quality": optical_flow_quality,
            "nr_external_flow_enabled": ext_flow_active,
            "nr_external_flow_path": ext_flow_clean if ext_flow_active else "",
            "nr_external_flow_convention": vector_format,
            "nr_external_flow_flip_x": bool(flip_x),
            "nr_external_flow_flip_y": bool(flip_y),
        }
        cli_args = [
            "--nr-preset",
            preset_letter,
            "--style",
            style_num,
            "--strength",
            f"{float(nr_intensity):.4g}",
            "--nr-passes",
            str(int(nr_passes)),
            "--tone",
            f"{float(local_tone_strength):.4g}",
            "--structure",
            f"{float(local_structure_strength):.4g}",
            "--skin",
            f"{float(skin_structure_strength):.4g}",
            "--automask",
            "1" if effective_automask else "0",
            "--grade-preservation",
            f"{grade_clamped:.4g}",
            "--protect-graphics",
            "1" if protect_graphics else "0",
        ]
        if mode == "Video":
            cli_args.extend([
                "--flow-quality",
                optical_flow_quality.lower(),
                "--temporal-stabilization",
                temporal_stabilization.lower(),
            ])
        if mask_active:
            cli_args.extend([
                "--mask",
                mask_clean,
                "--mask-blend",
                str(mask_blend_int),
            ])
        if skip_black_bars:
            cli_args.append("--skip-black-bars")
        return execute_ve_feature(
            feature_name="DLSS Neural Rendering",
            mode=mode,
            stage_id="neural_model",
            preset_settings=settings,
            cli_command="render",
            cli_extra_args=cli_args,
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_Scaling:
    """Scaling processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Scaled image (Image mode) or preview frame.", "Scaled video (Video mode).")
    DESCRIPTION = "High-precision spatial scaling (Lanczos4, Spline36, Area, Bicubic, Bilinear, Nearest) via VE_CLI.exe."
    SEARCH_ALIASES = ["resize", "scale", "lanczos4", "spline36"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "image_scaling_method": (
                    ["Lanczos4", "Area", "Bicubic", "Bilinear", "Nearest"],
                    {"default": "Lanczos4", "tooltip": "Scaling filter used in Image mode."},
                ),
                "video_scaling_method": (
                    ["Spline36", "Lanczos", "Bicubic", "Area", "Bilinear"],
                    {"default": "Spline36", "tooltip": "Scaling filter used in Video mode."},
                ),
                "scale": (
                    list(SCALE_CHOICES_MAP.keys()),
                    {"default": "200%", "tooltip": "Output resolution scale percentage."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        image_scaling_method: str,
        video_scaling_method: str,
        scale: str,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        factor = SCALE_CHOICES_MAP.get(scale, 2.0)
        settings = {
            "image_scaling_filter": image_scaling_method,
            "video_scaling_filter": video_scaling_method,
            "upscaling_factor": float(factor),
        }
        return execute_ve_feature(
            feature_name="Scaling",
            mode=mode,
            stage_id="scale_method",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_DLSSSuperResolution:
    """DLSS Super Resolution processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Upscaled image (Image mode) or preview frame.", "Upscaled video (Video mode).")
    DESCRIPTION = "NVIDIA DLSS Super Resolution & DLAA upscaling for images and videos via VE_CLI.exe."
    SEARCH_ALIASES = ["dlss super resolution", "dlss upscale", "dlaa"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "dlss_mode": (
                    ["DLAA", "Quality", "Balanced", "Performance", "Ultra Performance"],
                    {"default": "Quality", "tooltip": "DLSS Mode (--mode dlaa|quality|balanced|performance|ultra-performance)."},
                ),
                "dlss_preset": (
                    ["Default", "J", "K", "L", "M"],
                    {"default": "Default", "tooltip": "DLSS Render Preset (Default, J, K, L, M)."},
                ),
                "optical_flow_quality": (
                    ["High", "Medium", "Low"],
                    {"default": "High", "tooltip": "Optical Flow Quality for Video mode."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        dlss_mode: str,
        dlss_preset: str,
        optical_flow_quality: str = "High",
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        cli_mode_map = {
            "DLAA": "dlaa",
            "Quality": "quality",
            "Balanced": "balanced",
            "Performance": "performance",
            "Ultra Performance": "ultra-performance",
        }
        settings = {
            "upscale_image_engine": "DLSS",
            "upscale_engine": "DLSS",
            "upscale_image_dlss_mode": dlss_mode,
            "upscale_dlss_mode": dlss_mode,
            "upscale_image_dlss_preset": dlss_preset,
            "upscale_dlss_preset": dlss_preset,
            "upscale_optical_flow_quality": optical_flow_quality,
        }
        cli_args = ["--engine", "dlss", "--mode", cli_mode_map.get(dlss_mode, "quality")]
        return execute_ve_feature(
            feature_name="DLSS Super Resolution",
            mode=mode,
            stage_id="dlss_super_resolution",
            preset_settings=settings,
            cli_command="upscale",
            cli_extra_args=cli_args,
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_DLSSRayReconstruction:
    """DLSS Ray Reconstruction processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Reconstructed image (Image mode) or preview frame.", "Reconstructed video (Video mode).")
    DESCRIPTION = "Native-resolution (1x) NVIDIA DLSS Ray Reconstruction for images and videos via VE_CLI.exe."
    SEARCH_ALIASES = ["dlss ray reconstruction", "reconstruct", "dlss rr"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "optical_flow_quality": (
                    ["High", "Medium", "Low"],
                    {"default": "High", "tooltip": "Video NVOFA Optical Flow Quality (--flow-quality high|medium|low)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        optical_flow_quality: str = "High",
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        settings = {
            "rr_optical_flow_quality": optical_flow_quality,
        }
        cli_args = ["--flow-quality", optical_flow_quality.lower()]
        return execute_ve_feature(
            feature_name="DLSS Ray Reconstruction",
            mode=mode,
            stage_id="dlss_ray_reconstruction",
            preset_settings=settings,
            cli_command="reconstruct",
            cli_extra_args=cli_args,
            use_preset=False,
            connection=connection,
            image=image,
            video=video,
        )


class VE_RTXVideoSuperResolution:
    """RTX Video Super Resolution processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Upscaled image (Image mode) or preview frame.", "Upscaled video (Video mode).")
    DESCRIPTION = "NVIDIA RTX Video Super Resolution for images and videos via VE_CLI.exe."
    SEARCH_ALIASES = ["rtx vsr", "rtx video super resolution", "rtx upscale"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "vsr_quality": (
                    ["4 - Ultra", "3 - High", "2 - Medium", "1 - Low"],
                    {"default": "4 - Ultra", "tooltip": "VSR Quality level (1 - Low to 4 - Ultra)."},
                ),
                "sizing_mode": (
                    ["Scale factor", "Custom dimensions"],
                    {"default": "Scale factor", "tooltip": "Output sizing mode: Scale factor or Custom dimensions."},
                ),
                "scale_factor": (
                    ["1×", "1.5×", "2×", "3×", "4×"],
                    {"default": "2×", "tooltip": "Scale Factor when Sizing Mode is Scale factor."},
                ),
                "width": (
                    "INT",
                    {"default": 3840, "min": 2, "max": 32768, "step": 2, "tooltip": "Target Width (px) when Sizing Mode is Custom dimensions."},
                ),
                "height": (
                    "INT",
                    {"default": 2160, "min": 2, "max": 32768, "step": 2, "tooltip": "Target Height (px) when Sizing Mode is Custom dimensions."},
                ),
                "lock_aspect_ratio": (
                    "BOOLEAN",
                    {"default": True, "tooltip": "Lock Aspect Ratio when using Custom dimensions."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        vsr_quality: str,
        sizing_mode: str,
        scale_factor: str,
        width: int,
        height: int,
        lock_aspect_ratio: bool,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        q_val = VSR_QUALITY_MAP.get(vsr_quality, 4)
        s_val = RTX_SCALE_MAP.get(scale_factor, 2.0)
        settings = {
            "upscale_image_engine": "RTX Video Super Resolution",
            "upscale_engine": "RTX Video Super Resolution",
            "upscale_vsr_enabled": True,
            "upscale_image_vsr_quality": q_val,
            "upscale_vsr_quality": q_val,
            "upscale_image_size_mode": sizing_mode,
            "upscale_size_mode": sizing_mode,
            "upscale_image_scale_factor": float(s_val),
            "upscale_scale_factor": float(s_val),
            "upscale_image_width": int(width),
            "upscale_width": int(width),
            "upscale_image_height": int(height),
            "upscale_height": int(height),
            "upscale_image_aspect_lock": bool(lock_aspect_ratio),
            "upscale_aspect_lock": bool(lock_aspect_ratio),
        }
        return execute_ve_feature(
            feature_name="RTX Video Super Resolution",
            mode=mode,
            stage_id="super_resolution",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_RTXVideoHDR:
    """RTX Video HDR processing feature node (Video only - automatically locked to Video mode)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Preview frame.", "HDR10 video output.")
    DESCRIPTION = "NVIDIA RTX Video HDR (SDR to 10-bit HDR conversion) for videos via VE_CLI.exe."
    SEARCH_ALIASES = ["rtx video hdr", "sdr to hdr", "hdr video"]
    VIDEO_ONLY = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Video", "tooltip": "Locked to Video mode (RTX Video HDR supports video only)."}),
                "hdr_contrast": (
                    "INT",
                    {"default": 100, "min": 0, "max": 200, "step": 1, "display": "slider", "tooltip": "HDR Contrast (0..200)."},
                ),
                "hdr_saturation": (
                    "INT",
                    {"default": 100, "min": 0, "max": 200, "step": 1, "display": "slider", "tooltip": "HDR Saturation (0..200)."},
                ),
                "middle_gray": (
                    "INT",
                    {"default": 50, "min": 10, "max": 100, "step": 1, "display": "slider", "tooltip": "Middle Gray (10..100)."},
                ),
                "peak_luminance": (
                    "INT",
                    {"default": 1000, "min": 400, "max": 2000, "step": 50, "display": "slider", "tooltip": "Peak Luminance in nits (400..2000)."},
                ),
                "hdr_precision": (
                    ["Packed 10-bit", "Packed 10-bit (FP16)"],
                    {"default": "Packed 10-bit", "tooltip": "HDR internal surface precision."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        hdr_contrast: int,
        hdr_saturation: int,
        middle_gray: int,
        peak_luminance: int,
        hdr_precision: str,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        precision_val = "FP16" if "FP16" in hdr_precision else "Packed 10-bit"
        settings = {
            "upscale_hdr_enabled": True,
            "upscale_hdr_contrast": int(hdr_contrast),
            "upscale_hdr_saturation": int(hdr_saturation),
            "upscale_hdr_middle_gray": int(middle_gray),
            "upscale_hdr_peak_luminance": int(peak_luminance),
            "upscale_hdr_precision": precision_val,
            "hdr_mode": True,
        }
        return execute_ve_feature(
            feature_name="RTX Video HDR",
            mode="Video",
            stage_id="rtx_video_hdr",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
            video_only=True,
            force_hdr_video=True,
        )


class VE_DLSSFrameGeneration:
    """DLSS Frame Generation processing feature node (Video only - automatically locked to Video mode)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Preview frame.", "Frame-interpolated video output.")
    DESCRIPTION = "NVIDIA DLSS Frame Generation for videos (2x-8x multiplier or target FPS) via VE_CLI.exe."
    SEARCH_ALIASES = ["dlss frame generation", "dlss fg", "interpolate dlss"]
    VIDEO_ONLY = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Video", "tooltip": "Locked to Video mode (Frame Generation supports video only)."}),
                "frame_rate_mode": (
                    ["Multiplier", "Target FPS"],
                    {"default": "Multiplier", "tooltip": "Multiply source frame rate or target a specific FPS."},
                ),
                "multiplier": (
                    MULTIPLIER_CHOICES,
                    {"default": "2x", "tooltip": "Frame rate multiplier (2x to 8x) when Frame-rate mode is Multiplier."},
                ),
                "target_fps": (
                    FPS_CHOICES,
                    {"default": "60", "tooltip": "Target Output Frame Rate when Frame-rate mode is Target FPS."},
                ),
                "optical_flow_quality": (
                    ["High", "Medium", "Low"],
                    {"default": "High", "tooltip": "NVOFA Optical Flow Quality."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        frame_rate_mode: str,
        multiplier: str,
        target_fps: str,
        optical_flow_quality: str = "High",
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        mult_int = int(multiplier.lower().replace("x", "").strip())
        settings = {
            "frame_interpolation_provider": "DLSS",
            "frame_interpolation_frame_rate_mode": frame_rate_mode,
            "frame_interpolation_multiplier": mult_int,
            "frame_interpolation_target_fps": target_fps,
            "frame_interpolation_optical_flow_quality": optical_flow_quality,
        }
        cli_args = ["--interpolator", "dlss"]
        if frame_rate_mode == "Multiplier":
            cli_args.extend(["--multiplier", str(mult_int)])
        else:
            cli_args.extend(["--fps", str(target_fps)])

        return execute_ve_feature(
            feature_name="DLSS Frame Generation",
            mode="Video",
            stage_id="frame_generation",
            preset_settings=settings,
            cli_command="interpolate",
            cli_extra_args=cli_args,
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
            video_only=True,
        )


class VE_FSRFrameGeneration:
    """FSR Frame Generation processing feature node (Video only - automatically locked to Video mode)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Preview frame.", "Frame-interpolated video output.")
    DESCRIPTION = "AMD FidelityFX Super Resolution 3 (FSR 3) Frame Generation for videos via VE_CLI.exe."
    SEARCH_ALIASES = ["fsr frame generation", "fsr3", "amd frame generation"]
    VIDEO_ONLY = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Video", "tooltip": "Locked to Video mode (FSR Frame Generation supports video only)."}),
                "frame_rate_mode": (
                    ["Multiplier", "Target FPS"],
                    {"default": "Multiplier", "tooltip": "Multiply source frame rate or target a specific FPS."},
                ),
                "multiplier": (
                    MULTIPLIER_CHOICES,
                    {"default": "2x", "tooltip": "Frame rate multiplier (2x to 8x) when Frame-rate mode is Multiplier."},
                ),
                "target_fps": (
                    FPS_CHOICES,
                    {"default": "60", "tooltip": "Target Output Frame Rate when Frame-rate mode is Target FPS."},
                ),
                "fsr_gpu": (
                    "STRING",
                    {"default": "auto", "multiline": False, "tooltip": "DirectX 12 / FidelityFX GPU adapter (auto, DXGI index, or DXGI ID)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        frame_rate_mode: str,
        multiplier: str,
        target_fps: str,
        fsr_gpu: str = "auto",
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        mult_int = int(multiplier.lower().replace("x", "").strip())
        fsr_gpu_clean = (fsr_gpu or "auto").strip() or "auto"
        settings = {
            "frame_interpolation_provider": "FSR 3",
            "fsr_frame_generation_frame_rate_mode": frame_rate_mode,
            "fsr_frame_generation_multiplier": mult_int,
            "fsr_frame_generation_target_fps": target_fps,
            "fsr_adapter_id": fsr_gpu_clean,
        }
        cli_args = ["--interpolator", "fsr3", "--fsr-gpu", fsr_gpu_clean]
        if frame_rate_mode == "Multiplier":
            cli_args.extend(["--multiplier", str(mult_int)])
        else:
            cli_args.extend(["--fps", str(target_fps)])

        return execute_ve_feature(
            feature_name="FSR Frame Generation",
            mode="Video",
            stage_id="fsr_frame_generation",
            preset_settings=settings,
            cli_command="interpolate",
            cli_extra_args=cli_args,
            use_preset=False,
            connection=connection,
            image=image,
            video=video,
            video_only=True,
        )


class VE_VideoSuperResolution:
    """NVIDIA VFX Video Super Resolution processing feature node (Video only - automatically locked to Video mode)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Preview frame.", "Enhanced video output.")
    DESCRIPTION = "NVIDIA VFX Video Super Resolution (Standard Upscaling, Denoise, Deblur, High-Bitrate modes) via VE_CLI.exe."
    SEARCH_ALIASES = ["video super resolution", "vfx vsr", "nvidia vfx"]
    VIDEO_ONLY = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Video", "tooltip": "Locked to Video mode (Video Super Resolution supports video only)."}),
                "mode_family": (
                    ["Standard Upscaling Modes", "Denoise Modes", "Deblur Modes", "High-Bitrate Modes"],
                    {"default": "Standard Upscaling Modes", "tooltip": "VFX VSR mode family."},
                ),
                "quality": (
                    ["Bicubic", "Low", "Medium", "High", "Ultra"],
                    {"default": "High", "tooltip": "Quality preset within the selected Mode family."},
                ),
                "strength": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "max": 1.0, "step": 0.01, "display": "slider", "tooltip": "Effect strength (0..1)."},
                ),
                "sizing_mode": (
                    ["Scale factor", "Custom dimensions"],
                    {"default": "Scale factor", "tooltip": "Sizing Mode (applies to non-restoration upscaling modes)."},
                ),
                "scale_factor": (
                    ["1x", "1.5x", "2x", "3x", "4x"],
                    {"default": "2x", "tooltip": "Scale factor when Sizing Mode is Scale factor."},
                ),
                "width": (
                    "INT",
                    {"default": 3840, "min": 2, "max": 32768, "step": 2, "tooltip": "Target Width (px) when Sizing Mode is Custom dimensions."},
                ),
                "height": (
                    "INT",
                    {"default": 2160, "min": 2, "max": 32768, "step": 2, "tooltip": "Target Height (px) when Sizing Mode is Custom dimensions."},
                ),
                "lock_aspect_ratio": (
                    "BOOLEAN",
                    {"default": True, "tooltip": "Lock Aspect Ratio when using Custom dimensions."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        mode_family: str,
        quality: str,
        strength: float,
        sizing_mode: str,
        scale_factor: str,
        width: int,
        height: int,
        lock_aspect_ratio: bool,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        family_bases = {
            "Standard Upscaling Modes": 0,
            "Denoise Modes": 8,
            "Deblur Modes": 12,
            "High-Bitrate Modes": 16,
        }
        base = family_bases.get(mode_family, 0)
        if base == 0:
            q_offset = {"Bicubic": 0, "Low": 1, "Medium": 2, "High": 3, "Ultra": 4}.get(quality, 3)
            vsr_mode = q_offset
        else:
            q_offset = {"Bicubic": 0, "Low": 0, "Medium": 1, "High": 2, "Ultra": 3}.get(quality, 2)
            vsr_mode = base + q_offset

        scale_val = float(scale_factor.lower().replace("x", "").strip())
        settings = {
            "vfx_vsr_enabled": True,
            "vfx_vsr_mode": int(vsr_mode),
            "vfx_vsr_strength": float(strength),
            "vfx_size_mode": sizing_mode,
            "vfx_scale_factor": scale_val,
            "vfx_width": int(width),
            "vfx_height": int(height),
            "vfx_aspect_lock": bool(lock_aspect_ratio),
        }
        return execute_ve_feature(
            feature_name="Video Super Resolution",
            mode="Video",
            stage_id="vfx_vsr",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
            video_only=True,
        )


class VE_UpscaleLightweight:
    """Upscale (Lightweight) processing feature node (Video only - automatically locked to Video mode)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Preview frame.", "Upscaled video output.")
    DESCRIPTION = "Fast lightweight spatial video upscaling with sharpening via VE_CLI.exe."
    SEARCH_ALIASES = ["upscale lightweight", "vfx upscale", "fast video upscale"]
    VIDEO_ONLY = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Video", "tooltip": "Locked to Video mode (Upscale Lightweight supports video only)."}),
                "scale_factor": (
                    ["4/3x", "1.5x", "2x", "3x", "4x"],
                    {"default": "2x", "tooltip": "Lightweight upscale factor."},
                ),
                "sharpening_strength": (
                    "FLOAT",
                    {"default": 0.4, "min": 0.0, "max": 1.0, "step": 0.01, "display": "slider", "tooltip": "Sharpening strength (0..1)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        scale_factor: str,
        sharpening_strength: float,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        scale_map = {
            "4/3x": 4.0 / 3.0,
            "1.5x": 1.5,
            "2x": 2.0,
            "3x": 3.0,
            "4x": 4.0,
        }
        settings = {
            "vfx_upscale_enabled": True,
            "vfx_upscale_scale": float(scale_map.get(scale_factor, 2.0)),
            "vfx_upscale_strength": float(sharpening_strength),
        }
        return execute_ve_feature(
            feature_name="Upscale (Lightweight)",
            mode="Video",
            stage_id="vfx_upscale",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
            video_only=True,
        )


class VE_VideoFrameGeneration:
    """Video Frame Generation processing feature node (Video only - automatically locked to Video mode)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Preview frame.", "Frame-generated video output.")
    DESCRIPTION = "NVIDIA VFX Video Frame Generation with automatic scene-cut detection via VE_CLI.exe."
    SEARCH_ALIASES = ["video frame generation", "vfx frame generation"]
    VIDEO_ONLY = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Video", "tooltip": "Locked to Video mode (Video Frame Generation supports video only)."}),
                "model": (
                    ["Low", "Medium", "High"],
                    {"default": "Medium", "tooltip": "VFX Frame Generation model quality."},
                ),
                "frame_rate_mode": (
                    ["Multiplier", "Target FPS"],
                    {"default": "Multiplier", "tooltip": "Frame-rate mode: Multiplier or Target FPS."},
                ),
                "multiplier": (
                    MULTIPLIER_CHOICES,
                    {"default": "2x", "tooltip": "Multiplier (2x to 8x) when Frame-rate mode is Multiplier."},
                ),
                "target_fps": (
                    "STRING",
                    {"default": "60", "multiline": False, "tooltip": "Target FPS (> 0 and <= 1000) when Frame-rate mode is Target FPS."},
                ),
                "automatic_scene_cut_detection": (
                    "BOOLEAN",
                    {"default": True, "tooltip": "Enable automatic scene-cut detection."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        model: str,
        frame_rate_mode: str,
        multiplier: str,
        target_fps: str,
        automatic_scene_cut_detection: bool,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        model_idx = {"Low": 0, "Medium": 1, "High": 2}.get(model, 1)
        mult_int = int(multiplier.lower().replace("x", "").strip())
        fps_clean = (target_fps or "60").strip() or "60"
        settings = {
            "vfx_frame_generation_enabled": True,
            "vfx_frame_generation_model": int(model_idx),
            "vfx_frame_rate_mode": frame_rate_mode,
            "vfx_frame_multiplier": mult_int,
            "vfx_target_fps": fps_clean,
            "vfx_automatic_shot_detection": bool(automatic_scene_cut_detection),
        }
        return execute_ve_feature(
            feature_name="Video Frame Generation",
            mode="Video",
            stage_id="vfx_frame_generation",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
            video_only=True,
        )


class VE_Coloring:
    """Coloring & 3D LUT grading processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Color-graded image (Image mode) or preview frame.", "Color-graded video (Video mode).")
    DESCRIPTION = "3D .cube LUT & parametric color grading (Light & Color adjustments) for images and videos via VE_CLI.exe."
    SEARCH_ALIASES = ["color grading", "lut", "coloring", "exposure", "contrast"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "lut_file": (
                    "STRING",
                    {"default": "", "multiline": False, "tooltip": "Optional path to a 3D .cube LUT file."},
                ),
                "lut_resolution": (
                    ["33³", "65³", "129³"],
                    {"default": "33³", "tooltip": "3D LUT grid resolution."},
                ),
                "lut_strength": (
                    "INT",
                    {"default": 100, "min": 0, "max": 200, "step": 1, "display": "slider", "tooltip": "LUT Strength / Mix % (0..200)."},
                ),
                "exposure": (
                    "FLOAT",
                    {"default": 0.0, "min": -3.0, "max": 3.0, "step": 0.05, "display": "slider", "tooltip": "Exposure in EV (-3.0..3.0)."},
                ),
                "contrast": (
                    "INT",
                    {"default": 0, "min": -100, "max": 100, "step": 1, "display": "slider", "tooltip": "Contrast % (-100..100)."},
                ),
                "highlights": (
                    "INT",
                    {"default": 0, "min": -100, "max": 100, "step": 1, "display": "slider", "tooltip": "Highlights % (-100..100)."},
                ),
                "shadows": (
                    "INT",
                    {"default": 0, "min": -100, "max": 100, "step": 1, "display": "slider", "tooltip": "Shadows % (-100..100)."},
                ),
                "whites": (
                    "INT",
                    {"default": 0, "min": -100, "max": 100, "step": 1, "display": "slider", "tooltip": "Whites % (-100..100)."},
                ),
                "blacks": (
                    "INT",
                    {"default": 0, "min": -100, "max": 100, "step": 1, "display": "slider", "tooltip": "Blacks % (-100..100)."},
                ),
                "midtones": (
                    "INT",
                    {"default": 0, "min": -100, "max": 100, "step": 1, "display": "slider", "tooltip": "Midtones % (-100..100)."},
                ),
                "temperature": (
                    "INT",
                    {"default": 0, "min": -100, "max": 100, "step": 1, "display": "slider", "tooltip": "Color Temperature (-100..100)."},
                ),
                "tint": (
                    "INT",
                    {"default": 0, "min": -100, "max": 100, "step": 1, "display": "slider", "tooltip": "Color Tint (-100..100)."},
                ),
                "hue_shift": (
                    "INT",
                    {"default": 0, "min": -180, "max": 180, "step": 1, "display": "slider", "tooltip": "Hue Shift in degrees (-180..180)."},
                ),
                "vibrance": (
                    "INT",
                    {"default": 0, "min": -100, "max": 100, "step": 1, "display": "slider", "tooltip": "Vibrance % (-100..100)."},
                ),
                "saturation": (
                    "INT",
                    {"default": 0, "min": -100, "max": 100, "step": 1, "display": "slider", "tooltip": "Saturation % (-100..100)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        lut_file: str,
        lut_resolution: str,
        lut_strength: int,
        exposure: float,
        contrast: int,
        highlights: int,
        shadows: int,
        whites: int,
        blacks: int,
        midtones: int,
        temperature: int,
        tint: int,
        hue_shift: int,
        vibrance: int,
        saturation: int,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        settings = {
            "lut_path": lut_file.strip().strip('"'),
            "lut_resolution": LUT_RES_MAP.get(lut_resolution, 33),
            "lut_mix": int(lut_strength),
            "lut_exposure": round(float(exposure), 2),
            "lut_contrast": int(contrast),
            "lut_highlights": int(highlights),
            "lut_shadows": int(shadows),
            "lut_whites": int(whites),
            "lut_blacks": int(blacks),
            "lut_midtones": int(midtones),
            "lut_temperature": int(temperature),
            "lut_tint": int(tint),
            "lut_hue": int(hue_shift),
            "lut_vibrance": int(vibrance),
            "lut_saturation": int(saturation),
        }
        return execute_ve_feature(
            feature_name="Coloring",
            mode=mode,
            stage_id="coloring",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_Sharpening:
    """Sharpening (AMD CAS / NVIDIA NIS) processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Sharpened image (Image mode) or preview frame.", "Sharpened video (Video mode).")
    DESCRIPTION = "AMD FidelityFX Contrast Adaptive Sharpening (CAS) and NVIDIA Image Sharpening (NIS) via VE_CLI.exe."
    SEARCH_ALIASES = ["sharpen", "amd cas", "nvidia nis", "sharpening"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "sharpening_method": (
                    ["AMD CAS", "NVIDIA NIS"],
                    {"default": "AMD CAS", "tooltip": "Sharpening algorithm: AMD CAS or NVIDIA NIS."},
                ),
                "sharpness": (
                    "INT",
                    {"default": 50, "min": 0, "max": 100, "step": 1, "display": "slider", "tooltip": "Sharpness strength % (0..100)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        sharpening_method: str,
        sharpness: int,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        settings = {
            "sharpening_method": sharpening_method,
            "cas_sharpness": int(sharpness),
        }
        return execute_ve_feature(
            feature_name="Sharpening",
            mode=mode,
            stage_id="cas_sharpening",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_Grain:
    """Film Grain processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Grained image (Image mode) or preview frame.", "Grained video (Video mode).")
    DESCRIPTION = "Realistic film grain synthesis with tonal response and temporal animation via VE_CLI.exe."
    SEARCH_ALIASES = ["film grain", "grain", "noise"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "grain_amount": (
                    "INT",
                    {"default": 20, "min": 0, "max": 100, "step": 1, "display": "slider", "tooltip": "Grain Amount % (0..100)."},
                ),
                "grain_size": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.5, "max": 4.0, "step": 0.05, "display": "slider", "tooltip": "Grain Size in px (0.5..4.0)."},
                ),
                "color_grain": (
                    "INT",
                    {"default": 0, "min": 0, "max": 100, "step": 1, "display": "slider", "tooltip": "Color Grain chroma amount % (0..100)."},
                ),
                "tonal_response": (
                    "INT",
                    {"default": 70, "min": 0, "max": 100, "step": 1, "display": "slider", "tooltip": "Tonal Response % (0..100)."},
                ),
                "grain_seed": (
                    "INT",
                    {"default": 0, "min": 0, "max": 65535, "step": 1, "display": "slider", "tooltip": "Deterministic Grain Seed (0..65535)."},
                ),
                "animated_grain": (
                    "BOOLEAN",
                    {"default": True, "tooltip": "Animate grain across frames (Video mode)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        grain_amount: int,
        grain_size: float,
        color_grain: int,
        tonal_response: int,
        grain_seed: int,
        animated_grain: bool = True,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        settings = {
            "grain_amount": int(grain_amount),
            "grain_size": float(grain_size),
            "grain_color": int(color_grain),
            "grain_response": int(tonal_response),
            "grain_seed": int(grain_seed),
            "grain_animated": bool(animated_grain),
        }
        return execute_ve_feature(
            feature_name="Grain",
            mode=mode,
            stage_id="grain",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_DenoisingStandard:
    """Denoising (Standard) Vulkan shader processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Denoised image (Image mode) or preview frame.", "Denoised video (Video mode).")
    DESCRIPTION = "Standard Vulkan shader denoising at native resolution with adjustable intensity via VE_CLI.exe."
    SEARCH_ALIASES = ["standard denoise", "denoising standard", "free denoise", "vulkan denoise"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "intensity": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "max": 2.0, "step": 0.05, "display": "slider", "tooltip": "Denoising intensity (0.0..2.0)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        intensity: float = 1.0,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        settings = {
            "standard_image_denoise_mode": "Standard",
            "standard_video_denoise_mode": "Standard",
            "standard_image_denoise_intensity": float(intensity),
            "standard_video_denoise_intensity": float(intensity),
        }
        return execute_ve_feature(
            feature_name="Denoising (Standard)",
            mode=mode,
            stage_id="denoising",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_DeblurringStandard:
    """Deblurring (Standard) Vulkan shader processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Deblurred image (Image mode) or preview frame.", "Deblurred video (Video mode).")
    DESCRIPTION = "Standard Vulkan shader deblurring at native resolution with adjustable intensity via VE_CLI.exe."
    SEARCH_ALIASES = ["standard deblur", "deblurring standard", "free deblur", "vulkan deblur"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "intensity": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "max": 2.0, "step": 0.05, "display": "slider", "tooltip": "Deblurring intensity (0.0..2.0)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        intensity: float = 1.0,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        settings = {
            "standard_image_deblur_mode": "Standard",
            "standard_video_deblur_mode": "Standard",
            "standard_image_deblur_intensity": float(intensity),
            "standard_video_deblur_intensity": float(intensity),
        }
        return execute_ve_feature(
            feature_name="Deblurring (Standard)",
            mode=mode,
            stage_id="deblurring",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_DebandingStandard:
    """Debanding (Standard) Vulkan shader processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Debanded image (Image mode) or preview frame.", "Debanded video (Video mode).")
    DESCRIPTION = "Standard Vulkan shader debanding at native resolution with adjustable intensity via VE_CLI.exe."
    SEARCH_ALIASES = ["deband", "debanding", "debanding standard", "banding", "vulkan deband"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "intensity": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "max": 2.0, "step": 0.05, "display": "slider", "tooltip": "Debanding intensity (0.0..2.0)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        intensity: float = 1.0,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        settings = {
            "standard_image_deband_mode": "Standard",
            "standard_video_deband_mode": "Standard",
            "standard_image_deband_intensity": float(intensity),
            "standard_video_deband_intensity": float(intensity),
        }
        return execute_ve_feature(
            feature_name="Debanding (Standard)",
            mode=mode,
            stage_id="debanding",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_DeflickeringStandard:
    """Deflickering (Standard) Vulkan shader processing feature node (Video only - automatically locked to Video mode)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Preview frame.", "Deflickered video output.")
    DESCRIPTION = "Standard Vulkan shader deflickering for videos at native resolution with adjustable intensity via VE_CLI.exe."
    SEARCH_ALIASES = ["deflicker", "deflickering", "deflickering standard", "flicker", "vulkan deflicker"]
    VIDEO_ONLY = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Video", "tooltip": "Locked to Video mode (Deflickering supports video only)."}),
                "intensity": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "max": 2.0, "step": 0.05, "display": "slider", "tooltip": "Deflickering intensity (0.0..2.0)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        intensity: float = 1.0,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        settings = {
            "standard_video_deflicker_mode": "Standard",
            "standard_video_deflicker_intensity": float(intensity),
        }
        return execute_ve_feature(
            feature_name="Deflickering (Standard)",
            mode="Video",
            stage_id="deflickering",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
            video_only=True,
        )


class VE_UpscaleStandard:
    """Upscale (Standard) Vulkan shader processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Upscaled image (Image mode) or preview frame.", "Upscaled video (Video mode).")
    DESCRIPTION = (
        "Standard Vulkan shader upscaling (Performance, Performance Sharp, Quality, Quality Sharp) "
        "for images and videos via VE_CLI.exe."
    )
    SEARCH_ALIASES = ["standard upscale", "upscale standard", "free upscale", "vulkan upscale"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "variant": (
                    STANDARD_UPSCALE_VARIANTS,
                    {"default": "Performance", "tooltip": "Standard upscale quality/sharpness variant."},
                ),
                "intensity": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "max": 2.0, "step": 0.05, "display": "slider", "tooltip": "Upscale shader intensity (0.0..2.0)."},
                ),
                "image_upscale_factor": (
                    ["1×", "2×", "4×", "6×", "8×"],
                    {"default": "2×", "tooltip": "Upscale factor (1x, 2x, 4x, 6x, 8x) for Image mode."},
                ),
                "video_upscale_mode": (
                    ["Multiplier", "Target Resolution"],
                    {"default": "Multiplier", "tooltip": "Video upscale sizing mode: Multiplier (2x/4x) or Target Resolution."},
                ),
                "video_multiplier": (
                    ["2×", "4×"],
                    {"default": "2×", "tooltip": "Video upscale multiplier (2x or 4x) when Video Upscale Mode is Multiplier."},
                ),
                "video_target_resolution": (
                    list(AI_VIDEO_TARGET_MAP.keys()),
                    {"default": "1920x1080 (Full HD)", "tooltip": "Target Output Resolution when Video Upscale Mode is Target Resolution."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        variant: str = "Performance",
        intensity: float = 1.0,
        image_upscale_factor: str = "2×",
        video_upscale_mode: str = "Multiplier",
        video_multiplier: str = "2×",
        video_target_resolution: str = "1920x1080 (Full HD)",
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        img_scale = AI_IMAGE_SCALE_MAP.get(image_upscale_factor, 2)
        vid_scale = AI_VIDEO_SCALE_MAP.get(video_multiplier, 2)
        vid_target = AI_VIDEO_TARGET_MAP.get(video_target_resolution, "1920x1080")
        settings = {
            "standard_image_upscale_mode": "Standard",
            "standard_video_upscale_mode": "Standard",
            "standard_image_upscale_variant": variant,
            "standard_video_upscale_variant": variant,
            "standard_image_upscale_intensity": float(intensity),
            "standard_video_upscale_intensity": float(intensity),
            "standard_image_upscale_multiplier": int(img_scale),
            "standard_video_upscale_multiplier": int(vid_scale),
            "standard_video_upscale_size_mode": video_upscale_mode,
            "standard_video_upscale_target": vid_target,
        }
        stage_id = "visionnext" if mode == "Image" else "peakmagnetar"
        return execute_ve_feature(
            feature_name="Upscale (Standard)",
            mode=mode,
            stage_id=stage_id,
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_ReShade:
    """ReShade post-processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("ReShade-processed image (Image mode) or preview frame.", "ReShade-processed video (Video mode).")
    DESCRIPTION = (
        "Apply ReShade .ini presets and .fx shaders to images and videos with optional MoGe-2 AI depth "
        "and AMD FidelityFX Optical Flow temporal stabilization via VE_CLI.exe."
    )
    SEARCH_ALIASES = ["reshade", "fx shader", "post processing", "moge"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "reshade_preset": (
                    "STRING",
                    {"default": "", "multiline": False, "tooltip": "Path to a ReShade .ini preset file (leave empty for Visual Enhancer's default preset)."},
                ),
                "shader_search_paths": (
                    "STRING",
                    {"default": "", "multiline": False, "tooltip": "Optional shader (.fx/.fxh) search folder(s), separated by ';'."},
                ),
                "texture_search_paths": (
                    "STRING",
                    {"default": "", "multiline": False, "tooltip": "Optional texture/LUT search folder(s), separated by ';'."},
                ),
                "parameter_overrides": (
                    "STRING",
                    {"default": "", "multiline": True, "tooltip": "Optional parameter overrides (KEY=VALUE lines or JSON object)."},
                ),
                "mix": (
                    "INT",
                    {"default": 100, "min": 0, "max": 100, "step": 1, "display": "slider", "tooltip": "Blend factor % between source and ReShade output (0..100)."},
                ),
                "depth_mode": (
                    ["Auto", "Off", "AI Depth"],
                    {"default": "Auto", "tooltip": "Depth buffer mode (Auto, Off, or MoGe-2 AI Depth)."},
                ),
                "depth_resolution": (
                    "INT",
                    {"default": 1008, "min": 196, "max": 1008, "step": 14, "display": "slider", "tooltip": "AI depth resolution (multiple of 14, 196..1008)."},
                ),
                "temporal_stability": (
                    ["Auto", "Quality", "Spatial Only (Off)"],
                    {"default": "Auto", "tooltip": "Video temporal stabilization policy using AMD FidelityFX Optical Flow."},
                ),
                "temporal_strength": (
                    "INT",
                    {"default": 75, "min": 0, "max": 100, "step": 1, "display": "slider", "tooltip": "Video temporal stabilization strength % (0..100)."},
                ),
                "precision_policy": (
                    ["Auto", "FP16", "8-bit sRGB Compatibility"],
                    {"default": "Auto", "tooltip": "Internal shader surface precision policy."},
                ),
                "hdr_policy": (
                    ["Auto", "HDR Aware", "SDR Adapter", "Reject Unsupported"],
                    {"default": "Auto", "tooltip": "HDR handling policy for ReShade effects."},
                ),
                "preserve_alpha": (
                    "BOOLEAN",
                    {"default": True, "tooltip": "Preserve input alpha channel."},
                ),
                "deterministic_seed": (
                    "INT",
                    {"default": 0, "min": 0, "max": 65535, "step": 1, "display": "slider", "tooltip": "Deterministic seed for stochastic ReShade effects (0..65535)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        reshade_preset: str = "",
        shader_search_paths: str = "",
        texture_search_paths: str = "",
        parameter_overrides: str = "",
        mix: int = 100,
        depth_mode: str = "Auto",
        depth_resolution: int = 1008,
        temporal_stability: str = "Auto",
        temporal_strength: int = 75,
        precision_policy: str = "Auto",
        hdr_policy: str = "Auto",
        preserve_alpha: bool = True,
        deterministic_seed: int = 0,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        preset_clean = reshade_preset.strip().strip('"')
        shaders_clean = shader_search_paths.strip()
        textures_clean = texture_search_paths.strip()
        overrides_clean = parameter_overrides.strip()
        # Snap depth_resolution to a valid multiple of 14 within [196, 1008]
        snapped_depth_res = max(196, min(1008, int(round(int(depth_resolution) / 14.0) * 14)))
        mix_clamped = max(0, min(100, int(mix)))
        temp_strength_clamped = max(0, min(100, int(temporal_strength)))
        seed_clamped = max(0, min(65535, int(deterministic_seed)))

        settings = {
            # Video ReShade settings
            "reshade_preset_path": preset_clean,
            "reshade_shader_search_paths": shaders_clean,
            "reshade_texture_search_paths": textures_clean,
            "reshade_parameter_overrides": overrides_clean,
            "reshade_mix": mix_clamped,
            "reshade_depth_mode": depth_mode,
            "reshade_depth_resolution": snapped_depth_res,
            "reshade_temporal_stability": temporal_stability,
            "reshade_temporal_strength": temp_strength_clamped,
            "reshade_precision_policy": precision_policy,
            "reshade_hdr_policy": hdr_policy,
            "reshade_preserve_alpha": bool(preserve_alpha),
            "reshade_deterministic_seed": seed_clamped,
            # Image ReShade settings
            "reshade_image_configured": True,
            "reshade_image_preset_path": preset_clean,
            "reshade_image_shader_search_paths": shaders_clean,
            "reshade_image_texture_search_paths": textures_clean,
            "reshade_image_parameter_overrides": overrides_clean,
            "reshade_image_mix": mix_clamped,
            "reshade_image_depth_mode": depth_mode,
            "reshade_image_depth_resolution": snapped_depth_res,
            "reshade_image_precision_policy": precision_policy,
            "reshade_image_hdr_policy": hdr_policy,
            "reshade_image_preserve_alpha": bool(preserve_alpha),
            "reshade_image_deterministic_seed": seed_clamped,
        }
        return execute_ve_feature(
            feature_name="ReShade",
            mode=mode,
            stage_id="reshade",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_Relight:
    """Relight processing feature node (Image only - automatically locked to Image mode)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Relit image output.", "Unused (Relight is Image-only).")
    DESCRIPTION = (
        "Relight images with 3 (Small), 5 (Standard), or 9 (Large) point lights and 30 studio/cinematic "
        "lighting presets powered by MoGe-2 surface normals via VE_CLI.exe."
    )
    SEARCH_ALIASES = ["relight", "lighting", "studio light", "3d light", "moge"]
    IMAGE_ONLY = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Locked to Image mode (Relight supports images only)."}),
                "size_mode": (
                    ["Small", "Standard", "Large"],
                    {"default": "Small", "tooltip": "Active light count tier: Small (3 lights), Standard (5 lights), or Large (9 lights)."},
                ),
                "preset": (
                    RELIGHT_PRESET_CHOICES,
                    {"default": "Classic Portrait", "tooltip": "Lighting preset (Original, 10 Small, 10 Standard, 10 Large, or Custom)."},
                ),
                "intensity": (
                    "INT",
                    {"default": 50, "min": 0, "max": 100, "step": 1, "display": "slider", "tooltip": "Relighting intensity % (0..100)."},
                ),
                "target_x": (
                    "FLOAT",
                    {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.01, "display": "slider", "tooltip": "Subject focus target X coordinate (0.0..1.0)."},
                ),
                "target_y": (
                    "FLOAT",
                    {"default": 0.5, "min": 0.0, "max": 1.0, "step": 0.01, "display": "slider", "tooltip": "Subject focus target Y coordinate (0.0..1.0)."},
                ),
                "lights_json": (
                    "STRING",
                    {"default": "", "multiline": False, "tooltip": "Optional custom lights JSON override (leave empty to use the selected preset)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str = "Image",
        size_mode: str = "Small",
        preset: str = "Classic Portrait",
        intensity: int = 50,
        target_x: float = 0.5,
        target_y: float = 0.5,
        lights_json: str = "",
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        settings = {
            "relight_size_mode": size_mode,
            "relight_preset": preset,
            "relight_intensity": max(0, min(100, int(intensity))),
            "relight_target_x": max(0.0, min(1.0, float(target_x))),
            "relight_target_y": max(0.0, min(1.0, float(target_y))),
            "relight_show_overlay": False,
            "relight_lights_json": lights_json.strip(),
        }
        return execute_ve_feature(
            feature_name="Relight",
            mode="Image",
            stage_id="relight",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
            image_only=True,
        )


class VE_GLSLShaders:
    """GLSL Shaders processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Shader-processed image (Image mode) or preview frame.", "Shader-processed video (Video mode).")
    DESCRIPTION = (
        "Apply a local mpv/libplacebo .glsl shader to images and videos with configurable intensity and "
        "output scaling via VE_CLI.exe."
    )
    SEARCH_ALIASES = ["glsl", "glsl shader", "mpv shader", "libplacebo", "anime4k"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "shader_path": (
                    "STRING",
                    {"default": "", "multiline": False, "tooltip": "Path to a local mpv/libplacebo .glsl shader file."},
                ),
                "intensity": (
                    "FLOAT",
                    {"default": 1.0, "min": 0.0, "max": 2.0, "step": 0.05, "display": "slider", "tooltip": "Shader blend intensity (0.0..2.0)."},
                ),
                "image_scale": (
                    ["1×", "2×", "4×", "6×", "8×"],
                    {"default": "1×", "tooltip": "Output scale factor (1x, 2x, 4x, 6x, 8x) for Image mode."},
                ),
                "video_size_mode": (
                    ["Multiplier", "Target Resolution"],
                    {"default": "Multiplier", "tooltip": "Video sizing mode: Multiplier (1x/2x/4x) or Target Resolution."},
                ),
                "video_scale": (
                    ["1×", "2×", "4×"],
                    {"default": "1×", "tooltip": "Video scale multiplier (1x, 2x, or 4x) when Video Size Mode is Multiplier."},
                ),
                "video_target_resolution": (
                    list(AI_VIDEO_TARGET_MAP.keys()),
                    {"default": "1920x1080 (Full HD)", "tooltip": "Target Output Resolution when Video Size Mode is Target Resolution."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        shader_path: str = "",
        intensity: float = 1.0,
        image_scale: str = "1×",
        video_size_mode: str = "Multiplier",
        video_scale: str = "1×",
        video_target_resolution: str = "1920x1080 (Full HD)",
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        clean_path = shader_path.strip().strip('"')
        if not clean_path:
            raise ValueError("[GLSL Shaders] Please specify a path to a local .glsl shader file in 'shader_path'.")
        img_scale = AI_IMAGE_SCALE_MAP.get(image_scale, 1)
        vid_scale = VIDEO_SCALE_WITH_1X_MAP.get(video_scale, 1)
        vid_target = AI_VIDEO_TARGET_MAP.get(video_target_resolution, "1920x1080")

        settings = {
            "glsl_image_path": clean_path,
            "glsl_video_path": clean_path,
            "glsl_image_intensity": float(intensity),
            "glsl_video_intensity": float(intensity),
            "glsl_image_scale": int(img_scale),
            "glsl_video_scale": int(vid_scale),
            "glsl_video_size_mode": video_size_mode,
            "glsl_video_target": vid_target,
        }
        return execute_ve_feature(
            feature_name="GLSL Shaders",
            mode=mode,
            stage_id="glsl_shaders",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


# ============================================================================
# PAID (SUBSCRIPTION) PROCESSING FEATURE NODES (Listed at Bottom)
# ============================================================================


class VE_DenoisingPaid:
    """Denoising (Paid) processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Denoised image (Image mode) or preview frame.", "Denoised video (Video mode).")
    DESCRIPTION = "AI Denoising (ClearMagnetar) with optional Noise Adaptation via VE_CLI.exe. Requires an active Visual Enhancer subscription."
    SEARCH_ALIASES = ["denoise", "denoising", "clearmagnetar"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "noise_adaptation": (
                    "BOOLEAN",
                    {"default": False, "tooltip": "Enable Noise Adaptation translator network."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        noise_adaptation: bool = False,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        settings = {
            "standard_image_denoise_mode": "AI Advanced",
            "standard_video_denoise_mode": "AI Advanced",
            "denoise_image_translator": bool(noise_adaptation),
            "denoise_video_translator": bool(noise_adaptation),
        }
        return execute_ve_feature(
            feature_name="Denoising (Paid)",
            mode=mode,
            stage_id="denoising",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_DeblurringPaid:
    """Deblurring (Paid) processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Deblurred image (Image mode) or preview frame.", "Deblurred video (Video mode).")
    DESCRIPTION = "AI Deblurring (FocusPulsar) for images and videos via VE_CLI.exe. Requires an active Visual Enhancer subscription."
    SEARCH_ALIASES = ["deblur", "deblurring", "focuspulsar"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        settings = {
            "standard_image_deblur_mode": "AI Advanced",
            "standard_video_deblur_mode": "AI Advanced",
        }
        return execute_ve_feature(
            feature_name="Deblurring (Paid)",
            mode=mode,
            stage_id="deblurring",
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_UpscalePaid:
    """Upscale (Paid) AI Upscaling processing feature node (Image & Video)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("AI-upscaled image (Image mode) or preview frame.", "AI-upscaled video (Video mode).")
    DESCRIPTION = (
        "AI Upscale (VisionNext, RazorNext, ResolveNext, ResolveNext Lite, MotionNext, Honed, "
        "PeakMagnetar, OptiPulsar, Lucid, Lucid 2) for images and videos via VE_CLI.exe. "
        "Requires an active Visual Enhancer subscription."
    )
    SEARCH_ALIASES = ["ai upscale", "visionnext", "razornext", "resolvenext", "resolvenext lite", "motionnext", "honed", "peakmagnetar", "optipulsar", "lucid"]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Image", "tooltip": "Processing mode: Image or Video."}),
                "image_model": (
                    ["VisionNext", "RazorNext", "ResolveNext", "ResolveNext Lite", "MotionNext", "PeakMagnetar", "OptiPulsar", "Lucid", "Lucid 2"],
                    {"default": "VisionNext", "tooltip": "AI Upscale model for Image mode."},
                ),
                "image_upscale_factor": (
                    ["1×", "2×", "4×", "6×", "8×"],
                    {"default": "2×", "tooltip": "Upscale Factor (1x, 2x, 4x, 6x, 8x; MotionNext supports 1x, 2x, 4x) for Image mode."},
                ),
                "video_model": (
                    ["PeakMagnetar", "OptiPulsar", "RazorNext", "VisionNext", "ResolveNext", "ResolveNext Lite", "Honed", "MotionNext"],
                    {"default": "PeakMagnetar", "tooltip": "AI Upscale model for Video mode."},
                ),
                "video_upscale_mode": (
                    ["Multiplier", "Target Resolution"],
                    {"default": "Multiplier", "tooltip": "Video upscale sizing mode: Multiplier (2x/4x; 1x/2x/4x for Honed, MotionNext, ResolveNext, ResolveNext Lite) or Target Resolution."},
                ),
                "video_multiplier": (
                    ["1×", "2×", "4×"],
                    {"default": "2×", "tooltip": "Video upscale multiplier (2x or 4x; 1x is supported by Honed, MotionNext, ResolveNext, and ResolveNext Lite) when Video Upscale Mode is Multiplier."},
                ),
                "video_target_resolution": (
                    list(AI_VIDEO_TARGET_MAP.keys()),
                    {"default": "1920x1080 (Full HD)", "tooltip": "Target Output Resolution when Video Upscale Mode is Target Resolution."},
                ),
                "tile_size": (
                    ["auto", "256", "512"],
                    {"default": "auto", "tooltip": "VisionNext tile size (--tile auto|256|512)."},
                ),
                "memory_budget": (
                    ["auto", "unlimited", "12", "8", "6"],
                    {"default": "auto", "tooltip": "RazorNext GPU memory budget in GB (--memory-budget auto|unlimited|12|8|6)."},
                ),
                "ai_framework": (
                    ["auto", "cuda", "xpu", "rocm"],
                    {"default": "auto", "tooltip": "AI Inferencing Framework."},
                ),
                "upscale_gpu": (
                    "STRING",
                    {"default": "auto", "multiline": False, "tooltip": "Upscale GPU selection (auto or DXGI adapter ID)."},
                ),
                "lucid_sharpness": (
                    "INT",
                    {"default": 0, "min": 0, "max": 100, "step": 1, "display": "slider", "tooltip": "Lucid / Lucid 2 Sharpness (0..100)."},
                ),
                "lucid_deblur": (
                    "INT",
                    {"default": 0, "min": 0, "max": 100, "step": 1, "display": "slider", "tooltip": "Lucid / Lucid 2 Deblur (0..100)."},
                ),
                "lucid_denoise": (
                    "INT",
                    {"default": 0, "min": 0, "max": 100, "step": 1, "display": "slider", "tooltip": "Lucid / Lucid 2 Denoise (0..100)."},
                ),
                "lucid_decompression": (
                    "INT",
                    {"default": 0, "min": 0, "max": 100, "step": 1, "display": "slider", "tooltip": "Lucid / Lucid 2 Decompression (0..100)."},
                ),
                "resolvenext_imagination": (
                    "INT",
                    {"default": 4, "min": 0, "max": 8, "step": 1, "display": "slider", "tooltip": "ResolveNext / ResolveNext Lite creative detail generation (0..8; image default 4, video default 2)."},
                ),
                "honed_sharpness_mode": (
                    ["Auto", "Manual"],
                    {"default": "Auto", "tooltip": "Honed (Video) sharpness mode: Auto or Manual."},
                ),
                "honed_sharpness": (
                    "INT",
                    {"default": 0, "min": -100, "max": 100, "step": 1, "display": "slider", "tooltip": "Honed (Video) manual sharpness (-100..100) when Honed Sharpness Mode is Manual."},
                ),
                "motionnext_mode": (
                    ["Fast", "Detail"],
                    {"default": "Fast", "tooltip": "MotionNext model mode (Fast or Detail)."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        image_model: str,
        image_upscale_factor: str,
        video_model: str,
        video_upscale_mode: str,
        video_multiplier: str,
        video_target_resolution: str,
        tile_size: str = "auto",
        memory_budget: str = "auto",
        ai_framework: str = "auto",
        upscale_gpu: str = "auto",
        lucid_sharpness: int = 0,
        lucid_deblur: int = 0,
        lucid_denoise: int = 0,
        lucid_decompression: int = 0,
        resolvenext_imagination: int = 4,
        honed_sharpness_mode: str = "Auto",
        honed_sharpness: int = 0,
        motionnext_mode: str = "Fast",
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        img_scale = AI_IMAGE_SCALE_MAP.get(image_upscale_factor, 2)
        vid_scale = VIDEO_SCALE_WITH_1X_MAP.get(video_multiplier, 2)
        if mode == "Image" and image_model == "MotionNext" and img_scale not in (1, 2, 4):
            raise ValueError(
                "[Upscale (Paid)] MotionNext supports 1×, 2×, or 4× in Image mode. "
                "Select 1×, 2×, or 4×, or choose a different Image Model."
            )
        if mode == "Video" and video_upscale_mode == "Multiplier" and vid_scale == 1 and video_model not in ONE_X_VIDEO_MODELS:
            raise ValueError(
                f"[Upscale (Paid)] 1× video multiplier is only supported by Honed, MotionNext, ResolveNext, and ResolveNext Lite. "
                f"Select 2× or 4× for {video_model}, or switch Video Model."
            )
        vid_target = AI_VIDEO_TARGET_MAP.get(video_target_resolution, "1920x1080")
        tile_int = 0 if tile_size == "auto" else int(tile_size)
        mem_int = -1 if memory_budget == "auto" else (0 if memory_budget == "unlimited" else int(memory_budget))
        gpu_clean = (upscale_gpu or "auto").strip() or "auto"
        imagination_clamped = max(0, min(8, int(resolvenext_imagination)))
        honed_sharp_clamped = max(-100, min(100, int(honed_sharpness)))
        motionnext_img_scale = int(img_scale if img_scale in (1, 2, 4) else 2)
        motionnext_mode_val = "Detail" if motionnext_mode == "Detail" else "Fast"

        settings = {
            "standard_image_upscale_mode": "AI Advanced",
            "standard_video_upscale_mode": "AI Advanced",
            "upscale_image_engine": "AI Upscale",
            "upscale_image_model": image_model,
            "upscale_image_visionnext_scale": float(img_scale),
            "upscale_image_razornext_scale": float(img_scale),
            "upscale_image_resolvenext_scale": float(img_scale),
            "upscale_image_resolvenext_imagination": imagination_clamped,
            "upscale_image_resolvenextlite_scale": float(img_scale),
            "upscale_image_resolvenextlite_imagination": imagination_clamped,
            "upscale_image_motionnext_scale": motionnext_img_scale,
            "upscale_image_motionnext_mode": motionnext_mode_val,
            "upscale_image_magnetar_scale": int(img_scale),
            "upscale_image_lucid_scale": int(img_scale),
            "upscale_image_lucid2_scale": int(img_scale),
            "upscale_image_visionnext_tile": tile_int,
            "upscale_image_razornext_memory": mem_int,
            "upscale_image_visionnext_gpu": gpu_clean,
            "upscale_ai_framework": ai_framework,
            "upscale_image_lucid_sharpness": int(lucid_sharpness),
            "upscale_image_lucid_deblur": int(lucid_deblur),
            "upscale_image_lucid_denoise": int(lucid_denoise),
            "upscale_image_lucid_decompression": int(lucid_decompression),
            "upscale_image_lucid2_sharpness": int(lucid_sharpness),
            "upscale_image_lucid2_deblur": int(lucid_deblur),
            "upscale_image_lucid2_denoise": int(lucid_denoise),
            "upscale_image_lucid2_decompression": int(lucid_decompression),
            "upscale_engine": video_model,
            "upscale_video_model": video_model,
            "upscale_video_resolvenext_scale": int(vid_scale),
            "upscale_video_resolvenext_imagination": imagination_clamped,
            "upscale_video_resolvenextlite_scale": int(vid_scale),
            "upscale_video_resolvenextlite_imagination": imagination_clamped,
            "upscale_video_motionnext_scale": int(vid_scale),
            "upscale_video_motionnext_mode": motionnext_mode_val,
            "upscale_video_honed_scale": int(vid_scale),
            "upscale_video_honed_sharpness_mode": honed_sharpness_mode,
            "upscale_video_honed_sharpness": honed_sharp_clamped,
            "upscale_peakmagnetar_mode": video_upscale_mode,
            "upscale_peakmagnetar_scale": int(vid_scale if vid_scale in (2, 4) else 2),
            "upscale_peakmagnetar_target": vid_target,
        }

        stage_id = "visionnext" if mode == "Image" else "peakmagnetar"
        return execute_ve_feature(
            feature_name="Upscale (Paid)",
            mode=mode,
            stage_id=stage_id,
            preset_settings=settings,
            cli_command="render",
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
        )


class VE_FrameInterpolationPaid:
    """Frame Interpolation (Paid) Glide processing feature node (Video only - automatically locked to Video mode)."""

    CATEGORY = CATEGORY
    FUNCTION = "process"
    RETURN_TYPES = ("IMAGE", "VIDEO")
    RETURN_NAMES = ("image", "video")
    OUTPUT_TOOLTIPS = ("Preview frame.", "Glide frame-interpolated video output.")
    DESCRIPTION = "Glide AI Frame Interpolation for videos via VE_CLI.exe. Requires an active Visual Enhancer subscription."
    SEARCH_ALIASES = ["glide", "frame interpolation", "glide interpolation"]
    VIDEO_ONLY = True

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "mode": (["Image", "Video"], {"default": "Video", "tooltip": "Locked to Video mode (Frame Interpolation supports video only)."}),
                "model": (["Glide"], {"default": "Glide", "tooltip": "Frame interpolation model."}),
                "frame_rate_mode": (
                    ["Multiplier", "Target FPS"],
                    {"default": "Multiplier", "tooltip": "Multiply source frame rate or target a specific FPS."},
                ),
                "multiplier": (
                    MULTIPLIER_CHOICES,
                    {"default": "2x", "tooltip": "Frame rate multiplier (2x to 8x) when Frame-rate mode is Multiplier."},
                ),
                "target_fps": (
                    FPS_CHOICES,
                    {"default": "60", "tooltip": "Target Output Frame Rate when Frame-rate mode is Target FPS."},
                ),
                "scene_cut_detection": (
                    "BOOLEAN",
                    {"default": True, "tooltip": "Enable scene cut detection to prevent artifacts across cuts."},
                ),
            },
            "optional": _optional_media_inputs(),
        }

    def process(
        self,
        mode: str,
        model: str,
        frame_rate_mode: str,
        multiplier: str,
        target_fps: str,
        scene_cut_detection: bool = True,
        connection: Optional[dict[str, Any]] = None,
        image=None,
        video=None,
    ):
        mult_int = int(multiplier.lower().replace("x", "").strip())
        settings = {
            "frame_interpolation_provider": "Glide",
            "glide_frame_rate_mode": frame_rate_mode,
            "glide_multiplier": mult_int,
            "glide_target_fps": target_fps,
            "glide_scene_cut_detection": bool(scene_cut_detection),
        }
        cli_args = ["--interpolator", "glide"]
        if frame_rate_mode == "Multiplier":
            cli_args.extend(["--multiplier", str(mult_int)])
        else:
            cli_args.extend(["--fps", str(target_fps)])

        return execute_ve_feature(
            feature_name="Frame Interpolation (Paid)",
            mode="Video",
            stage_id="glide",
            preset_settings=settings,
            cli_command="interpolate",
            cli_extra_args=cli_args,
            use_preset=True,
            connection=connection,
            image=image,
            video=video,
            video_only=True,
        )


# Ordered dictionary: Connection first, Free processing nodes next, Paid processing nodes at the bottom.
NODE_CLASS_MAPPINGS = {
    "VE_Connection": VE_Connection,
    # Free Features
    "VE_DLSSNeuralRendering": VE_DLSSNeuralRendering,
    "VE_Scaling": VE_Scaling,
    "VE_DLSSSuperResolution": VE_DLSSSuperResolution,
    "VE_DLSSRayReconstruction": VE_DLSSRayReconstruction,
    "VE_RTXVideoSuperResolution": VE_RTXVideoSuperResolution,
    "VE_RTXVideoHDR": VE_RTXVideoHDR,
    "VE_DLSSFrameGeneration": VE_DLSSFrameGeneration,
    "VE_FSRFrameGeneration": VE_FSRFrameGeneration,
    "VE_VideoSuperResolution": VE_VideoSuperResolution,
    "VE_UpscaleLightweight": VE_UpscaleLightweight,
    "VE_VideoFrameGeneration": VE_VideoFrameGeneration,
    "VE_Coloring": VE_Coloring,
    "VE_Sharpening": VE_Sharpening,
    "VE_Grain": VE_Grain,
    "VE_DenoisingStandard": VE_DenoisingStandard,
    "VE_DeblurringStandard": VE_DeblurringStandard,
    "VE_DebandingStandard": VE_DebandingStandard,
    "VE_DeflickeringStandard": VE_DeflickeringStandard,
    "VE_UpscaleStandard": VE_UpscaleStandard,
    "VE_ReShade": VE_ReShade,
    "VE_Relight": VE_Relight,
    "VE_GLSLShaders": VE_GLSLShaders,
    # Paid Features (Subscription - moved to bottom)
    "VE_DenoisingPaid": VE_DenoisingPaid,
    "VE_DeblurringPaid": VE_DeblurringPaid,
    "VE_UpscalePaid": VE_UpscalePaid,
    "VE_FrameInterpolationPaid": VE_FrameInterpolationPaid,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "VE_Connection": "Connection",
    # Free Features
    "VE_DLSSNeuralRendering": "DLSS Neural Rendering",
    "VE_Scaling": "Scaling",
    "VE_DLSSSuperResolution": "DLSS Super Resolution",
    "VE_DLSSRayReconstruction": "DLSS Ray Reconstruction",
    "VE_RTXVideoSuperResolution": "RTX Video Super Resolution",
    "VE_RTXVideoHDR": "RTX Video HDR",
    "VE_DLSSFrameGeneration": "DLSS Frame Generation",
    "VE_FSRFrameGeneration": "FSR Frame Generation",
    "VE_VideoSuperResolution": "Video Super Resolution",
    "VE_UpscaleLightweight": "Upscale (Lightweight)",
    "VE_VideoFrameGeneration": "Video Frame Generation",
    "VE_Coloring": "Coloring",
    "VE_Sharpening": "Sharpening",
    "VE_Grain": "Grain",
    "VE_DenoisingStandard": "Denoising (Standard)",
    "VE_DeblurringStandard": "Deblurring (Standard)",
    "VE_DebandingStandard": "Debanding (Standard)",
    "VE_DeflickeringStandard": "Deflickering (Standard)",
    "VE_UpscaleStandard": "Upscale (Standard)",
    "VE_ReShade": "ReShade",
    "VE_Relight": "Relight",
    "VE_GLSLShaders": "GLSL Shaders",
    # Paid Features (Subscription - moved to bottom)
    "VE_DenoisingPaid": "Denoising (Paid)",
    "VE_DeblurringPaid": "Deblurring (Paid)",
    "VE_UpscalePaid": "Upscale (Paid)",
    "VE_FrameInterpolationPaid": "Frame Interpolation (Paid)",
}

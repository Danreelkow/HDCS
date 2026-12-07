"""H3 shim v5: NestedTensor -> dense + per-channel denorm for the LBH123 upscaler.
LBH trains on NORMALIZED H3 latents ((x - latents_mean) / latents_std, per the fp16 VAE
checkpoint). Comfy latents are the raw space, so this shim emits normalized samples and
the companion renorm node converts back before decode."""
import torch

MEAN = [0.858, -0.96, 1.066, -0.509, -0.273, -1.367, -0.255, -0.269, -0.538, -0.046,
        0.666, 0.197, -0.546, -0.404, -0.237, 0.259, -0.301, 0.211, -1.121, 0.358,
        -0.042, 0.26, 0.229, 0.706]
STD = [1.223, 1.276, 1.684, 1.755, 1.563, 2.193, 0.965, 1.057, 0.842, 0.773,
       1.896, 0.947, 0.8, 0.45, 0.72, 0.694, 2.961, 2.77, 3.049, 2.109,
       3.275, 3.162, 2.281, 2.613]

class H3NestedToDense:
    """NestedTensor -> dense, per-channel denormalized (mode='denorm') or raw ('raw')."""
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"latent": ("LATENT",),
                             "mode": (["denorm", "raw"],)}}
    RETURN_TYPES = ("LATENT",)
    FUNCTION = "run"
    CATEGORY = "h3"

    def run(self, latent, mode="denorm"):
        s = latent["samples"]
        tensors = getattr(s, "tensors", None)
        dense = tensors[0] if tensors is not None else s
        if not isinstance(dense, torch.Tensor):
            raise ValueError(f"H3NestedToDense: unexpected samples type {type(s)!r}")
        if mode == "denorm":
            mean = torch.tensor(MEAN, dtype=dense.dtype, device=dense.device).view(1, -1, 1, 1, 1)
            std = torch.tensor(STD, dtype=dense.dtype, device=dense.device).view(1, -1, 1, 1, 1)
            dense = (dense - mean) / std
        return ({"samples": dense},)

class H3DenseRenorm:
    """Dense latent back to comfy raw space: x*std + mean (before VAE decode)."""
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"latent": ("LATENT",)}}
    RETURN_TYPES = ("LATENT",)
    FUNCTION = "run"
    CATEGORY = "h3"

    def run(self, latent):
        s = latent["samples"]
        mean = torch.tensor(MEAN, dtype=s.dtype, device=s.device).view(1, -1, 1, 1, 1)
        std = torch.tensor(STD, dtype=s.dtype, device=s.device).view(1, -1, 1, 1, 1)
        return ({"samples": s * std + mean},)

NODE_CLASS_MAPPINGS = {"H3NestedToDense": H3NestedToDense, "H3DenseRenorm": H3DenseRenorm}
NODE_DISPLAY_NAME_MAPPINGS = {"H3NestedToDense": "H3 Nested->Dense Shim", "H3DenseRenorm": "H3 Denorm->Raw"}

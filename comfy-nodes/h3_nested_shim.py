"""H3 NestedTensor -> dense shim for plain-tensor latent ops (LBH123 upscaler).
Dense -> passthrough. If input is nested, convert via to_padded_tensor(0.0)."""
import torch

class H3NestedToDense:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {"latent": ("LATENT",)}}
    RETURN_TYPES = ("LATENT",)
    FUNCTION = "run"
    CATEGORY = "h3"

    def run(self, latent):
        s = latent["samples"]
        if isinstance(s, torch.nested.nested_tensor.NestedTensor) or (hasattr(s, "to_padded_tensor") and not isinstance(s, torch.Tensor)):
            try:
                s = s.to_padded_tensor(0.0)
            except Exception:
                s = torch.nested.to_padded_tensor(s, 0.0)
        return ({"samples": s},)

NODE_CLASS_MAPPINGS = {"H3NestedToDense": H3NestedToDense}
NODE_DISPLAY_NAME_MAPPINGS = {"H3NestedToDense": "H3 Nested->Dense Shim"}

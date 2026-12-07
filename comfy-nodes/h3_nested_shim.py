"""H3 NestedTensor -> dense shim v4. The H3 latent's samples is a
comfy.nested_tensor.NestedTensor whose .tensors is a list of stream tensors
(video first). Return the video stream as a plain tensor."""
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
        tensors = getattr(s, "tensors", None)
        if tensors is not None:
            dense = tensors[0] if len(tensors) > 1 else tensors[0]
            return ({"samples": dense},)
        if isinstance(s, torch.Tensor):
            return ({"samples": s},)
        raise ValueError(f"H3NestedToDense: unexpected samples type {type(s)!r}")

NODE_CLASS_MAPPINGS = {"H3NestedToDense": H3NestedToDense}
NODE_DISPLAY_NAME_MAPPINGS = {"H3NestedToDense": "H3 Nested->Dense Shim"}

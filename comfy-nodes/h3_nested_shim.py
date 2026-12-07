"""H3 NestedTensor -> dense shim. Duck-type check: anything with to_padded_tensor that
isn't a plain Tensor gets converted; plain tensors pass through."""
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
        if isinstance(s, torch.Tensor):
            dense = s
        elif hasattr(s, "to_padded_tensor"):
            dense = s.to_padded_tensor(0.0)
        elif hasattr(s, "to_dense"):
            dense = s.to_dense()
        else:
            dense = torch.nested.to_padded_tensor(torch.nested.nested_tensor(list(s)), 0.0) \
                if not isinstance(s, torch.Tensor) else s
        return ({"samples": dense},)

NODE_CLASS_MAPPINGS = {"H3NestedToDense": H3NestedToDense}
NODE_DISPLAY_NAME_MAPPINGS = {"H3NestedToDense": "H3 Nested->Dense Shim"}

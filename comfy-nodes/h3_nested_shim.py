"""H3 latent -> dense shim v3. Detects nested/sparse payloads duck-typed, returns dense
torch.Tensor inside the LATENT dict. On unknown payloads, raises with the type repr so
the error surfaces in ComfyUI history."""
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
        if isinstance(s, torch.Tensor) and not s.is_nested:
            return ({"samples": s},)
        # try the common conversions in order
        for name in ("to_padded_tensor", "to_dense"):
            fn = getattr(s, name, None)
            if callable(fn):
                try:
                    return ({"samples": fn(0.0) if name == "to_padded_tensor" else fn()},)
                except TypeError:
                    try:
                        return ({"samples": fn()},)
                    except Exception:
                        pass
        # torch.top-level fallbacks
        try:
            return ({"samples": torch.nested.to_padded_tensor(s, 0.0)},)
        except Exception:
            pass
        try:
            import torch.nested as _tn
            return ({"samples": _tn.to_padded_tensor(s, 0.0)},)
        except Exception:
            pass
        # sparse tensor?
        try:
            if s.is_sparse:
                return ({"samples": s.to_dense()},)
        except Exception:
            pass
        # debug: surface the real payload type
        inner = getattr(s, "_values", None) or getattr(s, "tensors", None) or getattr(s, "_payload", None)
        raise ValueError(
            f"H3NestedToDense: cannot convert samples: type={type(s)!r} "
            f"attrs={[a for a in dir(s) if 'pad' in a.lower() or 'dense' in a.lower() or 'tensor' in a.lower()][:12]} "
            f"inner={type(inner)!r}"
        )

NODE_CLASS_MAPPINGS = {"H3NestedToDense": H3NestedToDense}
NODE_DISPLAY_NAME_MAPPINGS = {"H3NestedToDense": "H3 Nested->Dense Shim"}

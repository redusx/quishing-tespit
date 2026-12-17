"""Usage: python -I safe_load_np_pickle.py IMAGES.pickle LABELS.pickle OUT_DIR — loads numpy-only pickles with a whitelist, writes raw uint8 + .npy."""
import pickle, sys
import numpy as np
ALLOWED = {("numpy.core.multiarray", "_reconstruct"), ("numpy", "ndarray"), ("numpy", "dtype")}
class Safe(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) in ALLOWED:
            mod = {"numpy.core.multiarray": np.core.multiarray, "numpy": np}[module]
            return getattr(mod, name)
        raise pickle.UnpicklingError(f"yasak: {module}.{name}")
imgs = Safe(open(sys.argv[1], "rb")).load()
labels = Safe(open(sys.argv[2], "rb")).load()
print(type(imgs), imgs.shape, imgs.dtype, "değerler", np.unique(imgs)[:5], "| etiket", labels.shape, np.unique(labels, return_counts=True))
a = imgs.astype(np.float64)
a = (a > (a.max() + a.min()) / 2).astype(np.uint8)  # 1 = açık
print("köşe pikseli (finder dış çerçeve, koyu beklenir):", a[0, 0, 0])
a.tofile(sys.argv[3] + "/qr.u8")
np.save(sys.argv[3] + "/labels.npy", np.asarray(labels).astype(np.int64), allow_pickle=False)

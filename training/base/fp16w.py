"""ONNX: og'irliklarni fp16 da saqlash, hisoblash fp32 (Cast tugunlari) — hajm ~2x kichik, sifat deyarli o'zgarmaydi."""
import sys, onnx, numpy as np
from onnx import numpy_helper, helper, TensorProto
src, dst = sys.argv[1], sys.argv[2]
m = onnx.load(src); g = m.graph; new_init = []; casts = []
for t in list(g.initializer):
    if t.data_type == TensorProto.FLOAT and np.prod(t.dims) >= 1024:
        a = numpy_helper.to_array(t).astype(np.float16); n16 = t.name + '__fp16'
        new_init.append(numpy_helper.from_array(a, n16))
        casts.append(helper.make_node('Cast', [n16], [t.name], to=TensorProto.FLOAT, name=t.name + '__cast'))
        g.initializer.remove(t)
g.initializer.extend(new_init)
nodes = casts + list(g.node); del g.node[:]; g.node.extend(nodes)
onnx.save(m, dst); import os; print(dst, round(os.path.getsize(dst) / 1e6, 1), 'MB,', len(casts), 'tensor')

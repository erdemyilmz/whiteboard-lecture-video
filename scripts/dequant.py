import os, sys, onnx, numpy as np
SRC, DST = sys.argv[1], sys.argv[2]  # model_q8.onnx -> model_deq.onnx
from onnx import numpy_helper, helper

m = onnx.load(SRC)
g = m.graph
inits = {i.name: i for i in g.initializer}
producer = {o: n for n in g.node for o in n.output}


def arr(name):
    if name in inits:
        return numpy_helper.to_array(inits[name])
    n = producer.get(name)
    if n is not None and n.op_type == "Constant":
        return numpy_helper.to_array(n.attribute[0].t)
    raise KeyError(name)


def add_init(name, a):
    t = numpy_helper.from_array(a.astype(np.float32), name)
    g.initializer.append(t)
    return name


new_nodes = []
stats = {"mm": 0, "conv": 0, "lstm": 0}
dq_needed = {}
for n in g.node:
    if n.op_type in ("MatMulInteger", "ConvInteger"):
        A, B = n.input[0], n.input[1]
        bzp = n.input[3] if len(n.input) > 3 and n.input[3] else None
        D = producer[A]
        assert D.op_type == "DynamicQuantizeLinear", D.op_type
        X, scale = D.input[0], D.output[1]
        xs = A + "_fdiv"
        if xs not in dq_needed:
            dq_needed[xs] = helper.make_node("Div", [X, scale], [xs], name=xs + "_node")
            new_nodes.append(dq_needed[xs])
        Bq = arr(B).astype(np.float32)
        if bzp:
            z = arr(bzp).astype(np.float32)
            if n.op_type == "ConvInteger" and z.ndim == 1 and z.size > 1:
                z = z.reshape(-1, *([1] * (Bq.ndim - 1)))
            Bq = Bq - z
        bf = add_init(B + "_f32", Bq)
        if n.op_type == "MatMulInteger":
            new_nodes.append(helper.make_node("MatMul", [xs, bf], list(n.output), name=n.name + "_f"))
            stats["mm"] += 1
        else:
            nn = helper.make_node("Conv", [xs, bf], list(n.output), name=n.name + "_f")
            nn.attribute.extend(n.attribute)
            new_nodes.append(nn)
            stats["conv"] += 1
    elif n.op_type == "DynamicQuantizeLSTM":
        ins = list(n.input) + [""] * (12 - len(n.input))
        X, W, R, Bb, sl, h0, c0, P, Ws, Wz, Rs, Rz = ins
        Wq = arr(W).astype(np.float32); Rq = arr(R).astype(np.float32)
        ws = arr(Ws).astype(np.float32); wz = arr(Wz).astype(np.float32)
        rs = arr(Rs).astype(np.float32); rz = arr(Rz).astype(np.float32)
        def deq(q, s, z):
            nd = q.shape[0]
            s = s.reshape(nd, 1, -1) if s.size > nd else s.reshape(nd, 1, 1)
            z = z.reshape(nd, 1, -1) if z.size > nd else z.reshape(nd, 1, 1)
            return ((q - z) * s).transpose(0, 2, 1)
        wf = add_init(W + "_f32", deq(Wq, ws, wz))
        rf = add_init(R + "_f32", deq(Rq, rs, rz))
        nn = helper.make_node("LSTM", [X, wf, rf, Bb, sl, h0, c0, P][: max(i for i, v in enumerate([X, wf, rf, Bb, sl, h0, c0, P]) if v) + 1], list(n.output), name=n.name + "_f")
        nn.attribute.extend([a for a in n.attribute])
        new_nodes.append(nn)
        stats["lstm"] += 1
    else:
        new_nodes.append(n)

del g.node[:]
g.node.extend(new_nodes)
replaced_out = {o for n in g.node if n.name.endswith("_f") and n.op_type in ("MatMul", "Conv") for o in n.output}
inits2 = {i.name: i for i in g.initializer}
fixed = 0
for n in g.node:
    if n.op_type == "Add" and any(i in replaced_out for i in n.input):
        for k, i in enumerate(n.input):
            if i in inits2 and inits2[i].data_type == onnx.TensorProto.INT32:
                a = numpy_helper.to_array(inits2[i]).astype(np.float32)
                nm = i + "_asf"
                if nm not in inits2:
                    g.initializer.append(numpy_helper.from_array(a, nm)); inits2[nm] = g.initializer[-1]
                n.input[k] = nm; fixed += 1
            elif i not in replaced_out and i not in inits2:
                pm = {o: nn for nn in g.node for o in nn.output}
                p = pm.get(i)
                c = pm.get(p.input[0]) if p is not None and p.op_type == "Reshape" else None
                if c is not None and c.op_type == "Cast":
                    for at in c.attribute:
                        if at.name == "to" and at.i == onnx.TensorProto.INT32:
                            at.i = onnx.TensorProto.FLOAT; fixed += 1
                    continue
                if p is not None and p.op_type in ("Reshape", "Unsqueeze") and p.input[0] in inits2 and inits2[p.input[0]].data_type == onnx.TensorProto.INT32:
                    src = p.input[0]
                    a = numpy_helper.to_array(inits2[src]).astype(np.float32)
                    nm = src + "_asf"
                    if nm not in inits2:
                        g.initializer.append(numpy_helper.from_array(a, nm)); inits2[nm] = g.initializer[-1]
                    p.input[0] = nm; fixed += 1
                else:
                    print("WARN add with non-init other input", n.name, i, p.op_type if p else None)
print("fixed int32 bias adds", fixed)
# drop now-unused nodes/initializers lazily: remove value_info typing that may be stale
del g.value_info[:]
# remove int weight initializers no longer referenced
used = {i for n in g.node for i in n.input}
keep = [i for i in g.initializer if i.name in used]
del g.initializer[:]
g.initializer.extend(keep)
# drop DynamicQuantizeLinear nodes whose outputs are unused
used = {i for n in g.node for i in n.input} | {o.name for o in g.output}
final = [n for n in g.node if not (n.op_type == "DynamicQuantizeLinear" and not any(o in used for o in n.output))]
del g.node[:]
g.node.extend(final)
print(stats)
onnx.save(m, DST)

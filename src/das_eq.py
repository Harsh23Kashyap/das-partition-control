"""Hierarchical equality task, a 3-layer ReLU MLP, and interchange interventions at a hidden layer.

Reimplements the setup of arXiv 2303.02536v4 (Sections 4.1, 4.2, A.1, A.3, A.4) and the rotation
intervention of pyvene's RotatedSpaceIntervention (github.com/stanfordnlp/pyvene, Apache-2.0,
commit 9e333904dcf9e597ca76170010d17f4d4580de8d) in plain PyTorch.
"""
import itertools

import torch
from torch import nn

DIM = 4
WIDTH = 4 * DIM

# Index of the vector (A, B, C, D) placed at w, x, y, z.
PATTERNS = {
    "ABCD": (0, 1, 2, 3),
    "AABB": (0, 0, 1, 1),
    "AACD": (0, 0, 2, 3),
    "ABCC": (0, 1, 2, 2),
    "AACC": (0, 0, 2, 2),
}
BASE_PATTERNS = ("ABCD", "AABB", "AACD", "ABCC")
# Source patterns that fix one variable to a value, as in the notebook's input_sampler.
SOURCE_PATTERNS = {
    ("WX", True): ("AACD", "AACC"),
    ("WX", False): ("ABCD", "ABCC"),
    ("YZ", True): ("ABCC", "AACC"),
    ("YZ", False): ("ABCD", "AACD"),
}


def _draw(n, choices, g):
    vecs = torch.round((torch.rand(n, 4, DIM, generator=g) * 2 - 1) * 100) / 100
    table = torch.tensor([PATTERNS[c] for c in choices])
    idx = table[torch.randint(len(choices), (n,), generator=g)]
    return vecs.gather(1, idx[..., None].expand(-1, -1, DIM)).reshape(n, WIDTH)


def eq_wx(x):
    return (x[:, :DIM] == x[:, DIM:2 * DIM]).all(1)


def eq_yz(x):
    return (x[:, 2 * DIM:3 * DIM] == x[:, 3 * DIM:]).all(1)


def factual(n, seed):
    g = torch.Generator().manual_seed(seed)
    x = _draw(n, BASE_PATTERNS, g)
    return x, (eq_wx(x) == eq_yz(x)).long()


def _sources(var, values, g):
    out = torch.empty(len(values), WIDTH)
    for value in (True, False):
        rows = (values == value).nonzero().flatten()
        out[rows] = _draw(len(rows), SOURCE_PATTERNS[(var, value)], g)
    return out


def counterfactual(n, seed):
    """Intervention type 0 sets V1 from src_wx, 1 sets V2 from src_yz, 2 sets both; each has probability 1/3."""
    g = torch.Generator().manual_seed(seed)
    base = _draw(n, BASE_PATTERNS, g)
    itype = torch.randint(3, (n,), generator=g)
    src_wx = _sources("WX", torch.randint(2, (n,), generator=g).bool(), g)
    src_yz = _sources("YZ", torch.randint(2, (n,), generator=g).bool(), g)
    use_wx, use_yz = itype != 1, itype != 0
    v1 = torch.where(use_wx, eq_wx(src_wx), eq_wx(base))
    v2 = torch.where(use_yz, eq_yz(src_yz), eq_yz(base))
    return {"base": base, "src_wx": src_wx, "src_yz": src_yz, "itype": itype, "label": (v1 == v2).long()}


class MLP(nn.Module):
    def __init__(self, n_layers=3):
        super().__init__()
        self.layers = nn.ModuleList([nn.Linear(WIDTH, WIDTH) for _ in range(n_layers)])
        self.head = nn.Linear(WIDTH, 2)

    def hidden(self, x, layer=1):
        for lin in self.layers[:layer]:
            x = torch.relu(lin(x))
        return x

    def from_hidden(self, h, layer=1):
        for lin in self.layers[layer:]:
            h = torch.relu(lin(h))
        return self.head(h)

    def forward(self, x):
        return self.from_hidden(self.hidden(x, 0), 0)


def train_mlp(seed, n, epochs, batch, lr, data_seed):
    torch.manual_seed(seed)
    model = MLP()
    x, y = factual(n, data_seed)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    g = torch.Generator().manual_seed(seed)
    loss_fn = nn.CrossEntropyLoss()
    for _ in range(epochs):
        perm = torch.randperm(n, generator=g)
        for i in range(0, n, batch):
            idx = perm[i:i + batch]
            loss = loss_fn(model(x[idx]), y[idx])
            opt.zero_grad()
            loss.backward()
            opt.step()
    model.eval()
    for p in model.parameters():
        p.requires_grad_(False)
    return model


def accuracy(model, x, y):
    with torch.no_grad():
        return (model(x).argmax(-1) == y).float().mean().item()


def hidden_triplet(model, data, layer=1):
    with torch.no_grad():
        return tuple(model.hidden(data[k], layer) for k in ("base", "src_wx", "src_yz"))


def _use(itype):
    return (itype != 1).float()[:, None], (itype != 0).float()[:, None]


def rotated_logits(model, hb, h1, h2, itype, weight, k, layer=1):
    """Swap rotated dims [0, k) from src_wx and [k, 2k) from src_yz, then rotate back (x @ W, then @ W.T)."""
    dims = torch.arange(weight.shape[1])
    m1, m2 = (dims < k).float(), ((dims >= k) & (dims < 2 * k)).float()
    u1, u2 = _use(itype)
    a, b = u1 * m1, u2 * m2
    r = (hb @ weight) * (1 - a - b) + (h1 @ weight) * a + (h2 @ weight) * b
    return model.from_hidden(r @ weight.T, layer)


def neuron_logits(model, hb, h1, h2, itype, mask1, mask2, layer=1):
    """Localist interchange for P neuron alignments at once: masks are (P, WIDTH), output is (P, N, 2)."""
    u1, u2 = _use(itype)
    a = mask1[:, None, :] * u1[None]
    b = mask2[:, None, :] * u2[None]
    h = hb[None] * (1 - a - b) + h1[None] * a + h2[None] * b
    return model.from_hidden(h, layer)


class RotateLayer(nn.Module):
    def __init__(self, n, generator):
        super().__init__()
        w = torch.empty(n, n)
        nn.init.orthogonal_(w, generator=generator)
        self.weight = nn.Parameter(w)


def train_das(model, data, k, seed, epochs, batch, lr, layer=1, log=None):
    g = torch.Generator().manual_seed(seed)
    rot = nn.utils.parametrizations.orthogonal(RotateLayer(WIDTH, g))
    opt = torch.optim.Adam(rot.parameters(), lr=lr)
    hb, h1, h2 = hidden_triplet(model, data, layer)
    itype, label = data["itype"], data["label"]
    loss_fn = nn.CrossEntropyLoss()
    n = len(label)
    for epoch in range(epochs):
        perm = torch.randperm(n, generator=g)
        total, correct, count = 0.0, 0, 0
        for i in range(0, n - batch + 1, batch):
            idx = perm[i:i + batch]
            logits = rotated_logits(model, hb[idx], h1[idx], h2[idx], itype[idx], rot.weight, k, layer)
            loss = loss_fn(logits, label[idx])
            opt.zero_grad()
            loss.backward()
            opt.step()
            total += loss.item() * len(idx)
            correct += (logits.argmax(-1) == label[idx]).sum().item()
            count += len(idx)
        if log:
            log({"epoch": epoch + 1, "loss": total / count, "train_iia": correct / count})
    with torch.no_grad():
        return rot.weight.detach().clone()


def correct_rotated(model, data, weight, k, layer=1):
    hb, h1, h2 = hidden_triplet(model, data, layer)
    with torch.no_grad():
        return rotated_logits(model, hb, h1, h2, data["itype"], weight, k, layer).argmax(-1) == data["label"]


def correct_neurons(model, data, mask1, mask2, layer=1, chunk=256):
    """Per-example correctness, shape (P, N), for P neuron alignments."""
    hb, h1, h2 = hidden_triplet(model, data, layer)
    out = []
    with torch.no_grad():
        for i in range(0, len(mask1), chunk):
            logits = neuron_logits(model, hb, h1, h2, data["itype"], mask1[i:i + chunk], mask2[i:i + chunk], layer)
            out.append(logits.argmax(-1) == data["label"][None])
    return torch.cat(out)


def localist_from_rotation(weight):
    """Algorithm 1 of the paper: greedy signed permutation from the absolute values of an orthogonal matrix."""
    ra = weight.abs().clone()
    out = torch.zeros_like(weight)
    for _ in range(weight.shape[0]):
        r, c = divmod(int(torch.argmax(ra)), weight.shape[1])
        out[r, c] = torch.sign(weight[r, c])
        ra[r, :] = -1.0
        ra[:, c] = -1.0
    return out


def masks_from_sets(sets1, sets2):
    m1 = torch.zeros(len(sets1), WIDTH)
    m2 = torch.zeros(len(sets2), WIDTH)
    for i, (s1, s2) in enumerate(zip(sets1, sets2)):
        m1[i, list(s1)] = 1.0
        m2[i, list(s2)] = 1.0
    return m1, m2


def window_alignments(sizes=(1, 2, 4, 8)):
    """Brute-force baseline (Appendix A.3), read as: every pair of disjoint contiguous windows of equal size."""
    sets1, sets2 = [], []
    for s in sizes:
        for i in range(WIDTH - s + 1):
            for j in range(WIDTH - s + 1):
                if i + s <= j or j + s <= i:
                    sets1.append(range(i, i + s))
                    sets2.append(range(j, j + s))
    return sets1, sets2


def partition_alignments(k=8):
    """Every assignment of k neurons to V1 and k other neurons to V2; at k = 8 that is C(16, 8) = 12,870."""
    sets1, sets2 = [], []
    for s1 in itertools.combinations(range(WIDTH), k):
        rest = [i for i in range(WIDTH) if i not in s1]
        for s2 in itertools.combinations(rest, k):
            sets1.append(s1)
            sets2.append(s2)
    return sets1, sets2


def concentration(weight, k, block):
    """Share of the squared mass of rotated dims [block*k, (block+1)*k) on its best k neurons."""
    cols = weight[:, block * k:(block + 1) * k]
    per_neuron = (cols ** 2).sum(1)
    return (per_neuron.topk(k).values.sum() / k).item()

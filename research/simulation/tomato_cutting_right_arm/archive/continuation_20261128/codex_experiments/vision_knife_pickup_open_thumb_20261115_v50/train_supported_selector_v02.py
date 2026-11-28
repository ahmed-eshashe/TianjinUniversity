"""Training/validation only. Reserved test images and outcomes are not loaded."""
from pathlib import Path
import hashlib
import json
import time
import numpy as np
import torch
from torch.nn import functional as F
from grasp_vision_v02 import GraspVision, prepare_image, coordinates
from focused_grasp_selector_v02 import FocusedGraspSelector, focused_input

W = Path(__file__).resolve().parent
S = W.parent / 'vision_knife_pickup_generalization_20261114_v33'
OUT = W / 'learned_models/supported_selector_v02'
assert not OUT.exists()
OUT.mkdir()
torch.manual_seed(2026111507)
torch.set_num_threads(2)
torch.set_float32_matmul_precision('highest')
data_path = S / 'grasp_data_v10'
data = dict(np.load(data_path / 'labels.npz'))
meta = json.loads((data_path / 'metadata.json').read_text())
assert meta['test_images_consumed'] == 0
assert all(x['split'] in ['train', 'validation'] and x['family'] != 'novel' for x in meta['samples'])
locator_path = S / 'policies/grasp_vision_v02_expanded/best.pt'
locator_saved = torch.load(locator_path, map_location='cpu', weights_only=False)
assert locator_saved['source_hash'] == hashlib.sha256((W/'grasp_vision_v02.py').read_bytes()).hexdigest()
locator = GraspVision().cuda().eval()
locator.load_state_dict(locator_saved['state_dict'])
crops = []
with torch.no_grad():
    for i in range(0, len(meta['samples']), 8):
        rgb, z = data['rgb'][i:i+8], data['depth'][i:i+8]
        xy, _ = coordinates(locator(prepare_image(rgb, z, 'cuda'))[0])
        crops.append(focused_input(rgb, z, xy, 'cuda'))
images = torch.cat(crops)
labels = torch.tensor([{'short':0,'wide':1,'medium':2}[x['family']] for x in meta['samples']], device='cuda')
train = torch.tensor(np.flatnonzero(data['split'] == 0), device='cuda')
val = torch.tensor(np.flatnonzero(data['split'] == 1), device='cuda')
groups = [train[labels[train] == k] for k in [0, 1, 2]]
model = FocusedGraspSelector().cuda()
opt = torch.optim.AdamW(model.parameters(), lr=.0004, weight_decay=1e-4)
best = float('inf')
history = []
started = time.monotonic()
for step in range(1800):
    ids = torch.cat([g[torch.randint(len(g), (16,), device='cuda')] for g in groups])
    im = images[ids].clone()
    # Image-space jitter models small landmark errors, without using object poses.
    theta = torch.eye(2, 3, device='cuda')[None].repeat(len(ids), 1, 1)
    theta[:, 0, 0] += .015 * torch.randn(len(ids), device='cuda')
    theta[:, 1, 1] *= torch.where(torch.rand(len(ids), device='cuda') < .5, -1., 1.)
    theta[:, :, 2] = .015 * torch.randn(len(ids), 2, device='cuda')
    im = F.grid_sample(im, F.affine_grid(theta, im.shape, align_corners=False), padding_mode='border', align_corners=False)
    im[:, :3] = (im[:, :3] * (.7+.6*torch.rand(len(ids), 1, 1, 1, device='cuda')) + .015*torch.randn_like(im[:, :3])).clamp(0, 1)
    im[:, 3] += .003 * torch.randn_like(im[:, 3])
    loss = F.cross_entropy(model(im), labels[ids])
    opt.zero_grad(set_to_none=True)
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 5.)
    opt.step()
    if step % 100 == 0 or step == 1799:
        model.eval()
        with torch.no_grad():
            prob = model(images[val]).softmax(-1)
            vl = F.nll_loss(prob.clamp_min(1e-20).log(), labels[val])
        row = dict(step=step, validation_loss=float(vl), correct=int((prob.argmax(-1)==labels[val]).sum()),
                   count=len(val), minimum_confidence=float(prob.max(-1).values.min()), wall_s=time.monotonic()-started)
        history.append(row)
        print(json.dumps(row), flush=True)
        if float(vl) < best:
            best = float(vl)
            torch.save(dict(state_dict=model.state_dict(), classes=['legacy', 'wide_support', 'tripod_medium'], metrics=row,
                            source_hash=hashlib.sha256((W/'focused_grasp_selector_v02.py').read_bytes()).hexdigest(),
                            locator_checkpoint=str(locator_path), locator_sha256=hashlib.sha256(locator_path.read_bytes()).hexdigest(),
                            data=str(data_path), data_sha256=hashlib.sha256((data_path/'labels.npz').read_bytes()).hexdigest(),
                            test_images_consumed=0, actor_inputs=['head RGB-D', 'image-predicted grasp landmarks'],
                            scope='Three image-selected grasp styles; native integration validation still required'), OUT/'best.pt')
            (OUT/'validation.json').write_text(json.dumps([dict(id=meta['samples'][int(j)]['id'], expected=int(labels[j]), probabilities=p.tolist()) for j,p in zip(val,prob)], indent=2))
        model.train()
(OUT/'history.json').write_text(json.dumps(history, indent=2))
(OUT/'training_source.py').write_text(Path(__file__).read_text())

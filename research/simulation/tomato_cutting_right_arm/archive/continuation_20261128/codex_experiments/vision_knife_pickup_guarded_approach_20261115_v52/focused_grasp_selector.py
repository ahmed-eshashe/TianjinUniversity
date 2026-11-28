"""Select a verified grasp style from an image-aligned knife crop, not reset labels."""
import torch
from torch import nn
from torch.nn import functional as F
from vision_policy import image_tensor


def focused_input(rgb, depth, pixels, device='cpu'):
    im = image_tensor(rgb, depth, device)
    pts = torch.as_tensor(pixels, dtype=torch.float32, device=device)
    direction = pts[:, 1] - pts[:, 0]
    perpendicular = torch.stack([-direction[:, 1], direction[:, 0]], -1)
    center = pts.mean(1)
    v, u = torch.meshgrid(torch.linspace(-.8, .8, 96, device=device),
                          torch.linspace(-1.8, 3.3, 256, device=device), indexing='ij')
    xy = center[:, None, None] + direction[:, None, None] * u[None, :, :, None] + perpendicular[:, None, None] * v[None, :, :, None]
    grid = xy / xy.new_tensor([639., 479.]) * 2 - 1
    crop = F.grid_sample(im, grid, mode='bilinear', padding_mode='zeros', align_corners=True)
    # Remove absolute camera distance while retaining local depth and validity.
    z = crop[:, 3:4]
    valid = crop[:, 4:5] > .9
    center_z = torch.nanmedian(torch.where(valid, z, torch.nan).flatten(1), dim=1).values
    crop[:, 3:4] = torch.where(valid, (z-center_z[:, None, None, None])*30., 0.).clamp(-3., 3.)
    return crop


class FocusedGraspSelector(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(5, 16, 5, 2, 2), nn.SiLU(),
            nn.Conv2d(16, 32, 5, 2, 2), nn.SiLU(),
            nn.Conv2d(32, 48, 3, 2, 1), nn.SiLU(),
            nn.Conv2d(48, 64, 3, 2, 1), nn.SiLU(),
            nn.AdaptiveAvgPool2d((3, 8)), nn.Flatten(),
            nn.Linear(1536, 96), nn.SiLU(), nn.Linear(96, 2))

    def forward(self, x):
        return self.net(x)

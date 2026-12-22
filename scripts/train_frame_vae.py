"""Train and evaluate a compact frame-wise VAE on the MiniWorld pilot."""

from __future__ import annotations

import argparse
import csv
import json
import random
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageDraw
from torch import nn
from torch.nn import functional as F
from torch.utils.data import DataLoader, Dataset


class FrameDataset(Dataset):
    def __init__(self, root: Path, split: str):
        self.root = root
        self.paths = sorted((root / split).glob("episode_*/*.png"))
        if not self.paths:
            raise ValueError(f"No PNG frames found under {root / split}")

    def __len__(self) -> int:
        return len(self.paths)

    def __getitem__(self, index: int) -> torch.Tensor:
        with Image.open(self.paths[index]) as image:
            array = np.asarray(image.convert("RGB"), dtype=np.float32) / 255.0
        return torch.from_numpy(array).permute(2, 0, 1)


class FrameVAE(nn.Module):
    """Small spatial VAE. Each frame is encoded independently."""

    def __init__(self, latent_channels: int = 16):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Conv2d(3, 32, 4, stride=2, padding=1), nn.SiLU(),
            nn.Conv2d(32, 64, 4, stride=2, padding=1), nn.SiLU(),
            nn.Conv2d(64, 128, 4, stride=2, padding=1), nn.SiLU(),
        )
        self.to_mu = nn.Conv2d(128, latent_channels, 1)
        self.to_logvar = nn.Conv2d(128, latent_channels, 1)
        self.decoder = nn.Sequential(
            nn.ConvTranspose2d(latent_channels, 64, 4, stride=2, padding=1), nn.SiLU(),
            nn.ConvTranspose2d(64, 32, 4, stride=2, padding=1), nn.SiLU(),
            nn.ConvTranspose2d(32, 3, 4, stride=2, padding=1),
        )

    def encode(self, image: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        # Pad both 60 and 180 pixel heights for three stride-2 layers.
        features = self.encoder(F.pad(image, (0, 0, 2, 2)))
        return self.to_mu(features), self.to_logvar(features).clamp(-12, 8)

    def decode(self, latent: torch.Tensor) -> torch.Tensor:
        # Remove the symmetric encoder padding.
        return self.decoder(latent)[..., 2:-2, :].sigmoid()

    def forward(self, image: torch.Tensor, sample: bool = True):
        mu, logvar = self.encode(image)
        if sample:
            latent = mu + torch.randn_like(mu) * torch.exp(0.5 * logvar)
        else:
            latent = mu
        return self.decode(latent), mu, logvar


def vae_loss(reconstruction, target, mu, logvar, beta: float):
    reconstruction_loss = F.l1_loss(reconstruction, target)
    kl = -0.5 * (1 + logvar - mu.square() - logvar.exp()).sum(dim=(1, 2, 3)).mean()
    return reconstruction_loss + beta * kl, reconstruction_loss, kl


def ssim_batch(x: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    window = 7
    mean_x = F.avg_pool2d(x, window, stride=1, padding=window // 2, count_include_pad=False)
    mean_y = F.avg_pool2d(y, window, stride=1, padding=window // 2, count_include_pad=False)
    var_x = F.avg_pool2d(x * x, window, 1, window // 2, count_include_pad=False) - mean_x.square()
    var_y = F.avg_pool2d(y * y, window, 1, window // 2, count_include_pad=False) - mean_y.square()
    cov = F.avg_pool2d(x * y, window, 1, window // 2, count_include_pad=False) - mean_x * mean_y
    c1, c2 = 0.01**2, 0.03**2
    score = ((2 * mean_x * mean_y + c1) * (2 * cov + c2)) / (
        (mean_x.square() + mean_y.square() + c1) * (var_x + var_y + c2)
    )
    return score.mean(dim=(1, 2, 3))


def evaluate(model, loader, device):
    model.eval()
    mse_values, l1_values, ssim_values = [], [], []
    with torch.no_grad():
        for images in loader:
            images = images.to(device)
            recon, _, _ = model(images, sample=False)
            mse = (recon - images).square().mean(dim=(1, 2, 3))
            mse_values.extend(mse.cpu().tolist())
            l1_values.extend((recon - images).abs().mean(dim=(1, 2, 3)).cpu().tolist())
            ssim_values.extend(ssim_batch(images, recon).cpu().tolist())
    mse_mean = float(np.mean(mse_values))
    return {
        "frames": len(mse_values),
        "mse": mse_mean,
        "psnr_db": float(-10 * np.log10(max(mse_mean, 1e-12))),
        "mae": float(np.mean(l1_values)),
        "ssim": float(np.mean(ssim_values)),
    }


def temporal_delta_mae(model, root: Path, split: str, device) -> dict:
    model.eval()
    errors = []
    with torch.no_grad():
        for episode in sorted((root / split).glob("episode_*")):
            paths = sorted(episode.glob("frame_*.png"))
            for first, second in zip(paths, paths[1:]):
                frames = []
                for path in (first, second):
                    with Image.open(path) as image:
                        arr = np.asarray(image.convert("RGB"), dtype=np.float32) / 255.0
                    frames.append(torch.from_numpy(arr).permute(2, 0, 1))
                pair = torch.stack(frames).to(device)
                recon, _, _ = model(pair, sample=False)
                original_delta = pair[1] - pair[0]
                recon_delta = recon[1] - recon[0]
                errors.append((original_delta - recon_delta).abs().mean().item())
    return {"adjacent_pairs": len(errors), "delta_mae": float(np.mean(errors)) if errors else None}


def save_preview(model, dataset: FrameDataset, output: Path, device, count: int = 8):
    model.eval()
    paths = dataset.paths[:count]
    height, width = dataset[0].shape[-2:]
    tile_w, tile_h = round(width * 180 / height) + 20, 220
    canvas = Image.new("RGB", (tile_w * 2, tile_h * len(paths)), (242, 242, 242))
    draw = ImageDraw.Draw(canvas)
    with torch.no_grad():
        for index, path in enumerate(paths):
            with Image.open(path) as image:
                original = image.convert("RGB")
            array = np.asarray(original, dtype=np.float32) / 255.0
            tensor = torch.from_numpy(array).permute(2, 0, 1).unsqueeze(0).to(device)
            recon, _, _ = model(tensor, sample=False)
            recon_array = (recon.squeeze(0).cpu().permute(1, 2, 0).numpy() * 255).clip(0, 255).astype(np.uint8)
            decoded = Image.fromarray(recon_array)
            y = index * tile_h + 26
            canvas.paste(original.resize((tile_w - 20, 180)), (10, y))
            canvas.paste(decoded.resize((tile_w - 20, 180)), (tile_w + 10, y))
            draw.text((10, y - 20), f"Original {path.parent.name}/{path.name}", fill=(10, 10, 10))
            draw.text((tile_w + 10, y - 20), "VAE reconstruction", fill=(10, 10, 10))
    canvas.save(output)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path("dataset_pilot"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/vae_baseline"))
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--patience", type=int, default=5)
    args = parser.parse_args()

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        device = torch.device("cuda")
    elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        device = torch.device("mps")
    else:
        device = torch.device("cpu")

    train_data = FrameDataset(args.dataset, "train")
    validation_data = FrameDataset(args.dataset, "validation")
    test_data = FrameDataset(args.dataset, "test")
    input_shape = list(train_data[0].shape)
    _, height, width = input_shape
    if (width, height) not in ((80, 60), (320, 180)):
        parser.error("Use 80x60 MiniWorld frames or the 320x180 Blender training copies.")
    latent_shape = [16, (height + 4) // 8, width // 8]
    generator = torch.Generator().manual_seed(args.seed)
    train_loader = DataLoader(train_data, batch_size=args.batch_size, shuffle=True, generator=generator)
    validation_loader = DataLoader(validation_data, batch_size=args.batch_size, shuffle=False)
    test_loader = DataLoader(test_data, batch_size=args.batch_size, shuffle=False)

    model = FrameVAE().to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-5)
    # A light KL penalty keeps the posterior informative on this tiny pilot.
    beta = 1e-6
    best_validation = float("inf")
    best_state = None
    best_epoch = 0
    epochs_without_improvement = 0
    history = []

    for epoch in range(1, args.epochs + 1):
        model.train()
        train_losses = []
        for images in train_loader:
            images = images.to(device)
            optimizer.zero_grad(set_to_none=True)
            reconstruction, mu, logvar = model(images, sample=True)
            loss, _, _ = vae_loss(reconstruction, images, mu, logvar, beta)
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            optimizer.step()
            train_losses.append(loss.item())

        model.eval()
        validation_losses = []
        with torch.no_grad():
            for images in validation_loader:
                images = images.to(device)
                reconstruction, mu, logvar = model(images, sample=False)
                loss, _, _ = vae_loss(reconstruction, images, mu, logvar, beta)
                validation_losses.append(loss.item())
        validation_loss = float(np.mean(validation_losses))
        history.append({"epoch": epoch, "train_loss": float(np.mean(train_losses)), "validation_loss": validation_loss})
        print(f"epoch={epoch:02d} train_loss={history[-1]['train_loss']:.5f} validation_loss={validation_loss:.5f}")

        if validation_loss < best_validation:
            best_validation = validation_loss
            best_epoch = epoch
            best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}
            epochs_without_improvement = 0
        else:
            epochs_without_improvement += 1
            if epochs_without_improvement >= args.patience:
                break

    if best_state is None:
        raise RuntimeError("Training did not produce a checkpoint")
    model.load_state_dict(best_state)
    model.to(device).eval()
    args.output.mkdir(parents=True, exist_ok=True)
    checkpoint_path = args.output / "frame_vae.pt"
    torch.save(
        {
            "model_state_dict": best_state,
            "latent_channels": 16,
            "input_shape": input_shape,
            "dataset_manifest": str(args.dataset / "manifest.json"),
            "best_epoch": best_epoch,
            "seed": args.seed,
        },
        checkpoint_path,
    )

    metrics = {
        "model": "compact frame-wise convolutional VAE",
        "temporal_modeling": False,
        "latent_shape_per_frame": latent_shape,
        "latent_scalars_per_frame": int(np.prod(latent_shape)),
        "input_scalars_per_frame": int(np.prod(input_shape)),
        "device": str(device),
        "best_epoch": best_epoch,
        "beta_kl": beta,
        "splits": {
            "train": evaluate(model, train_loader, device),
            "validation": evaluate(model, validation_loader, device),
            "test": evaluate(model, test_loader, device),
        },
        "validation_temporal_delta": temporal_delta_mae(model, args.dataset, "validation", device),
        "test_temporal_delta": temporal_delta_mae(model, args.dataset, "test", device),
        "training_history": history,
        "checkpoint": checkpoint_path.name,
        "interpretation": "Frame-wise baseline only; it does not encode temporal context or demonstrate causal video compression.",
    }
    (args.output / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    save_preview(model, test_data, args.output / "test_reconstructions.png", device)
    print(f"Saved VAE checkpoint and evaluation to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

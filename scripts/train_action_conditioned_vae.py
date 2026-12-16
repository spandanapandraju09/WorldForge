"""Train a one-step, action-conditioned video VAE on pilot transitions."""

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


def load_rgb(path: Path) -> torch.Tensor:
    with Image.open(path) as image:
        array = np.asarray(image.convert("RGB"), dtype=np.float32) / 255.0
    return torch.from_numpy(array).permute(2, 0, 1)


class TransitionDataset(Dataset):
    def __init__(self, root: Path, split: str):
        self.root = root
        with (root / "transitions.csv").open(newline="", encoding="utf-8") as stream:
            self.rows = [row for row in csv.DictReader(stream) if row["split"] == split]
        if not self.rows:
            raise ValueError(f"No transitions found for split={split!r}")

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, index):
        row = self.rows[index]
        return (
            load_rgb(self.root / row["frame_t"]),
            torch.tensor(int(row["action_id"]), dtype=torch.long),
            load_rgb(self.root / row["frame_t_plus_1"]),
        )


class ActionConditionedVAE(nn.Module):
    """Posterior sees the target; inference prior sees only current frame/action."""

    def __init__(self, action_count: int, latent_channels: int = 16):
        super().__init__()
        self.latent_channels = latent_channels
        self.frame_block1 = nn.Sequential(nn.Conv2d(3, 32, 4, stride=2, padding=1), nn.SiLU())
        self.frame_block2 = nn.Sequential(nn.Conv2d(32, 64, 4, stride=2, padding=1), nn.SiLU())
        self.frame_block3 = nn.Sequential(nn.Conv2d(64, 128, 4, stride=2, padding=1), nn.SiLU())
        self.posterior_encoder = nn.Sequential(
            nn.Conv2d(6, 32, 4, stride=2, padding=1), nn.SiLU(),
            nn.Conv2d(32, 64, 4, stride=2, padding=1), nn.SiLU(),
            nn.Conv2d(64, 128, 4, stride=2, padding=1), nn.SiLU(),
        )
        self.action_embedding = nn.Embedding(action_count, 16)
        self.prior_features = nn.Sequential(nn.Conv2d(144, 128, 1), nn.SiLU())
        self.posterior_mu = nn.Conv2d(128, latent_channels, 1)
        self.posterior_logvar = nn.Conv2d(128, latent_channels, 1)
        self.prior_mu = nn.Conv2d(128, latent_channels, 1)
        self.prior_logvar = nn.Conv2d(128, latent_channels, 1)
        self.decoder_input = nn.Sequential(nn.Conv2d(128 + latent_channels, 128, 1), nn.SiLU())
        self.up1 = nn.ConvTranspose2d(128, 64, 4, stride=2, padding=1)
        self.fuse1 = nn.Sequential(nn.Conv2d(128, 64, 3, padding=1), nn.SiLU())
        self.up2 = nn.ConvTranspose2d(64, 32, 4, stride=2, padding=1)
        self.fuse2 = nn.Sequential(nn.Conv2d(64, 32, 3, padding=1), nn.SiLU())
        self.up3 = nn.ConvTranspose2d(32, 16, 4, stride=2, padding=1)
        self.fuse3 = nn.Sequential(nn.Conv2d(19, 16, 3, padding=1), nn.SiLU())
        self.output = nn.Conv2d(16, 3, 3, padding=1)

    @staticmethod
    def _pad(image):
        return F.pad(image, (0, 0, 2, 2))

    def encode_prior(self, current, action):
        padded = self._pad(current)
        skip1 = self.frame_block1(padded)
        skip2 = self.frame_block2(skip1)
        features = self.frame_block3(skip2)
        action_map = self.action_embedding(action)[:, :, None, None].expand(-1, -1, *features.shape[-2:])
        conditioned = self.prior_features(torch.cat((features, action_map), dim=1))
        skips = (skip1, skip2, padded)
        return self.prior_mu(conditioned), self.prior_logvar(conditioned).clamp(-12, 8), features, skips

    def encode_posterior(self, current, target):
        features = self.posterior_encoder(self._pad(torch.cat((current, target), dim=1)))
        return self.posterior_mu(features), self.posterior_logvar(features).clamp(-12, 8)

    def decode(self, source_features, skips, latent):
        skip1, skip2, padded_current = skips
        decoded = self.decoder_input(torch.cat((source_features, latent), dim=1))
        decoded = self.fuse1(torch.cat((self.up1(decoded), skip2), dim=1))
        decoded = self.fuse2(torch.cat((self.up2(decoded), skip1), dim=1))
        decoded = self.fuse3(torch.cat((self.up3(decoded), padded_current), dim=1))
        return self.output(decoded)[..., 2:-2, :].sigmoid()

    def forward(self, current, action, target=None, sample=True):
        prior_mu, prior_logvar, source_features, skips = self.encode_prior(current, action)
        if target is None:
            latent_mu, latent_logvar = prior_mu, prior_logvar
        else:
            latent_mu, latent_logvar = self.encode_posterior(current, target)
        if sample:
            latent = latent_mu + torch.randn_like(latent_mu) * torch.exp(0.5 * latent_logvar)
        else:
            latent = latent_mu
        prediction = self.decode(source_features, skips, latent)
        return prediction, latent_mu, latent_logvar, prior_mu, prior_logvar


def kl_to_conditional_prior(q_mu, q_logvar, p_mu, p_logvar):
    q_var = q_logvar.exp()
    p_var = p_logvar.exp()
    elementwise = p_logvar - q_logvar + (q_var + (q_mu - p_mu).square()) / p_var - 1
    return 0.5 * elementwise.sum(dim=(1, 2, 3)).mean()


def ssim_batch(x, y):
    window = 7
    mx = F.avg_pool2d(x, window, 1, window // 2, count_include_pad=False)
    my = F.avg_pool2d(y, window, 1, window // 2, count_include_pad=False)
    vx = F.avg_pool2d(x * x, window, 1, window // 2, count_include_pad=False) - mx.square()
    vy = F.avg_pool2d(y * y, window, 1, window // 2, count_include_pad=False) - my.square()
    cov = F.avg_pool2d(x * y, window, 1, window // 2, count_include_pad=False) - mx * my
    c1, c2 = 0.01**2, 0.03**2
    score = ((2 * mx * my + c1) * (2 * cov + c2)) / ((mx.square() + my.square() + c1) * (vx + vy + c2))
    return score.mean(dim=(1, 2, 3))


def evaluate(model, loader, device):
    model.eval()
    predictions, targets, persistence = [], [], []
    with torch.no_grad():
        for current, action, target in loader:
            current, action, target = current.to(device), action.to(device), target.to(device)
            prediction, *_ = model(current, action, target=None, sample=False)
            predictions.append(prediction.cpu())
            targets.append(target.cpu())
            persistence.append(current.cpu())
    pred, target, hold = torch.cat(predictions), torch.cat(targets), torch.cat(persistence)
    mse = float((pred - target).square().mean().item())
    hold_mse = float((hold - target).square().mean().item())
    return {
        "transitions": len(target),
        "mse": mse,
        "psnr_db": float(-10 * np.log10(max(mse, 1e-12))),
        "mae": float((pred - target).abs().mean().item()),
        "ssim": float(ssim_batch(target, pred).mean().item()),
        "persistence_baseline_mse": hold_mse,
        "mse_improvement_vs_persistence_percent": float(100 * (hold_mse - mse) / max(hold_mse, 1e-12)),
    }


def save_preview(model, dataset, output, device, count=8):
    model.eval()
    chosen = [dataset[index] for index in range(min(count, len(dataset)))]
    height, width = chosen[0][0].shape[-2:]
    tile_w, tile_h = round(width * 180 / height) + 20, 220
    canvas = Image.new("RGB", (tile_w * 3, tile_h * len(chosen)), (242, 242, 242))
    draw = ImageDraw.Draw(canvas)
    with torch.no_grad():
        for i, (current, action, target) in enumerate(chosen):
            current_b = current.unsqueeze(0).to(device)
            action_b = action.unsqueeze(0).to(device)
            predicted, *_ = model(current_b, action_b, target=None, sample=False)
            imgs = [current, target, predicted[0].cpu()]
            y = i * tile_h + 26
            for col, tensor in enumerate(imgs):
                array = (tensor.permute(1, 2, 0).numpy() * 255).clip(0, 255).astype(np.uint8)
                canvas.paste(Image.fromarray(array).resize((tile_w - 20, 180)), (col * tile_w + 10, y))
            draw.text((10, y - 20), "Current frame", fill=(10, 10, 10))
            draw.text((tile_w + 10, y - 20), "Recorded next frame", fill=(10, 10, 10))
            draw.text((2 * tile_w + 10, y - 20), "VAE prediction", fill=(10, 10, 10))
    canvas.save(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path("dataset_pilot"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/temporal_vae"))
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--patience", type=int, default=7)
    args = parser.parse_args()

    random.seed(args.seed)
    np.random.seed(args.seed)
    torch.manual_seed(args.seed)
    # Small pilot images train faster without a large CPU thread pool.
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    if torch.cuda.is_available():
        device = torch.device("cuda")
    elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        device = torch.device("mps")
    else:
        device = torch.device("cpu")

    manifest = json.loads((args.dataset / "manifest.json").read_text(encoding="utf-8"))
    action_count = len(manifest["actions"])
    train = TransitionDataset(args.dataset, "train")
    validation = TransitionDataset(args.dataset, "validation")
    test = TransitionDataset(args.dataset, "test")
    input_shape = list(train[0][0].shape)
    _, height, width = input_shape
    if (width, height) not in ((80, 60), (320, 180)):
        parser.error("Use 80x60 MiniWorld frames or the 320x180 Blender training copies.")
    latent_shape = [16, (height + 4) // 8, width // 8]
    generator = torch.Generator().manual_seed(args.seed)
    train_loader = DataLoader(train, batch_size=args.batch_size, shuffle=True, generator=generator)
    validation_loader = DataLoader(validation, batch_size=args.batch_size, shuffle=False)
    test_loader = DataLoader(test, batch_size=args.batch_size, shuffle=False)

    model = ActionConditionedVAE(action_count).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-5)
    beta = 1e-6
    best_val, best_state, best_epoch, stale = float("inf"), None, 0, 0
    history = []

    for epoch in range(1, args.epochs + 1):
        model.train()
        train_losses = []
        for current, action, target in train_loader:
            current, action, target = current.to(device), action.to(device), target.to(device)
            optimizer.zero_grad(set_to_none=True)
            prediction, q_mu, q_logvar, p_mu, p_logvar = model(current, action, target, sample=True)
            reconstruction = F.l1_loss(prediction, target)
            kl = kl_to_conditional_prior(q_mu, q_logvar, p_mu, p_logvar)
            loss = reconstruction + beta * kl
            loss.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            optimizer.step()
            train_losses.append(float(loss.item()))

        model.eval()
        validation_losses = []
        with torch.no_grad():
            for current, action, target in validation_loader:
                current, action, target = current.to(device), action.to(device), target.to(device)
                prediction, q_mu, q_logvar, p_mu, p_logvar = model(current, action, target, sample=False)
                recon = F.l1_loss(prediction, target)
                validation_losses.append(float((recon + beta * kl_to_conditional_prior(q_mu, q_logvar, p_mu, p_logvar)).item()))
        val_loss = float(np.mean(validation_losses))
        history.append({"epoch": epoch, "train_loss": float(np.mean(train_losses)), "validation_loss": val_loss})
        print(f"epoch={epoch:02d} train_loss={history[-1]['train_loss']:.5f} validation_loss={val_loss:.5f}")
        if val_loss < best_val:
            best_val, best_epoch = val_loss, epoch
            best_state = {key: value.detach().cpu().clone() for key, value in model.state_dict().items()}
            stale = 0
        else:
            stale += 1
            if stale >= args.patience:
                break

    if best_state is None:
        raise RuntimeError("Training did not produce a checkpoint")
    model.load_state_dict(best_state)
    model.to(device).eval()
    args.output.mkdir(parents=True, exist_ok=True)
    checkpoint = args.output / "action_conditioned_vae.pt"
    torch.save({
        "model_state_dict": best_state,
        "latent_channels": 16,
        "action_count": action_count,
        "input_shape": input_shape,
        "best_epoch": best_epoch,
        "seed": args.seed,
        "dataset_manifest": str(args.dataset / "manifest.json"),
    }, checkpoint)
    metrics = {
        "model": "one-step action-conditioned conditional VAE",
        "prediction_target": "frame_t_plus_1 from frame_t and action_id",
        "temporal_context_frames": 1,
        "latent_shape_per_transition": latent_shape,
        "latent_scalars_per_transition": int(np.prod(latent_shape)),
        "input_scalars_per_frame": int(np.prod(input_shape)),
        "device": str(device),
        "beta_kl": beta,
        "best_epoch": best_epoch,
        "splits": {
            "train": evaluate(model, DataLoader(train, batch_size=args.batch_size, shuffle=False), device),
            "validation": evaluate(model, validation_loader, device),
            "test": evaluate(model, test_loader, device),
        },
        "training_history": history,
        "checkpoint": checkpoint.name,
        "interpretation": "Action-conditioned one-step prediction; not yet a multi-step rollout or full temporal video codec.",
    }
    (args.output / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    save_preview(model, test, args.output / "test_predictions.png", device)
    print(f"Saved action-conditioned VAE checkpoint and evaluation to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

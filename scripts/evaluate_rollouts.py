"""Measure prediction drift when the action-conditioned VAE is run autoregressively."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageDraw

from train_action_conditioned_vae import ActionConditionedVAE, load_rgb, ssim_batch


def choose_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


def load_episodes(dataset: Path, split: str) -> dict[str, list[dict[str, str]]]:
    episodes: dict[str, list[dict[str, str]]] = defaultdict(list)
    with (dataset / "transitions.csv").open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream):
            if row["split"] == split:
                episodes[row["episode_id"]].append(row)
    for rows in episodes.values():
        rows.sort(key=lambda row: int(row["step"]))
    if not episodes:
        raise ValueError(f"No transitions found for split={split!r} in {dataset}")
    return dict(episodes)


def load_model(checkpoint_path: Path, action_count: int, device: torch.device):
    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=True)
    model = ActionConditionedVAE(action_count)
    try:
        model.load_state_dict(checkpoint["model_state_dict"])
    except RuntimeError as exc:
        raise ValueError(
            "Checkpoint architecture does not match the current action-conditioned VAE. "
            "Retrain it with scripts/train_action_conditioned_vae.py, then rerun this evaluator."
        ) from exc
    return model.to(device).eval(), checkpoint


def rollout(model, rows, dataset: Path, start: int, max_horizon: int, device):
    initial = load_rgb(dataset / rows[start]["frame_t"]).to(device)
    prediction = initial.unsqueeze(0)
    predictions, targets, persistence = [], [], []
    with torch.no_grad():
        for offset in range(max_horizon):
            row = rows[start + offset]
            action = torch.tensor([int(row["action_id"])], dtype=torch.long, device=device)
            prediction, *_ = model(prediction, action, target=None, sample=False)
            target = load_rgb(dataset / row["frame_t_plus_1"]).to(device).unsqueeze(0)
            predictions.append(prediction.squeeze(0).cpu())
            targets.append(target.squeeze(0).cpu())
            persistence.append(initial.cpu())
    return predictions, targets, persistence


def summarize(predictions, targets, persistence) -> dict[str, float | int]:
    pred = torch.stack(predictions)
    target = torch.stack(targets)
    hold = torch.stack(persistence)
    mse = float((pred - target).square().mean().item())
    persistence_mse = float((hold - target).square().mean().item())
    return {
        "rollout_samples": len(target),
        "mse": mse,
        "psnr_db": float(-10 * np.log10(max(mse, 1e-12))),
        "mae": float((pred - target).abs().mean().item()),
        "ssim": float(ssim_batch(target, pred).mean().item()),
        "persistence_baseline_mse": persistence_mse,
        "mse_improvement_vs_persistence_percent": float(
            100 * (persistence_mse - mse) / max(persistence_mse, 1e-12)
        ),
    }


def save_preview(frames, output: Path, labels: list[str]) -> None:
    height, width = frames[0].shape[-2:]
    tile_w, tile_h = round(width * 172 / height) + 20, 210
    canvas = Image.new("RGB", (tile_w * len(frames), tile_h), (242, 242, 242))
    draw = ImageDraw.Draw(canvas)
    for column, (frame, label) in enumerate(zip(frames, labels)):
        image = Image.fromarray((frame.permute(1, 2, 0).numpy() * 255).clip(0, 255).astype(np.uint8))
        canvas.paste(image.resize((tile_w - 20, 172)), (column * tile_w + 10, 28))
        draw.text((column * tile_w + 10, 8), label, fill=(10, 10, 10))
    canvas.save(output)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, default=Path("dataset_pilot"))
    parser.add_argument("--checkpoint", type=Path, default=Path("artifacts/temporal_vae/action_conditioned_vae.pt"))
    parser.add_argument("--output", type=Path, default=Path("artifacts/rollout_eval"))
    parser.add_argument("--split", choices=("train", "validation", "test"), default="test")
    parser.add_argument("--horizons", type=int, nargs="+", default=[1, 3, 5, 10])
    args = parser.parse_args()
    if not args.horizons or any(horizon < 1 for horizon in args.horizons):
        parser.error("--horizons must contain positive integers")
    if not (args.dataset / "manifest.json").exists():
        parser.error(f"Dataset manifest not found: {args.dataset / 'manifest.json'}")
    if not args.checkpoint.exists():
        parser.error(f"Checkpoint not found: {args.checkpoint}")

    manifest = json.loads((args.dataset / "manifest.json").read_text(encoding="utf-8"))
    device = choose_device()
    model, checkpoint = load_model(args.checkpoint, len(manifest["actions"]), device)
    episodes = load_episodes(args.dataset, args.split)
    max_horizon = max(args.horizons)
    by_horizon = {horizon: ([], [], []) for horizon in args.horizons}
    preview_frames = preview_labels = None
    sequence_count = 0

    for episode_id, rows in episodes.items():
        for start in range(len(rows)):
            available = min(max_horizon, len(rows) - start)
            if available == 0:
                continue
            predictions, targets, persistence = rollout(model, rows, args.dataset, start, available, device)
            sequence_count += 1
            for horizon in args.horizons:
                if available >= horizon:
                    buckets = by_horizon[horizon]
                    buckets[0].append(predictions[horizon - 1])
                    buckets[1].append(targets[horizon - 1])
                    buckets[2].append(persistence[horizon - 1])
            if preview_frames is None and start == 0:
                initial = load_rgb(args.dataset / rows[start]["frame_t"])
                preview_frames = [initial, *predictions]
                preview_labels = ["Initial frame", *[f"Prediction t+{i + 1}" for i in range(len(predictions))]]
                preview_frames.insert(1, targets[0])
                preview_labels.insert(1, "Recorded t+1")
                preview_frames = preview_frames[:7]
                preview_labels = preview_labels[:7]

    metrics = {
        "model": "action-conditioned VAE autoregressive rollout",
        "split": args.split,
        "episodes": len(episodes),
        "starting_sequences": sequence_count,
        "checkpoint": str(args.checkpoint),
        "checkpoint_best_epoch": checkpoint.get("best_epoch"),
        "device": str(device),
        "horizons": {
            str(horizon): summarize(*by_horizon[horizon])
            for horizon in sorted(args.horizons)
            if by_horizon[horizon][0]
        },
        "interpretation": "Each prediction is fed back as the next current frame; longer horizons include accumulated prediction error.",
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "rollout_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    if preview_frames:
        save_preview(preview_frames, args.output / "rollout_preview.png", preview_labels)
    print(f"Saved autoregressive rollout metrics to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Collect a small, reproducible action-conditioned MiniWorld dataset."""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

try:
    import gymnasium as gym
    import miniworld  # noqa: F401  # registers MiniWorld environments
    from PIL import Image
except ImportError as exc:
    raise SystemExit(
        f"Missing dependency: {exc.name}. Install gymnasium, miniworld, and pillow "
        "in the project Python environment before collecting the pilot."
    ) from exc


ENV_ID = "MiniWorld-Hallway-v0"
ACTION_NAMES = {0: "turn_left", 1: "turn_right", 2: "move_forward"}

# Deliberately varied, deterministic patterns make pilot episodes easy to inspect.
ACTION_PATTERNS = (
    (2, 2, 0, 2, 2, 1),
    (2, 1, 2, 2, 0, 2),
    (0, 2, 2, 1, 2, 2),
    (2, 2, 1, 2, 0, 2),
)


def split_for_episode(index: int, count: int) -> str:
    """Assign whole episodes to approximately 70/15/15 splits."""
    if count < 3:
        return "train"
    test_count = max(1, round(count * 0.15))
    validation_count = max(1, round(count * 0.15))
    while test_count + validation_count >= count:
        if validation_count >= test_count:
            validation_count -= 1
        else:
            test_count -= 1
    if index >= count - test_count:
        return "test"
    if index >= count - test_count - validation_count:
        return "validation"
    return "train"


def save_rgb(observation, path: Path) -> None:
    if observation.ndim != 3 or observation.shape[-1] != 3:
        raise ValueError(f"Expected HxWx3 RGB observation; got {observation.shape}")
    if str(observation.dtype) != "uint8":
        raise ValueError(f"Expected uint8 RGB observation; got {observation.dtype}")
    Image.fromarray(observation).save(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episodes", type=int, default=12)
    parser.add_argument("--steps", type=int, default=60)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--output", type=Path, default=Path("artifacts/dataset_pilot"))
    args = parser.parse_args()
    if args.episodes < 1 or args.steps < 1:
        parser.error("--episodes and --steps must be positive")

    args.output.mkdir(parents=True, exist_ok=True)
    transitions_path = args.output / "transitions.csv"
    episode_records = []
    transition_count = 0
    split_counts = {"train": 0, "validation": 0, "test": 0}

    with transitions_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=(
                "episode_id", "episode_seed", "split", "step",
                "frame_t", "action_id", "action_name", "frame_t_plus_1",
            ),
        )
        writer.writeheader()

        for episode_index in range(args.episodes):
            episode_id = f"episode_{episode_index:04d}"
            episode_seed = args.seed + episode_index
            split = split_for_episode(episode_index, args.episodes)
            split_counts[split] += 1
            episode_dir = args.output / split / episode_id
            episode_dir.mkdir(parents=True, exist_ok=True)

            env = gym.make(ENV_ID)
            try:
                observation, _info = env.reset(seed=episode_seed)
                env.action_space.seed(episode_seed)
                current_path = episode_dir / "frame_000000.png"
                save_rgb(observation, current_path)
                pattern = ACTION_PATTERNS[episode_index % len(ACTION_PATTERNS)]
                frame_shape = list(observation.shape)
                episode_steps = 0

                for step in range(args.steps):
                    action = pattern[step % len(pattern)]
                    next_observation, _reward, terminated, truncated, _info = env.step(action)
                    next_path = episode_dir / f"frame_{step + 1:06d}.png"
                    save_rgb(next_observation, next_path)
                    writer.writerow(
                        {
                            "episode_id": episode_id,
                            "episode_seed": episode_seed,
                            "split": split,
                            "step": step,
                            "frame_t": current_path.relative_to(args.output).as_posix(),
                            "action_id": action,
                            "action_name": ACTION_NAMES[action],
                            "frame_t_plus_1": next_path.relative_to(args.output).as_posix(),
                        }
                    )
                    transition_count += 1
                    episode_steps += 1
                    observation = next_observation
                    current_path = next_path
                    if terminated or truncated:
                        break
            finally:
                env.close()

            episode_records.append(
                {
                    "episode_id": episode_id,
                    "seed": episode_seed,
                    "split": split,
                    "steps_recorded": episode_steps,
                    "frame_shape": frame_shape,
                    "action_pattern": [ACTION_NAMES[a] for a in pattern],
                    "frames_directory": episode_dir.relative_to(args.output).as_posix(),
                }
            )
            print(f"Collected {episode_id}: seed={episode_seed}, split={split}")

    manifest = {
        "environment": ENV_ID,
        "observation": {"format": "PNG", "color": "RGB", "dtype": "uint8"},
        "transition_definition": "action_t maps frame_t to frame_t_plus_1",
        "actions": {str(key): value for key, value in ACTION_NAMES.items()},
        "episodes_requested": args.episodes,
        "episode_split_counts": split_counts,
        "transitions_recorded": transition_count,
        "episodes": episode_records,
        "transitions_file": "transitions.csv",
    }
    (args.output / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Pilot dataset saved to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

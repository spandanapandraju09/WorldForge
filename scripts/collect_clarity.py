"""Capture native RGB sequences and matching compact frames for the pilot VAE."""
import argparse
import csv
import json
import random
from pathlib import Path

import numpy as np
from PIL import Image
from collect_pilot import ACTION_NAMES, gym, split_for_episode

SCENES = ("Hallway", "FourRooms", "RoomObjects")


def capture(root, scene, index, split, seed, steps, writer):
    env_id = f"MiniWorld-{scene}-v0"
    episode = f"episode_{index:04d}"
    folder = Path(split) / episode
    for base in (root, root / "native"):
        (base / folder).mkdir(parents=True)
    rng = random.Random(seed)

    def save(frame, step):
        path = folder / f"frame_{step:06d}.png"
        image = Image.fromarray(frame)
        image.save(root / "native" / path, compress_level=2)
        image.resize((80, 60), Image.Resampling.LANCZOS).save(root / path)
        return path.as_posix()

    env = gym.make(env_id, obs_width=1920, obs_height=1440, domain_rand=False)
    try:
        current, _ = env.reset(seed=seed)
        current = current.copy()
        path = save(current, 0)
        pending = []
        unchanged = 0
        for step in range(steps):
            if not pending:
                pending = [2] * rng.randint(2, 6) + [rng.randrange(2)] * rng.randint(1, 3)
            action = pending.pop(0)
            nxt, _, done, truncated, _ = env.step(action)
            next_path = save(nxt, step + 1)
            static = np.array_equal(current, nxt)
            if static:
                unchanged += 1
                pending = [rng.randrange(2)] * 5
            writer.writerow([episode, seed, split, step, path, action, ACTION_NAMES[action],
                             next_path, env_id, int(static)])
            current, path = nxt.copy(), next_path
            if done or truncated:
                break
    finally:
        env.close()
    return dict(episode_id=episode, seed=seed, split=split, environment=env_id,
                steps_recorded=step + 1, unchanged_native=unchanged,
                frames_directory=folder.as_posix(), frame_shape=[60, 80, 3])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("artifacts/clarity_pilot"))
    parser.add_argument("--episodes-per-scene", type=int, default=3)
    parser.add_argument("--steps", type=int, default=16)
    parser.add_argument("--seed", type=int, default=5200)
    args = parser.parse_args()
    if args.episodes_per_scene < 3 or args.steps < 1:
        parser.error("Use at least 3 episodes per scene and 1 step.")
    root = args.output
    root.mkdir(parents=True, exist_ok=False)
    episodes = []
    with (root / "transitions.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow("episode_id episode_seed split step frame_t action_id action_name frame_t_plus_1 environment unchanged_native".split())
        for i in range(args.episodes_per_scene):
            split = split_for_episode(i, args.episodes_per_scene)
            for scene in SCENES:
                index = len(episodes)
                record = capture(root, scene, index, split, args.seed + index, args.steps, writer)
                episodes.append(record)
                print(scene, index, record["steps_recorded"], record["unchanged_native"], flush=True)
    manifest = dict(episodes=episodes, actions=ACTION_NAMES, transitions_file="transitions.csv",
                    transitions_recorded=sum(e["steps_recorded"] for e in episodes),
                    native_root="native", native_shape=[1440, 1920, 3], domain_rand=False,
                    observation=dict(format="PNG", color="RGB", dtype="uint8"))
    (root / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")


if __name__ == "__main__":
    main()

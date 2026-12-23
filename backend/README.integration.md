# WorldForge frontend API contract

## Run modes

The backend defaults to `dummy`, which needs the existing backend dependencies
and does not import Torch or Pillow. Use the same command from the repository
root as before:

```powershell
python -m uvicorn app.main:app --app-dir backend --reload
```

For an authorized test/deployment machine with compatible backend dependencies,
PyTorch and Pillow installed, select `WORLDFORGE_ENGINE=motion_vae` before starting
the same backend. Use `WORLDFORGE_DEVICE=cpu` by default. The default model is
`artifacts/phase5/motion_320.pt`, with
`artifacts/phase7/ticket_hall_0/frame_00.png` as the initial image.
Do not install conflicting requirement files into the existing dummy environment.
The model is a Motion VAE baseline, not the planned DiT.

## Development connection

The preferred Vite development arrangement is a proxy for `/agent`, `/webrtc`,
and `/health` to `http://127.0.0.1:8000`. This permits relative fetch URLs.
Direct calls from the local Vite origins on port 5173 are also allowed by default.
For additional trusted origins, set `WORLDFORGE_CORS_ORIGINS` to a comma-separated
list of exact origins in the backend process environment. No wildcard origins or
credentials are enabled. CORS is not authentication.

The current backend is an unauthenticated, single-peer, single-simulation
development service. It uses local ICE candidates and has no TURN configuration.
Do not expose it publicly without appropriate access and networking controls.

## API

| Method | Route | Purpose |
| --- | --- | --- |
| GET | /health | Service health, active engine and seed-upload capability |
| GET | /agent/actions | Supported action strings |
| GET | /agent/state | Common fields: engine, steps, width, height, actions, supports_seed_upload |
| POST | /agent/seed | Raw PNG, JPEG or WebP bytes; model mode only |
| POST | /agent/reset | Reset to latest accepted seed or dummy center |
| POST | /agent/step | JSON with an action string |
| GET | /agent/observation | Current PNG frame, no state change |
| POST | /webrtc/offer | SDP offer JSON to SDP answer JSON |
| POST | /webrtc/stop | Stop the peer and its action worker |

Additional dummy state fields are x, y, size and speed. Model state includes
seed_source (configured/uploaded) and seed_revision; do not assume x/y exist.
The health response retains the existing status and service fields.

### Initialize from an uploaded image

The seed endpoint uses a raw HTTP request body, not multipart or base64.
The frontend should retain the original File object in memory instead of putting
large data URLs in localStorage. For example:

```js
const response = await fetch("/agent/seed", {
  method: "POST",
  headers: { "Content-Type": file.type },
  body: file
});
if (!response.ok) {
  const error = await response.json();
  throw new Error(error.detail);
}
const state = await response.json();
```

Use image/png, image/jpeg or image/webp. The server accepts at most 10 MiB
(10,485,760 bytes) and 16,777,216 pixels, single-frame images only. Images are
converted to RGB and resized to the active model resolution. Format must match
Content-Type. A successful replacement resets steps to zero. Reset subsequently
restores this new seed until the next upload or server restart.

400 invalid or empty image, 409 dummy mode, 413 size/pixel limit, 415 unsupported
Content-Type, 503 initialization failure. Failed uploads must leave state and seed
unchanged. The baseline was trained on indoor scenes and is not guaranteed to
predict reliable motion for arbitrary images. Images are held in process memory,
not written to disk by this upload endpoint.

### WebRTC client

Use the existing standalone /webrtc/demo as a reference. Create one
RTCPeerConnection with a recvonly video transceiver and an "actions" DataChannel.
Gather ICE candidates, POST localDescription to /webrtc/offer and set the returned
answer. Attach the received video track to a video element. Send plain action
strings via the channel, and handle JSON acknowledgements containing ok, action,
and an optional error. Query /agent/actions to decide which controls are enabled.
Use W/ArrowUp for UP, A/ArrowLeft for LEFT, D/ArrowRight for RIGHT; S/ArrowDown
sends DOWN only when it is supported. Interact is unsupported. In model mode
LEFT/RIGHT are turn actions, not lateral movement.

Pause should stop dispatching input while the last frame continues streaming.
Before reset or seed upload, pause input and wait for the HTTP response before
resuming. Queued actions accepted before a successful reset/seed are discarded;
an action already in progress completes before reset commits. Stop the peer
when leaving the simulation. Avoid duplicate React connections: a new offer
closes the old peer. Display errors rather than silently switching to dummy
or inventing local frame/step counters.

The React application is outside the scope of this backend package.

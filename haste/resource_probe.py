"""Lightweight resource probe for budget-aware planning."""

import subprocess
from pathlib import Path


def probe() -> dict:
    """Return a snapshot of available compute resources."""
    info: dict = {}

    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total,memory.free,utilization.gpu",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5,
        )
        if out.returncode == 0 and out.stdout.strip():
            parts = [p.strip() for p in out.stdout.strip().splitlines()[0].split(",")]
            info["gpu"] = {
                "name": parts[0],
                "vram_total_mb": int(parts[1]),
                "vram_free_mb": int(parts[2]),
                "util_pct": int(parts[3]),
            }
    except (FileNotFoundError, subprocess.TimeoutExpired, ValueError, IndexError):
        info["gpu"] = None

    try:
        import os
        info["cpu_cores"] = os.cpu_count() or 1
    except Exception:
        info["cpu_cores"] = 1

    try:
        out = subprocess.run(["free", "-m"], capture_output=True, text=True, timeout=5)
        if out.returncode == 0:
            for line in out.stdout.splitlines():
                if line.startswith("Mem:"):
                    cols = line.split()
                    info["ram_total_mb"] = int(cols[1])
                    info["ram_free_mb"] = int(cols[-1])
                    break
    except (FileNotFoundError, subprocess.TimeoutExpired, ValueError):
        pass

    return info


def format_budget(info: dict, dataset_dir: Path | None = None) -> str:
    """Render a resource context block for prompt injection (no time cap)."""
    lines = ["## Available Compute (real, measured)"]
    gpu = info.get("gpu")
    if gpu:
        lines.append(
            f"- GPU: {gpu['name']}, {gpu['vram_free_mb']}/{gpu['vram_total_mb']} MB VRAM free, "
            f"currently {gpu['util_pct']}% util"
        )
    else:
        lines.append("- GPU: none detected — CPU only")
    lines.append(f"- CPU cores: {info.get('cpu_cores', '?')}")
    if "ram_total_mb" in info:
        lines.append(f"- RAM: {info['ram_free_mb']}/{info['ram_total_mb']} MB free")
    if dataset_dir and dataset_dir.exists():
        try:
            size_bytes = sum(
                f.stat().st_size for f in dataset_dir.rglob("*") if f.is_file()
            )
            size_mb = size_bytes // (1024 * 1024)
            lines.append(f"- Dataset on disk: ~{size_mb} MB")
        except (OSError, PermissionError):
            pass
    return "\n".join(lines)

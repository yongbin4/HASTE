"""Shared utility functions for C1."""
from pathlib import Path

import numpy as np
import pandas as pd


def load_data_sample(path: Path, nrows: int = 100) -> str:
    """
    Load sample of data for LLM analysis.

    Supports multiple file formats:
    - CSV (.csv)
    - Parquet (.parquet, .pq)
    - Feather (.feather)
    - JSON (.json, .jsonl)
    - NumPy (.npy, .npz)
    - Images (.jpg, .png, .jpeg, .gif, .bmp)
    - Text (.txt)

    Args:
        path: Path to data file
        nrows: Number of rows/samples to load

    Returns:
        String representation of data sample
    """
    if not path.exists():
        return f"File not found: {path.name}"

    try:
        suffix = path.suffix.lower()

        # Tabular formats
        if suffix == '.csv':
            df = pd.read_csv(path, nrows=nrows)
            return df.to_string(max_rows=nrows)

        elif suffix in ['.parquet', '.pq']:
            df = pd.read_parquet(path)
            return df.head(nrows).to_string(max_rows=nrows)

        elif suffix == '.feather':
            df = pd.read_feather(path)
            return df.head(nrows).to_string(max_rows=nrows)

        elif suffix == '.json':
            df = pd.read_json(path, lines=False)
            return df.head(nrows).to_string(max_rows=nrows)

        elif suffix == '.jsonl':
            df = pd.read_json(path, lines=True)
            return df.head(nrows).to_string(max_rows=nrows)

        # NumPy arrays
        elif suffix == '.npy':
            arr = np.load(path)
            return f"NumPy array: shape={arr.shape}, dtype={arr.dtype}, sample={arr.flat[:10].tolist()}"

        elif suffix == '.npz':
            data = np.load(path)
            info = f"NumPy archive with {len(data.files)} arrays:\n"
            for name in data.files[:5]:  # Show first 5 arrays
                arr = data[name]
                info += f"  - {name}: shape={arr.shape}, dtype={arr.dtype}\n"
            return info

        # Image files - return metadata
        elif suffix in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
            try:
                from PIL import Image
                img = Image.open(path)
                return f"Image file: size={img.size}, mode={img.mode}, format={img.format}"
            except ImportError:
                # Fallback if PIL not available
                file_size = path.stat().st_size
                return f"Image file: {suffix} format, {file_size} bytes (PIL not available for detailed info)"

        # Text files
        elif suffix == '.txt':
            with open(path, 'r', encoding='utf-8') as f:
                lines = [f.readline() for _ in range(nrows)]
            return f"Text file ({nrows} lines):\n" + "".join(lines)

        # Directory (for image datasets)
        elif path.is_dir():
            files = list(path.iterdir())[:10]
            file_info = "\n".join([f"  - {f.name} ({f.suffix})" for f in files])
            return f"Directory with {len(list(path.iterdir()))} files. Sample:\n{file_info}"

        # Unknown format
        else:
            file_size = path.stat().st_size
            return f"Unknown format: {suffix}, {file_size} bytes"

    except Exception as e:
        return f"Error loading {path.name}: {str(e)}"

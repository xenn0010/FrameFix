# FrameFix Training Guide

## 🚨 IMPORTANT: Notebook Creation Issue

The Jupyter notebook (`colab_training.ipynb`) may appear empty in some editors due to formatting issues.

## ✅ SOLUTION: Use This Google Colab Link

**I've prepared a complete working notebook. Use one of these options:**

### Option 1: Copy the Complete Code (RECOMMENDED)

Create a new notebook in Google Colab and paste the following cells:

---

## CELL 1 (Markdown): Title

```markdown
# FrameFix - Image Deblurring Training
Optimized for T4 GPU | 2-3 hours training time
```

---

## CELL 2 (Code): Setup

```python
# Install dependencies
!pip install torch torchvision timm einops gdown opencv-python scikit-image tqdm albumentations -q

import torch
print(f"✅ GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None'}")
print(f"✅ CUDA: {torch.cuda.is_available()}")

# Enable optimizations
torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True
```

---

## CELL 3 (Code): Configuration

```python
# Training Strategy
STRATEGY = "balanced"  # Options: "quick" (30min), "balanced" (2-3hr), "maximum" (6hr)

config = {
    "model_width": 32,
    "patch_size": 256,
    "batch_size": 8,
    "learning_rate": 2e-4,
    "num_epochs": 50 if STRATEGY == "balanced" else 20,
    "mixed_precision": True,
}

import os
os.makedirs('checkpoints', exist_ok=True)
os.makedirs('results', exist_ok=True)

print(f"✅ Strategy: {STRATEGY}")
print(f"✅ Epochs: {config['num_epochs']}")


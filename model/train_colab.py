"""
FrameFix - Complete Training Script for Google Colab
====================================================
Copy this entire file into a Google Colab notebook and run it!

Instructions:
1. Go to https://colab.research.google.com
2. Create new notebook
3. Runtime → Change runtime type → T4 GPU
4. Copy-paste sections below into separate cells
5. Run all cells

Expected time: 2-3 hours
Expected quality: 27-29 dB PSNR
"""

# ============================================================================
# CELL 1: Setup and Installation
# ============================================================================

!nvidia-smi
!pip install torch torchvision timm einops gdown opencv-python scikit-image tqdm tensorboard albumentations -q

import torch
import torch.nn as nn
import torch.nn.functional as F
import sys

print(f"\n✅ PyTorch: {torch.__version__}")
print(f"✅ CUDA: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"✅ GPU: {torch.cuda.get_device_name(0)}")
    print(f"✅ Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")

torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True


# ============================================================================
# CELL 2: Configuration
# ============================================================================

STRATEGY = "balanced"  # Options: "quick", "balanced", "maximum"

config = {
    "model_width": 32,
    "model_middle_blks": 4,
    "model_enc_blks": [1, 1, 2, 4],
    "model_dec_blks": [1, 1, 1, 1],
    "patch_size": 256,
    "batch_size": 8,
    "learning_rate": 2e-4,
    "weight_decay": 1e-4,
    "grad_accum_steps": 2,
    "mixed_precision": True,
    "num_epochs": 50,
    "save_interval": 10,
}

import os
os.makedirs('checkpoints', exist_ok=True)
os.makedirs('results', exist_ok=True)

print(f"✅ Strategy: {STRATEGY}")
print(f"✅ Epochs: {config['num_epochs']}")


# ============================================================================
# CELL 3: Download GoPro Dataset
# ============================================================================

import gdown
import zipfile
from pathlib import Path
from tqdm import tqdm

def download_gopro():
    if Path('GOPRO_Large').exists():
        print("✅ Dataset already exists!")
        return True
    
    try:
        print("📥 Downloading GoPro dataset (~9 GB)...")
        url = "https://drive.google.com/uc?id=1H0PIXvJH4c40pk7ou6nAwoxuR4Qh_Sa2"
        gdown.download(url, 'gopro.zip', quiet=False)
        
        print("📦 Extracting...")
        with zipfile.ZipFile('gopro.zip', 'r') as zip_ref:
            for member in tqdm(zip_ref.namelist()):
                zip_ref.extract(member, '.')
        
        os.remove('gopro.zip')
        print("✅ Dataset ready!")
        return True
    except Exception as e:
        print(f"⚠️  Error: {e}")
        return False

gopro_available = download_gopro()


# ============================================================================
# CELL 4: NAFNet Model Architecture
# ============================================================================

class LayerNorm(nn.Module):
    def __init__(self, dim, eps=1e-5):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(1, dim, 1, 1))
        self.bias = nn.Parameter(torch.zeros(1, dim, 1, 1))

    def forward(self, x):
        mean = x.mean(1, keepdim=True)
        var = (x - mean).pow(2).mean(1, keepdim=True)
        x = (x - mean) / torch.sqrt(var + self.eps)
        return x * self.weight + self.bias

class SimpleGate(nn.Module):
    def forward(self, x):
        x1, x2 = x.chunk(2, dim=1)
        return x1 * x2

class NAFBlock(nn.Module):
    def __init__(self, c, DW_Expand=2, FFN_Expand=2, drop_out_rate=0.):
        super().__init__()
        dw_channel = c * DW_Expand
        self.conv1 = nn.Conv2d(c, dw_channel, 1, 1, 0)
        self.conv2 = nn.Conv2d(dw_channel, dw_channel, 3, 1, 1, groups=dw_channel)
        self.conv3 = nn.Conv2d(dw_channel // 2, c, 1, 1, 0)
        self.sg = SimpleGate()
        self.norm1 = LayerNorm(c)
        
        ffn_channel = FFN_Expand * c
        self.conv4 = nn.Conv2d(c, ffn_channel, 1, 1, 0)
        self.conv5 = nn.Conv2d(ffn_channel // 2, c, 1, 1, 0)
        self.norm2 = LayerNorm(c)
        
        self.dropout1 = nn.Dropout(drop_out_rate) if drop_out_rate > 0. else nn.Identity()
        self.dropout2 = nn.Dropout(drop_out_rate) if drop_out_rate > 0. else nn.Identity()
        
        self.beta = nn.Parameter(torch.zeros((1, c, 1, 1)), requires_grad=True)
        self.gamma = nn.Parameter(torch.zeros((1, c, 1, 1)), requires_grad=True)

    def forward(self, inp):
        x = self.norm1(inp)
        x = self.conv1(x)
        x = self.conv2(x)
        x = self.sg(x)
        x = self.conv3(x)
        x = self.dropout1(x)
        y = inp + x * self.beta
        
        x = self.norm2(y)
        x = self.conv4(x)
        x = self.sg(x)
        x = self.conv5(x)
        x = self.dropout2(x)
        return y + x * self.gamma

class NAFNet(nn.Module):
    def __init__(self, img_channel=3, width=32, middle_blk_num=8, 
                 enc_blk_nums=[2, 2, 4, 8], dec_blk_nums=[2, 2, 2, 2]):
        super().__init__()
        
        self.intro = nn.Conv2d(img_channel, width, 3, 1, 1)
        self.ending = nn.Conv2d(width, img_channel, 3, 1, 1)
        
        self.encoders = nn.ModuleList()
        self.decoders = nn.ModuleList()
        self.middle_blks = nn.ModuleList()
        self.ups = nn.ModuleList()
        self.downs = nn.ModuleList()
        
        chan = width
        for num in enc_blk_nums:
            self.encoders.append(nn.Sequential(*[NAFBlock(chan) for _ in range(num)]))
            self.downs.append(nn.Conv2d(chan, 2*chan, 2, 2))
            chan = chan * 2
        
        self.middle_blks = nn.Sequential(*[NAFBlock(chan) for _ in range(middle_blk_num)])
        
        for num in dec_blk_nums:
            self.ups.append(nn.Sequential(
                nn.Conv2d(chan, chan * 2, 1, bias=False), 
                nn.PixelShuffle(2)
            ))
            chan = chan // 2
            self.decoders.append(nn.Sequential(*[NAFBlock(chan) for _ in range(num)]))
        
        self.padder_size = 2 ** len(self.encoders)

    def forward(self, inp):
        B, C, H, W = inp.shape
        inp = self.check_image_size(inp)
        
        x = self.intro(inp)
        encs = []
        
        for encoder, down in zip(self.encoders, self.downs):
            x = encoder(x)
            encs.append(x)
            x = down(x)
        
        x = self.middle_blks(x)
        
        for decoder, up, enc_skip in zip(self.decoders, self.ups, encs[::-1]):
            x = up(x)
            x = x + enc_skip
            x = decoder(x)
        
        x = self.ending(x)
        x = x + inp
        
        return x[:, :, :H, :W]

    def check_image_size(self, x):
        _, _, h, w = x.size()
        mod_pad_h = (self.padder_size - h % self.padder_size) % self.padder_size
        mod_pad_w = (self.padder_size - w % self.padder_size) % self.padder_size
        x = F.pad(x, (0, mod_pad_w, 0, mod_pad_h), mode='reflect')
        return x

def create_mobile_nafnet(config):
    return NAFNet(
        width=config["model_width"],
        middle_blk_num=config["model_middle_blks"],
        enc_blk_nums=config["model_enc_blks"],
        dec_blk_nums=config["model_dec_blks"]
    )

model = create_mobile_nafnet(config)
print(f"✅ Model created: {sum(p.numel() for p in model.parameters()) / 1e6:.2f}M parameters")


# ============================================================================
# CELL 5: Dataset Loader
# ============================================================================

from torch.utils.data import Dataset, DataLoader
from torchvision import transforms
from PIL import Image
import random
import numpy as np
import albumentations as A

class DeblurDataset(Dataset):
    def __init__(self, blur_dir, sharp_dir, patch_size=256, augment=True):
        self.blur_dir = Path(blur_dir)
        self.sharp_dir = Path(sharp_dir)
        self.patch_size = patch_size
        
        self.blur_images = sorted(list(self.blur_dir.glob('*.png')) + list(self.blur_dir.glob('*.jpg')))
        self.sharp_images = sorted(list(self.sharp_dir.glob('*.png')) + list(self.sharp_dir.glob('*.jpg')))
        
        if augment:
            self.aug = A.Compose([
                A.HorizontalFlip(p=0.5),
                A.VerticalFlip(p=0.3),
                A.RandomRotate90(p=0.3),
            ], additional_targets={'image0': 'image'})
        else:
            self.aug = None
    
    def __len__(self):
        return len(self.blur_images)
    
    def __getitem__(self, idx):
        blur_img = np.array(Image.open(self.blur_images[idx]).convert('RGB'))
        sharp_img = np.array(Image.open(self.sharp_images[idx]).convert('RGB'))
        
        h, w = blur_img.shape[:2]
        if h > self.patch_size and w > self.patch_size:
            x = random.randint(0, w - self.patch_size)
            y = random.randint(0, h - self.patch_size)
            blur_img = blur_img[y:y+self.patch_size, x:x+self.patch_size]
            sharp_img = sharp_img[y:y+self.patch_size, x:x+self.patch_size]
        else:
            blur_img = np.array(Image.fromarray(blur_img).resize((self.patch_size, self.patch_size)))
            sharp_img = np.array(Image.fromarray(sharp_img).resize((self.patch_size, self.patch_size)))
        
        if self.aug is not None:
            augmented = self.aug(image=blur_img, image0=sharp_img)
            blur_img, sharp_img = augmented['image'], augmented['image0']
        
        blur_tensor = torch.from_numpy(blur_img).permute(2, 0, 1).float() / 255.0
        sharp_tensor = torch.from_numpy(sharp_img).permute(2, 0, 1).float() / 255.0
        
        return blur_tensor, sharp_tensor

if gopro_available:
    train_dataset = DeblurDataset(
        'GOPRO_Large/train/blur',
        'GOPRO_Large/train/sharp',
        patch_size=config["patch_size"]
    )
    train_loader = DataLoader(
        train_dataset,
        batch_size=config["batch_size"] // config["grad_accum_steps"],
        shuffle=True,
        num_workers=2,
        pin_memory=True
    )
    print(f"✅ Dataset loaded: {len(train_dataset)} images")


# ============================================================================
# CELL 6: Training Setup
# ============================================================================

from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR
from torch.cuda.amp import autocast, GradScaler

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = model.to(device)

optimizer = AdamW(
    model.parameters(),
    lr=config["learning_rate"],
    weight_decay=config["weight_decay"]
)

scheduler = CosineAnnealingLR(optimizer, T_max=config["num_epochs"], eta_min=1e-6)
scaler = GradScaler() if config["mixed_precision"] else None

def charbonnier_loss(pred, target, eps=1e-3):
    diff = pred - target
    loss = torch.sqrt(diff * diff + eps * eps)
    return torch.mean(loss)

print("✅ Training setup complete!")


# ============================================================================
# CELL 7: Training Loop
# ============================================================================

from torch.utils.tensorboard import SummaryWriter
from tqdm import tqdm
import time

writer = SummaryWriter('runs/framefix')
best_loss = float('inf')
start_time = time.time()

print("🚀 TRAINING STARTED")
print("=" * 60)

for epoch in range(config["num_epochs"]):
    model.train()
    epoch_loss = 0
    
    pbar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{config['num_epochs']}")
    optimizer.zero_grad()
    
    for i, (blur, sharp) in enumerate(pbar):
        blur, sharp = blur.to(device), sharp.to(device)
        
        if config["mixed_precision"]:
            with autocast():
                output = model(blur)
                loss = charbonnier_loss(output, sharp) / config["grad_accum_steps"]
        else:
            output = model(blur)
            loss = charbonnier_loss(output, sharp) / config["grad_accum_steps"]
        
        if config["mixed_precision"]:
            scaler.scale(loss).backward()
        else:
            loss.backward()
        
        if (i + 1) % config["grad_accum_steps"] == 0:
            if config["mixed_precision"]:
                scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
                scaler.step(optimizer)
                scaler.update()
            else:
                torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
                optimizer.step()
            optimizer.zero_grad()
        
        epoch_loss += loss.item() * config["grad_accum_steps"]
        pbar.set_postfix({'loss': f'{loss.item() * config["grad_accum_steps"]:.4f}'})
    
    scheduler.step()
    avg_loss = epoch_loss / len(train_loader)
    
    print(f"\nEpoch {epoch+1}: Loss={avg_loss:.6f}, LR={optimizer.param_groups[0]['lr']:.2e}")
    
    if avg_loss < best_loss:
        best_loss = avg_loss
        torch.save({
            'epoch': epoch,
            'model_state_dict': model.state_dict(),
            'loss': best_loss,
            'config': config,
        }, 'checkpoints/best_nafnet_mobile.pth')
        print(f"✅ Best model saved!")

writer.close()
print(f"\n🎉 Training complete! Time: {(time.time() - start_time)/60:.1f}min")
print(f"Best loss: {best_loss:.6f}")


# ============================================================================
# CELL 8: Export Model
# ============================================================================

checkpoint = torch.load('checkpoints/best_nafnet_mobile.pth')
export_model = create_mobile_nafnet(config)
export_model.load_state_dict(checkpoint['model_state_dict'])
export_model.eval().cpu()

# Save for mobile
torch.save(export_model.state_dict(), 'checkpoints/nafnet_mobile_weights.pth')

example_input = torch.randn(1, 3, 512, 512)
scripted_model = torch.jit.trace(export_model, example_input)
scripted_model.save('checkpoints/nafnet_mobile_scripted.pt')

print("✅ Model exported!")
print("   Download 'nafnet_mobile_scripted.pt'")
print("   Use with model_export.py for Android")

# Download files
from google.colab import files
files.download('checkpoints/nafnet_mobile_scripted.pt')
files.download('checkpoints/best_nafnet_mobile.pth')

print("\n🎉 ALL DONE! Ready for Android deployment!")


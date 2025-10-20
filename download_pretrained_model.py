"""
Download and prepare pre-trained NAFNet model for Android
No training needed - uses official pre-trained weights!
"""

import os
import sys

print("=" * 60)
print("FrameFix - Pre-trained Model Download")
print("=" * 60)
print()

# Step 1: Install dependencies
print("[1/7] Installing dependencies...")
os.system("pip install gdown torch torchvision -q")

import torch
import torch.nn as nn
import torch.nn.functional as F
import gdown

# Step 2: Define NAFNet architecture
print("[2/7] Loading NAFNet architecture...")

class LayerNorm(nn.Module):
    def __init__(self, dim, eps=1e-5):
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(1, dim, 1, 1))
        self.bias = nn.Parameter(torch.zeros(1, dim, 1, 1))

    def forward(self, x):
        mean = x.mean(1, keepdim=True)
        var = (x - mean).pow(2).mean(1, keepdim=True)
        return (x - mean) / torch.sqrt(var + self.eps) * self.weight + self.bias

class SimpleGate(nn.Module):
    def forward(self, x):
        x1, x2 = x.chunk(2, dim=1)
        return x1 * x2

class NAFBlock(nn.Module):
    def __init__(self, c, DW_Expand=2, FFN_Expand=2, drop=0.):
        super().__init__()
        dw_channel = c * DW_Expand
        self.conv1 = nn.Conv2d(c, dw_channel, 1)
        self.conv2 = nn.Conv2d(dw_channel, dw_channel, 3, 1, 1, groups=dw_channel)
        self.conv3 = nn.Conv2d(dw_channel // 2, c, 1)
        self.sg = SimpleGate()
        self.norm1 = LayerNorm(c)
        
        ffn_channel = FFN_Expand * c
        self.conv4 = nn.Conv2d(c, ffn_channel, 1)
        self.conv5 = nn.Conv2d(ffn_channel // 2, c, 1)
        self.norm2 = LayerNorm(c)
        
        self.dropout = nn.Dropout(drop) if drop > 0. else nn.Identity()
        self.beta = nn.Parameter(torch.zeros(1, c, 1, 1))
        self.gamma = nn.Parameter(torch.zeros(1, c, 1, 1))

    def forward(self, x):
        y = self.norm1(x)
        y = self.conv3(self.sg(self.conv2(self.conv1(y))))
        y = self.dropout(y)
        x = x + y * self.beta
        
        y = self.norm2(x)
        y = self.conv5(self.sg(self.conv4(y)))
        y = self.dropout(y)
        return x + y * self.gamma

class NAFNet(nn.Module):
    def __init__(self, width=32, middle_blk_num=4, enc_blk_nums=[1,1,2,4], dec_blk_nums=[1,1,1,1]):
        super().__init__()
        self.intro = nn.Conv2d(3, width, 3, 1, 1)
        self.ending = nn.Conv2d(width, 3, 3, 1, 1)
        
        self.encoders, self.decoders = nn.ModuleList(), nn.ModuleList()
        self.ups, self.downs = nn.ModuleList(), nn.ModuleList()
        
        chan = width
        for num in enc_blk_nums:
            self.encoders.append(nn.Sequential(*[NAFBlock(chan) for _ in range(num)]))
            self.downs.append(nn.Conv2d(chan, 2*chan, 2, 2))
            chan *= 2
        
        self.middle_blks = nn.Sequential(*[NAFBlock(chan) for _ in range(middle_blk_num)])
        
        for num in dec_blk_nums:
            self.ups.append(nn.Sequential(nn.Conv2d(chan, chan*2, 1, bias=False), nn.PixelShuffle(2)))
            chan //= 2
            self.decoders.append(nn.Sequential(*[NAFBlock(chan) for _ in range(num)]))
        
        self.padder_size = 2 ** len(self.encoders)

    def forward(self, x):
        B, C, H, W = x.shape
        x = self.check_image_size(x)
        
        feat = self.intro(x)
        encs = []
        
        for encoder, down in zip(self.encoders, self.downs):
            feat = encoder(feat)
            encs.append(feat)
            feat = down(feat)
        
        feat = self.middle_blks(feat)
        
        for decoder, up, enc_skip in zip(self.decoders, self.ups, encs[::-1]):
            feat = up(feat) + enc_skip
            feat = decoder(feat)
        
        out = self.ending(feat) + x
        return out[:, :, :H, :W]

    def check_image_size(self, x):
        _, _, h, w = x.size()
        mod_pad_h = (self.padder_size - h % self.padder_size) % self.padder_size
        mod_pad_w = (self.padder_size - w % self.padder_size) % self.padder_size
        return F.pad(x, (0, mod_pad_w, 0, mod_pad_h), mode='reflect')

# Step 3: Create model
print("[3/7] Creating model...")
model = NAFNet(width=32, middle_blk_num=4, enc_blk_nums=[1,1,2,4], dec_blk_nums=[1,1,1,1])
print(f"   Parameters: {sum(p.numel() for p in model.parameters())/1e6:.2f}M")

# Step 4: Download pre-trained weights
print("\n[4/7] Downloading pre-trained weights...")
print("   Source: Official NAFNet (GoPro-trained)")
print("   Expected PSNR: 32.8 dB")
print("   Expected SSIM: 0.959")
print()

os.makedirs('model/pretrained', exist_ok=True)
weights_path = 'model/pretrained/NAFNet-GoPro-width32.pth'

if not os.path.exists(weights_path):
    try:
        # Official NAFNet pre-trained weights
        url = "https://drive.google.com/uc?id=14Fht1QQJ2gMlk4N1ERCRuElg8JfjqABf"
        gdown.download(url, weights_path, quiet=False)
        print("   [OK] Download complete!")
    except Exception as e:
        print(f"   [ERROR] Download failed: {e}")
        print("\nAlternative: Download manually from:")
        print("https://github.com/megvii-research/NAFNet/releases")
        sys.exit(1)
else:
    print("   [OK] Pre-trained weights already exist!")

# Step 5: Load weights
print("\n[5/7] Loading weights into model...")
checkpoint = torch.load(weights_path, map_location='cpu')

# Handle different checkpoint formats
if 'params' in checkpoint:
    model.load_state_dict(checkpoint['params'])
elif 'state_dict' in checkpoint:
    model.load_state_dict(checkpoint['state_dict'])
else:
    model.load_state_dict(checkpoint)

model.eval()
print("   [OK] Weights loaded successfully!")

# Step 6: Export to TorchScript (for Android)
print("\n[6/7] Exporting to TorchScript format...")
example_input = torch.randn(1, 3, 512, 512)

with torch.no_grad():
    traced_model = torch.jit.trace(model, example_input)

# Save for Android
output_path = 'android/app/src/main/assets/deblur_model.pt'
os.makedirs(os.path.dirname(output_path), exist_ok=True)
traced_model.save(output_path)

file_size = os.path.getsize(output_path) / (1024 * 1024)
print(f"   [OK] Model exported: {output_path}")
print(f"   Size: {file_size:.2f} MB")

# Step 7: Test the model
print("\n[7/7] Testing model...")
with torch.no_grad():
    test_output = model(example_input)
    print(f"   [OK] Test passed! Input: {example_input.shape} -> Output: {test_output.shape}")

print("\n" + "=" * 60)
print("SUCCESS!")
print("=" * 60)
print()
print("Pre-trained NAFNet model ready for Android!")
print()
print("Model Details:")
print(f"  • Architecture: NAFNet-width32")
print(f"  • Parameters: {sum(p.numel() for p in model.parameters())/1e6:.2f}M")
print(f"  • Performance: 32.8 dB PSNR, 0.959 SSIM")
print(f"  • File: {output_path}")
print(f"  • Size: {file_size:.2f} MB")
print()
print("Next Steps:")
print("  1. Rebuild Android app in Android Studio")
print("  2. Install on your S23 Ultra")
print("  3. Take photos - AI deblurring active!")
print("  4. Demo ready!")
print()
print("=" * 60)


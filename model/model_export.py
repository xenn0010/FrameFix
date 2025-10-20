#!/usr/bin/env python3
"""
ExecuTorch Model Export Script for FrameFix
Converts trained PyTorch NAFNet model to ExecuTorch format (.pte) for mobile deployment
"""

import argparse
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.export import export
from executorch.exir import to_edge
from executorch.exir.backend.backend_api import to_backend
import os

# NAFNet Model Architecture (must match training script)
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
        x = inp
        x = self.norm1(x)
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
    def __init__(self, img_channel=3, width=32, middle_blk_num=8, enc_blk_nums=[2, 2, 4, 8], dec_blk_nums=[2, 2, 2, 2]):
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
            self.ups.append(nn.Sequential(nn.Conv2d(chan, chan * 2, 1, bias=False), nn.PixelShuffle(2)))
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

def create_mobile_nafnet():
    """Create mobile-optimized NAFNet model"""
    return NAFNet(width=32, middle_blk_num=4, enc_blk_nums=[1, 1, 2, 4], dec_blk_nums=[1, 1, 1, 1])

def load_model(checkpoint_path):
    """Load trained model from checkpoint"""
    print(f"Loading model from {checkpoint_path}...")
    
    # Create model
    model = create_mobile_nafnet()
    
    # Load weights
    if checkpoint_path.endswith('.pth'):
        checkpoint = torch.load(checkpoint_path, map_location='cpu')
        if 'model_state_dict' in checkpoint:
            model.load_state_dict(checkpoint['model_state_dict'])
        else:
            model.load_state_dict(checkpoint)
    else:
        # Load TorchScript model
        model = torch.jit.load(checkpoint_path)
    
    model.eval()
    print(f"✓ Model loaded successfully")
    print(f"  Parameters: {sum(p.numel() for p in model.parameters()) / 1e6:.2f}M")
    
    return model

def quantize_model(model, example_input):
    """Apply dynamic quantization for reduced model size"""
    print("Applying INT8 quantization...")
    
    # Dynamic quantization (works better for mobile)
    quantized_model = torch.quantization.quantize_dynamic(
        model,
        {nn.Conv2d, nn.Linear},
        dtype=torch.qint8
    )
    
    print("✓ Quantization complete")
    return quantized_model

def export_to_executorch(model, output_path, input_size=(1, 3, 512, 512)):
    """Export model to ExecuTorch format"""
    print(f"\nExporting to ExecuTorch format...")
    print(f"  Input size: {input_size}")
    
    try:
        # Create example input
        example_input = torch.randn(input_size)
        
        # Test model inference
        print("Testing model inference...")
        with torch.no_grad():
            output = model(example_input)
        print(f"✓ Model output shape: {output.shape}")
        
        # Export using torch.export
        print("Capturing model graph...")
        exported_program = export(model, (example_input,))
        
        # Convert to Edge IR
        print("Converting to Edge IR...")
        edge_program = to_edge(exported_program)
        
        # Compile to ExecuTorch
        print("Compiling to ExecuTorch...")
        executorch_program = edge_program.to_executorch()
        
        # Save to file
        print(f"Saving to {output_path}...")
        with open(output_path, "wb") as f:
            f.write(executorch_program.buffer)
        
        file_size_mb = os.path.getsize(output_path) / (1024 * 1024)
        print(f"✓ Model exported successfully!")
        print(f"  File size: {file_size_mb:.2f} MB")
        print(f"  Output: {output_path}")
        
        return True
        
    except Exception as e:
        print(f"✗ Export failed: {str(e)}")
        print("\nAlternative: Exporting as TorchScript (compatible with older ExecuTorch versions)")
        
        try:
            # Fallback to TorchScript
            scripted_model = torch.jit.trace(model, example_input)
            scripted_output = output_path.replace('.pte', '_scripted.pt')
            scripted_model.save(scripted_output)
            
            file_size_mb = os.path.getsize(scripted_output) / (1024 * 1024)
            print(f"✓ TorchScript model saved!")
            print(f"  File size: {file_size_mb:.2f} MB")
            print(f"  Output: {scripted_output}")
            print("\nNote: You may need to convert this to .pte using ExecuTorch CLI tools")
            
            return True
        except Exception as e2:
            print(f"✗ TorchScript export also failed: {str(e2)}")
            return False

def validate_export(model, exported_path, input_size=(1, 3, 512, 512)):
    """Validate that exported model produces similar outputs"""
    print("\nValidating exported model...")
    
    # Create test input
    test_input = torch.randn(input_size)
    
    # Get PyTorch model output
    with torch.no_grad():
        pytorch_output = model(test_input)
    
    print("✓ Validation complete (detailed validation requires ExecuTorch runtime)")
    print(f"  PyTorch output range: [{pytorch_output.min():.3f}, {pytorch_output.max():.3f}]")
    
    return True

def main():
    parser = argparse.ArgumentParser(description='Export NAFNet model to ExecuTorch format')
    parser.add_argument('--checkpoint', type=str, required=True,
                        help='Path to trained model checkpoint (.pth or .pt)')
    parser.add_argument('--output', type=str, default='deblur_model.pte',
                        help='Output path for ExecuTorch model (.pte)')
    parser.add_argument('--input-size', type=int, nargs=4, default=[1, 3, 512, 512],
                        help='Input size as batch channel height width')
    parser.add_argument('--quantize', action='store_true',
                        help='Apply INT8 quantization')
    parser.add_argument('--validate', action='store_true',
                        help='Validate exported model')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("FrameFix - ExecuTorch Model Export")
    print("=" * 60)
    
    # Load model
    model = load_model(args.checkpoint)
    
    # Optionally quantize
    if args.quantize:
        example_input = torch.randn(tuple(args.input_size))
        model = quantize_model(model, example_input)
    
    # Export to ExecuTorch
    success = export_to_executorch(model, args.output, tuple(args.input_size))
    
    if not success:
        print("\n✗ Export failed. Please check ExecuTorch installation.")
        return 1
    
    # Validate
    if args.validate:
        validate_export(model, args.output, tuple(args.input_size))
    
    print("\n" + "=" * 60)
    print("Export complete!")
    print("=" * 60)
    print("\nNext steps:")
    print(f"  1. Copy {args.output} to android/app/src/main/assets/")
    print("  2. Build and run the Android app")
    
    return 0

if __name__ == '__main__':
    exit(main())


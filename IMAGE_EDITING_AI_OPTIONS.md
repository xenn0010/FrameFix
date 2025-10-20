# Open-Source Image Editing AI Models for Android (ExecuTorch)

## 🎯 Your Requirements
- Text-prompt based image editing (like Google Imagen)
- Open-source
- Works on ExecuTorch (on-device)
- Fast offline inference
- Android deployment

---

## ✅ **RECOMMENDED OPTIONS**

### **Option 1: InstructPix2Pix** ⭐ BEST FOR YOU
**What it does:** Edit images with text instructions like "make it sunset", "add a dog", "make it winter"

**Specs:**
- Model: Based on Stable Diffusion
- Size: ~2-4 GB (can be quantized to 500MB-1GB)
- Speed: 5-15 seconds per edit on flagship phones
- Quality: State-of-the-art instruction-based editing

**Why it's perfect:**
✅ Designed for text-prompt editing (exactly what you want!)
✅ Open-source (Berkeley/Stability AI)
✅ Can be quantized for mobile
✅ Works offline

**Repository:**
- GitHub: https://github.com/timothybrooks/instruct-pix2pix
- HuggingFace: `timbrooks/instruct-pix2pix`

**How to Deploy:**
1. Download pre-trained model
2. Quantize to INT8 (reduces from 4GB → 1GB)
3. Convert to ExecuTorch format
4. Deploy on Android

---

### **Option 2: Stable Diffusion (Quantized)** ⭐ PROVEN ON ANDROID
**What it does:** Generate/edit images from text prompts

**Specs:**
- Model: Stable Diffusion 1.5 or 2.1
- Size: 500MB-1.5GB (quantized)
- Speed: 3-8 seconds per image (Qualcomm NPU)
- Quality: Excellent, industry standard

**Why it's good:**
✅ **Already proven on Android!** Qualcomm demo in 2023
✅ Quantized INT8 version available
✅ Runs on Snapdragon NPU (super fast)
✅ Multiple variants (SD 1.5, SD 2.1, SDXL)

**Official Demos:**
- Qualcomm quantized SD: https://huggingface.co/qualcomm/Stable-Diffusion
- Android App: https://github.com/ShiftHackZ/Stable-Diffusion-Android

**Performance (Samsung Galaxy S24):**
- Text Encoder: 8ms
- UNet: 188ms
- VAE Decoder: 295ms
- **Total: ~500ms per iteration** (15 iterations = 7.5 sec)

---

### **Option 3: Step1X-Edit** 🆕 NEWEST (2025)
**What it does:** State-of-the-art image editing (comparable to GPT-4o vision)

**Specs:**
- Model: Latest SOTA image editor
- Size: Large (~10GB+, but can be quantized)
- Speed: Unknown on mobile (new model)
- Quality: Best available (beats GPT-4o)

**Why it's interesting:**
✅ Released April 2025 - cutting edge!
✅ Better than closed-source models
✅ Multiple updates/improvements
✅ Native reasoning ability

**Repository:**
- GitHub: https://github.com/stepfun-ai/Step1X-Edit

**Cons:**
❌ Very new - no mobile deployment yet
❌ Likely too large for mobile without heavy optimization
❌ No ExecuTorch conversion examples yet

---

## 📊 **COMPARISON TABLE**

| Model | Size (Quantized) | Speed | Quality | Mobile Ready | Best For |
|-------|------------------|-------|---------|--------------|----------|
| **InstructPix2Pix** | 500MB-1GB | Fast | ⭐⭐⭐⭐ | ✅ Yes | **Text-based editing** |
| **Stable Diffusion 1.5** | 500MB-1GB | **Very Fast** | ⭐⭐⭐⭐ | ✅ **Proven** | Generation + Inpainting |
| **SD 2.1** | 1-1.5GB | Fast | ⭐⭐⭐⭐⭐ | ✅ Yes | Higher quality |
| **Step1X-Edit** | 2-5GB+ | Unknown | ⭐⭐⭐⭐⭐ | ❌ Not yet | Cutting-edge |

---

## 🚀 **RECOMMENDED APPROACH FOR YOUR APP**

### **Phase 1: Start with Stable Diffusion 1.5 (Proven)**
Why: It's already working on Android, proven with Qualcomm

**Steps:**
1. Use Qualcomm's quantized SD model
2. Deploy with ExecuTorch
3. Use for image generation + inpainting
4. Fast, reliable, works NOW

**Example Android Integration:**
```kotlin
// Load quantized SD model
val model = Module.load("stable_diffusion_quantized.pte")

// Text prompt
val prompt = "make it sunset, vibrant colors"

// Run inference
val result = model.forward(
    IValue.from(promptTensor),
    IValue.from(imageTensor)
)
```

---

### **Phase 2: Add InstructPix2Pix (Better Editing)**
Why: Purpose-built for instruction-based editing

**Steps:**
1. Download InstructPix2Pix checkpoint
2. Quantize to INT8 with PyTorch
3. Convert to ExecuTorch .pte
4. Deploy alongside SD

**Use Cases:**
- "make the sky blue"
- "add a cat"
- "change to winter scene"
- "make it look like a painting"

---

## 🛠️ **IMPLEMENTATION ROADMAP**

### **Step 1: Convert InstructPix2Pix to ExecuTorch**

I can create a notebook that:
1. Downloads InstructPix2Pix pre-trained model
2. Quantizes to INT8 (4x smaller)
3. Exports to ExecuTorch .pte format
4. Tests on sample images

**Estimated Size:** ~800MB-1.2GB quantized

### **Step 2: Android Integration**

Add to your FrameFix app:
```
android/
  app/
    src/main/assets/
      nafnet_deblur.pte          ← You have this!
      instruct_pix2pix.pte       ← New: Image editing
      stable_diffusion_v15.pte   ← Optional: Generation
```

### **Step 3: UI Flow**
```
1. User takes blurry photo
2. NAFNet deblurs it (your current model) ✅
3. User types edit prompt: "make it sunset"
4. InstructPix2Pix edits the deblurred image
5. Save final result
```

---

## 💡 **MY RECOMMENDATION**

**Start with: InstructPix2Pix**

**Why:**
1. ✅ Purpose-built for text-based editing
2. ✅ Smaller than full SD (easier to deploy)
3. ✅ Based on proven SD architecture
4. ✅ Can be quantized easily
5. ✅ Open-source, well-documented

**Next Steps:**
1. I create conversion notebook for you
2. Export InstructPix2Pix → ExecuTorch
3. You integrate into Android app
4. Test with prompts like:
   - "make it look professional"
   - "enhance colors"
   - "add golden hour lighting"

---

## 📦 **ALTERNATIVE: Lightweight Models**

If you need VERY small/fast models:

### **ControlNet-Lite**
- Size: 200-400MB
- Speed: 1-3 seconds
- Use: Guided image editing

### **MobileDiffusion**
- Size: ~150MB
- Speed: <1 second
- Use: Fast generation (lower quality)

### **LCM (Latent Consistency Models)**
- Size: 500MB-1GB
- Speed: 2-4 steps (vs 50 for SD)
- Use: Ultra-fast generation

---

## 🎯 **FINAL ANSWER**

**For your FrameFix app with offline prompt-based editing:**

**Use: InstructPix2Pix (quantized to INT8)**

**Why it's perfect:**
- Text prompts like Google's tools ✅
- Open-source ✅
- Can run on ExecuTorch ✅
- Fast offline inference ✅
- ~1GB size (manageable) ✅

**Want me to create the conversion notebook right now?**

I can build:
1. `InstructPix2Pix_ExecuTorch.ipynb` - Converts to .pte
2. Android integration code
3. Sample prompts for testing

Just say the word! 🚀

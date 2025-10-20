# FrameFix - Development Guide

Comprehensive guide for developers working on FrameFix.

## Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────┐
│                   FrameFix System                        │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐      ┌──────────────┐                │
│  │   Training   │──────│    Export    │                │
│  │   (Colab)    │      │  (Python)    │                │
│  └──────────────┘      └──────────────┘                │
│         │                      │                         │
│         │                      ▼                         │
│         │              ┌──────────────┐                 │
│         │              │ .pt / .pte   │                 │
│         │              │    Model     │                 │
│         │              └──────────────┘                 │
│         │                      │                         │
│         │                      ▼                         │
│  ┌──────────────────────────────────────────┐          │
│  │         Android Application               │          │
│  │                                           │          │
│  │  ┌────────────┐  ┌──────────────┐       │          │
│  │  │  Camera    │  │   Deblur     │       │          │
│  │  │  Capture   │→ │  Processor   │       │          │
│  │  └────────────┘  └──────────────┘       │          │
│  │                          │                │          │
│  │                          ▼                │          │
│  │                  ┌──────────────┐        │          │
│  │                  │   Result     │        │          │
│  │                  │   Display    │        │          │
│  │                  └──────────────┘        │          │
│  └──────────────────────────────────────────┘          │
│                                                          │
└─────────────────────────────────────────────────────────┘
```

## Project Structure Explained

```
FrameFix/
├── model/                          # ML training and export
│   ├── colab_training.ipynb        # Training notebook
│   ├── model_export.py             # PyTorch → ExecuTorch
│   └── requirements.txt            # Python dependencies
│
├── android/                        # Android application
│   ├── app/
│   │   ├── src/main/
│   │   │   ├── java/com/framefix/
│   │   │   │   ├── MainActivity.kt           # App entry point
│   │   │   │   ├── CameraActivity.kt         # Camera UI
│   │   │   │   ├── ResultActivity.kt         # Result display
│   │   │   │   ├── DeblurProcessor.kt        # ML inference
│   │   │   │   └── ImageUtils.kt             # Image utilities
│   │   │   │
│   │   │   ├── res/                          # Resources
│   │   │   │   ├── layout/                   # UI layouts
│   │   │   │   ├── values/                   # Strings, colors
│   │   │   │   └── xml/                      # Configuration
│   │   │   │
│   │   │   ├── assets/                       # Model files
│   │   │   └── AndroidManifest.xml           # App config
│   │   │
│   │   └── build.gradle                      # App dependencies
│   │
│   ├── build.gradle                          # Project config
│   ├── settings.gradle                       # Module config
│   └── gradle.properties                     # Gradle settings
│
├── README.md                       # Main documentation
├── QUICKSTART.md                   # Quick start guide
├── HACKATHON.md                    # Hackathon submission
└── LICENSE                         # MIT License
```

## Code Architecture

### Android Application Flow

```kotlin
MainActivity
    ├─→ Load DeblurProcessor model
    ├─→ Request camera permissions
    └─→ Launch CameraActivity
            ├─→ Initialize CameraX
            ├─→ Capture image
            ├─→ Process with DeblurProcessor
            └─→ Navigate to ResultActivity
                    ├─→ Display before/after
                    ├─→ Save to gallery
                    └─→ Return to MainActivity
```

### Key Classes

#### DeblurProcessor.kt
```kotlin
class DeblurProcessor(context: Context) {
    // Load ExecuTorch model
    suspend fun loadModel(): Boolean
    
    // Process image (main API)
    suspend fun processImage(bitmap: Bitmap): Bitmap?
    
    // Cleanup
    fun release()
}
```

#### ImageUtils.kt
```kotlin
object ImageUtils {
    // Bitmap ↔ FloatArray conversion
    fun bitmapToFloatArray(bitmap: Bitmap): FloatArray
    fun floatArrayToBitmap(array: FloatArray, w: Int, h: Int): Bitmap
    
    // Image manipulation
    fun resizeBitmap(bitmap: Bitmap, w: Int, h: Int): Bitmap
    fun centerCropSquare(bitmap: Bitmap, size: Int): Bitmap
    
    // File operations
    fun saveBitmap(bitmap: Bitmap, file: File): Boolean
}
```

## Model Architecture

### NAFNet Mobile

```python
NAFNet(
    width=32,              # Base channel width
    middle_blk_num=4,      # Middle blocks
    enc_blk_nums=[1,1,2,4], # Encoder blocks per stage
    dec_blk_nums=[1,1,1,1]  # Decoder blocks per stage
)
```

**Parameters**: ~1.5M  
**Input**: (1, 3, 512, 512) - RGB image  
**Output**: (1, 3, 512, 512) - Deblurred RGB image

### Training Pipeline

1. **Data Augmentation**
   - Random crop (256×256)
   - Random flip (horizontal/vertical)
   - Color jittering

2. **Loss Function**
   - Charbonnier Loss (smooth L1)
   - SSIM loss (optional)

3. **Optimization**
   - AdamW optimizer
   - Cosine annealing scheduler
   - Learning rate: 1e-3 → 1e-6

4. **Training Schedule**
   - 50 epochs (minimum)
   - Batch size: 4
   - Gradient accumulation: 4

## Development Workflow

### Setting Up Development Environment

#### Python Environment
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows

# Install dependencies
cd model/
pip install -r requirements.txt
```

#### Android Environment
```bash
# Install Android Studio
# Download from: https://developer.android.com/studio

# Configure SDK
# In Android Studio: Tools → SDK Manager
# Install: Android SDK 24+ (API Level 24+)

# Set up local.properties
cd android/
cp local.properties.example local.properties
# Edit local.properties with your SDK path
```

### Building from Source

#### Train Model
```bash
# Option 1: Use Google Colab (recommended)
# Upload model/colab_training.ipynb to Colab
# Run all cells

# Option 2: Local training (requires GPU)
cd model/
python train_local.py  # Create this if needed
```

#### Export Model
```bash
cd model/
python model_export.py \
    --checkpoint best_nafnet_mobile.pth \
    --output deblur_model.pt \
    --quantize
```

#### Build Android App
```bash
cd android/

# Debug build
./gradlew assembleDebug

# Release build
./gradlew assembleRelease

# Install on device
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

### Testing

#### Unit Tests
```bash
cd android/
./gradlew test
```

#### Instrumentation Tests
```bash
cd android/
./gradlew connectedAndroidTest
```

#### Manual Testing Checklist
- [ ] App launches without crash
- [ ] Camera permission requested
- [ ] Camera preview shows
- [ ] Image capture works
- [ ] Processing completes (2-5s)
- [ ] Results display correctly
- [ ] Save to gallery works
- [ ] App handles rotation
- [ ] Works on different Android versions

### Debugging

#### Android Logs
```bash
# View all logs
adb logcat

# Filter FrameFix logs
adb logcat | grep FrameFix

# Filter by tag
adb logcat -s DeblurProcessor
```

#### Performance Profiling
```bash
# CPU profiling
adb shell am profile start com.framefix profile.trace
# Use the app
adb shell am profile stop com.framefix
adb pull /data/local/tmp/profile.trace

# Memory profiling
adb shell dumpsys meminfo com.framefix
```

#### Model Debugging
```python
# Test model export locally
import torch
model = torch.jit.load('model.pt')
input_tensor = torch.randn(1, 3, 512, 512)
output = model(input_tensor)
print(f"Output shape: {output.shape}")
```

## Performance Optimization

### Model Optimization

1. **Quantization**
   ```python
   quantized_model = torch.quantization.quantize_dynamic(
       model, {nn.Conv2d}, dtype=torch.qint8
   )
   ```

2. **Pruning** (advanced)
   ```python
   import torch.nn.utils.prune as prune
   prune.l1_unstructured(module, 'weight', amount=0.3)
   ```

3. **Knowledge Distillation**
   - Train larger teacher model
   - Distill to smaller student model

### Android Optimization

1. **Lazy Loading**
   ```kotlin
   // Load model on demand, not in onCreate
   private val deblurProcessor by lazy { DeblurProcessor(this) }
   ```

2. **Background Processing**
   ```kotlin
   lifecycleScope.launch(Dispatchers.Default) {
       val result = deblurProcessor.processImage(bitmap)
   }
   ```

3. **Memory Management**
   ```kotlin
   // Recycle bitmaps when done
   bitmap.recycle()
   System.gc()  // Hint to GC
   ```

## Common Issues and Solutions

### Issue: Model file not found
**Solution**: Verify model is in `android/app/src/main/assets/`

### Issue: Out of memory during inference
**Solution**: Reduce INPUT_SIZE in DeblurProcessor from 512 to 384

### Issue: Slow inference (>5 seconds)
**Solution**: 
- Apply INT8 quantization
- Enable NNAPI acceleration
- Reduce model complexity

### Issue: Build fails with missing dependencies
**Solution**: 
```bash
cd android/
./gradlew --refresh-dependencies
```

### Issue: Camera preview blank
**Solution**: Check camera permissions in AndroidManifest.xml

## Contributing

### Code Style

#### Kotlin
- Follow [Kotlin coding conventions](https://kotlinlang.org/docs/coding-conventions.html)
- Use meaningful variable names
- Add KDoc for public APIs

#### Python
- Follow PEP 8
- Use type hints
- Add docstrings

### Pull Request Process

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Commit Message Format
```
type(scope): subject

body

footer
```

Example:
```
feat(camera): add flash control

Add toggle button for camera flash in CameraActivity.
Persists flash state across app restarts.

Closes #123
```

## Resources

### Documentation
- [ExecuTorch Docs](https://pytorch.org/executorch/)
- [Android CameraX](https://developer.android.com/training/camerax)
- [Kotlin Coroutines](https://kotlinlang.org/docs/coroutines-overview.html)

### Papers
- NAFNet: [Simple Baselines for Image Restoration](https://arxiv.org/abs/2204.04676)
- GoPro Dataset: [Deep Multi-scale CNN for Dynamic Scene Deblurring](https://arxiv.org/abs/1612.02177)

### Tools
- [Android Studio](https://developer.android.com/studio)
- [Google Colab](https://colab.research.google.com)
- [Netron](https://netron.app) - Model visualization

## License

MIT License - see [LICENSE](LICENSE) for details.

---

**Need help?** Open an issue on GitHub or check the [README](README.md) for contact information.


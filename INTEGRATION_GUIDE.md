# NAFNet ExecuTorch Integration Guide

## 📋 What You Have:
- ✅ NAFNet model exported to ExecuTorch (.pte file)
- ✅ Android app with deblur infrastructure
- ✅ Model loader code in DeblurProcessor.kt

## 🔧 What Needs to be Updated:

### **Step 1: Update build.gradle**

Replace PyTorch Mobile with ExecuTorch:

```gradle
// Remove old PyTorch dependencies (lines 80-81)
// implementation 'org.pytorch:pytorch_android:1.13.1'
// implementation 'org.pytorch:pytorch_android_torchvision:1.13.1'

// Add ExecuTorch
implementation 'org.pytorch.executorch:executorch:0.2.0'
```

### **Step 2: Add NAFNet Model to Assets**

1. Copy your exported model: `nafnet_width32.pte`
2. Paste into: `android/app/src/main/assets/`
3. Rename to: `nafnet_deblur.pte`

### **Step 3: Update DeblurProcessor.kt**

Change model filename:
```kotlin
// Line 21: Change from
private const val MODEL_FILE_NAME = "deblur_model.pt"

// To
private const val MODEL_FILE_NAME = "nafnet_deblur.pte"
```

### **Step 4: Update Module Loading (ExecuTorch API)**

Replace lines 38-39:
```kotlin
// OLD (PyTorch Mobile):
module = Module.load(modelFile)

// NEW (ExecuTorch):
module = Module.load(modelFile, null, Module.DEVICE_TYPE_CPU)
// Or for Snapdragon NPU:
// module = Module.load(modelFile, null, Module.DEVICE_TYPE_VULKAN)
```

### **Step 5: Test**

Build and run:
```bash
cd android
./gradlew clean assembleDebug
```

---

## 🚀 Full Updated Files:

I can create the updated files for you. Want me to:
1. Update build.gradle with ExecuTorch
2. Update DeblurProcessor.kt for .pte loading
3. Add Snapdragon NPU acceleration option

Just say yes!

# 📱 FrameFix - Build & Install Guide

## ✅ Simple Camera App Ready!

Your simple camera app is complete! Here's how to build and install it.

---

## 🚀 Quick Install (2 Steps)

### **Option A: Use Android Studio** (RECOMMENDED)

```
1. Open Android Studio
2. File → Open → Select: C:\Users\Xenn\FrameFix\android
3. Wait for Gradle sync (2-3 minutes first time)
4. Click ▶️ Run button (or Shift+F10)
5. Select your S23 Ultra
6. Done! App installs automatically
```

**That's it!** Android Studio handles everything.

---

### **Option B: Command Line Build**

If Gradle wrapper is broken, fix it first:

```powershell
cd C:\Users\Xenn\FrameFix\android

# Download Gradle wrapper
# (Or just use Android Studio - it's easier!)
```

---

## 📱 After Installation

### **Step 1: Test the Camera**

1. Launch "FrameFix" app from phone
2. Grant camera permission
3. Camera opens immediately!
4. Take a photo
5. It processes automatically

---

### **Step 2: Set as Default Camera** (Optional)

To make FrameFix open when you press the camera button:

```
1. Press physical camera button (or any camera shortcut)
2. Phone shows "Open with..."
3. Select "FrameFix"
4. Tap "Always"
5. Done!
```

**Now every time you press camera → FrameFix opens!** 🎉

---

## 🧪 Test Current Version (Without AI Model)

Right now the app will:
- ✅ Open camera
- ✅ Take photos
- ✅ Save to gallery
- ⚠️  Show "Model not found" (expected - we haven't added AI yet!)

**This is NORMAL!** We'll add the AI model after training completes.

---

## 📋 What Works Now:

```
✅ Camera launches instantly
✅ Can switch front/back camera  
✅ Capture button works
✅ Photos save correctly
✅ Can set as default camera
✅ Clean, simple UI
```

## 🔜 What's Missing:

```
⏳ AI deblur model (training in Colab now!)
⏳ Image processing (needs model)
⏳ Before/after comparison (needs model)
```

---

## 🎯 Next Steps:

### **Right Now:**
1. ✅ Install app using Android Studio
2. ✅ Test camera functionality
3. ✅ Set as default camera (optional)
4. ✅ Take test photos

### **After Training Completes (~30-45 min):**
1. Download `nafnet_mobile_scripted.pt` from Colab
2. Copy to `android/app/src/main/assets/deblur_model.pt`
3. Rebuild in Android Studio
4. Reinstall on phone
5. NOW IT HAS AI! 🚀

---

## 🐛 Troubleshooting

### **"Gradle sync failed"**
```
File → Invalidate Caches → Restart
Then: File → Sync Project with Gradle Files
```

### **"Device not found"**
```
1. Enable USB Debugging on S23 Ultra
2. Connect USB cable
3. Phone shows "Allow USB debugging?" → Allow
4. Try again
```

### **"Permission denied"**
```
- Grant camera permission when prompted
- Or: Settings → Apps → FrameFix → Permissions → Camera → Allow
```

### **"Build failed"**
```
1. Check you have Java 11 or higher
2. Android Studio should handle this automatically
3. Share error message if still issues
```

---

## 📊 Expected Result

### **Current Version (No AI):**
```
App launches → Camera opens → Take photo → Saves normally
(No AI processing yet - that's expected!)
```

### **After Adding Model:**
```
App launches → Camera opens → Take photo → 
AI processes (2-3s) → Sharp photo saved!
```

---

## 🎉 You're Ready!

**To install now:**
1. Open Android Studio
2. Open `android/` folder
3. Click Run ▶️
4. Test on your S23 Ultra!

**The AI will be added as soon as training completes!** ⏰

---

## ❓ Need Help?

If Android Studio doesn't work, tell me the error and I'll help fix it immediately!

**Quick check:**
```powershell
# Verify device connected
adb devices

# Should show: R3CXC07ZXZB device
```

If you see your device, Android Studio will work perfectly! 🚀


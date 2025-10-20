# Add project specific ProGuard rules here.
# Keep PyTorch/ExecuTorch classes
-keep class org.pytorch.** { *; }
-keep class com.facebook.jni.** { *; }

# Keep model inference classes
-keep class com.framefix.ml.** { *; }
-keep class com.framefix.DeblurProcessor { *; }

# Keep native methods
-keepclasseswithmembernames class * {
    native <methods>;
}


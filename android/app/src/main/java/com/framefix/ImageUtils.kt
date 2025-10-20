package com.framefix

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Matrix
import androidx.exifinterface.media.ExifInterface
import java.io.File
import java.io.FileOutputStream
import java.io.IOException

/**
 * Utility class for image preprocessing and postprocessing
 */
object ImageUtils {

    /**
     * Load bitmap from file path
     */
    fun loadBitmap(filePath: String): Bitmap? {
        return try {
            val bitmap = BitmapFactory.decodeFile(filePath)
            // Correct orientation based on EXIF data
            correctBitmapOrientation(bitmap, filePath)
        } catch (e: Exception) {
            e.printStackTrace()
            null
        }
    }

    /**
     * Correct bitmap orientation based on EXIF data
     */
    private fun correctBitmapOrientation(bitmap: Bitmap, filePath: String): Bitmap {
        return try {
            val exif = ExifInterface(filePath)
            val orientation = exif.getAttributeInt(
                ExifInterface.TAG_ORIENTATION,
                ExifInterface.ORIENTATION_NORMAL
            )

            val matrix = Matrix()
            when (orientation) {
                ExifInterface.ORIENTATION_ROTATE_90 -> matrix.postRotate(90f)
                ExifInterface.ORIENTATION_ROTATE_180 -> matrix.postRotate(180f)
                ExifInterface.ORIENTATION_ROTATE_270 -> matrix.postRotate(270f)
                ExifInterface.ORIENTATION_FLIP_HORIZONTAL -> matrix.postScale(-1f, 1f)
                ExifInterface.ORIENTATION_FLIP_VERTICAL -> matrix.postScale(1f, -1f)
            }

            if (!matrix.isIdentity) {
                Bitmap.createBitmap(bitmap, 0, 0, bitmap.width, bitmap.height, matrix, true)
            } else {
                bitmap
            }
        } catch (e: IOException) {
            bitmap
        }
    }

    /**
     * Resize bitmap to target size while maintaining aspect ratio
     */
    fun resizeBitmap(bitmap: Bitmap, targetWidth: Int, targetHeight: Int): Bitmap {
        val width = bitmap.width
        val height = bitmap.height

        val aspectRatio = width.toFloat() / height.toFloat()
        val targetAspectRatio = targetWidth.toFloat() / targetHeight.toFloat()

        var newWidth: Int
        var newHeight: Int

        if (aspectRatio > targetAspectRatio) {
            newWidth = targetWidth
            newHeight = (targetWidth / aspectRatio).toInt()
        } else {
            newHeight = targetHeight
            newWidth = (targetHeight * aspectRatio).toInt()
        }

        return Bitmap.createScaledBitmap(bitmap, newWidth, newHeight, true)
    }

    /**
     * Center crop bitmap to square
     */
    fun centerCropSquare(bitmap: Bitmap, size: Int): Bitmap {
        val width = bitmap.width
        val height = bitmap.height

        val cropSize = minOf(width, height)
        val x = (width - cropSize) / 2
        val y = (height - cropSize) / 2

        val croppedBitmap = Bitmap.createBitmap(bitmap, x, y, cropSize, cropSize)
        return Bitmap.createScaledBitmap(croppedBitmap, size, size, true)
    }

    /**
     * Convert bitmap to float array for model input
     * Normalizes pixel values to [0, 1] range
     */
    fun bitmapToFloatArray(bitmap: Bitmap): FloatArray {
        val width = bitmap.width
        val height = bitmap.height
        val pixels = IntArray(width * height)
        bitmap.getPixels(pixels, 0, width, 0, 0, width, height)

        // RGB channels: 3 * width * height
        val floatArray = FloatArray(3 * width * height)
        var index = 0

        // Convert to CHW format (Channel, Height, Width)
        // Red channel
        for (i in pixels.indices) {
            floatArray[index++] = ((pixels[i] shr 16) and 0xFF) / 255.0f
        }
        // Green channel
        for (i in pixels.indices) {
            floatArray[index++] = ((pixels[i] shr 8) and 0xFF) / 255.0f
        }
        // Blue channel
        for (i in pixels.indices) {
            floatArray[index++] = (pixels[i] and 0xFF) / 255.0f
        }

        return floatArray
    }

    /**
     * Convert float array back to bitmap
     */
    fun floatArrayToBitmap(floatArray: FloatArray, width: Int, height: Int): Bitmap {
        val pixels = IntArray(width * height)
        val channelSize = width * height

        for (i in 0 until width * height) {
            val r = (floatArray[i].coerceIn(0f, 1f) * 255).toInt()
            val g = (floatArray[i + channelSize].coerceIn(0f, 1f) * 255).toInt()
            val b = (floatArray[i + 2 * channelSize].coerceIn(0f, 1f) * 255).toInt()

            pixels[i] = (0xFF shl 24) or (r shl 16) or (g shl 8) or b
        }

        val bitmap = Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888)
        bitmap.setPixels(pixels, 0, width, 0, 0, width, height)
        return bitmap
    }

    /**
     * Save bitmap to file
     */
    fun saveBitmap(bitmap: Bitmap, file: File, quality: Int = 95): Boolean {
        return try {
            FileOutputStream(file).use { out ->
                bitmap.compress(Bitmap.CompressFormat.JPEG, quality, out)
            }
            true
        } catch (e: IOException) {
            e.printStackTrace()
            false
        }
    }

    /**
     * Calculate optimal size that fits within max dimension
     */
    fun calculateInSampleSize(
        width: Int,
        height: Int,
        maxDimension: Int
    ): Int {
        var inSampleSize = 1
        val maxSize = maxOf(width, height)

        if (maxSize > maxDimension) {
            val halfSize = maxSize / 2
            while (halfSize / inSampleSize >= maxDimension) {
                inSampleSize *= 2
            }
        }

        return inSampleSize
    }

    /**
     * Create a copy of bitmap
     */
    fun copyBitmap(source: Bitmap): Bitmap {
        return source.copy(source.config, true)
    }

    /**
     * Get file size in MB
     */
    fun getFileSizeMB(file: File): Double {
        return file.length() / (1024.0 * 1024.0)
    }
}


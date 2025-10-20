package com.framefix

import android.content.ContentValues
import android.content.Intent
import android.os.Build
import android.os.Bundle
import android.provider.MediaStore
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import com.bumptech.glide.Glide
import com.framefix.databinding.ActivityResultBinding
import java.io.File

/**
 * ResultActivity - Displays before/after comparison and allows saving
 */
class ResultActivity : AppCompatActivity() {

    private lateinit var binding: ActivityResultBinding
    private var originalPath: String? = null
    private var processedPath: String? = null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityResultBinding.inflate(layoutInflater)
        setContentView(binding.root)

        originalPath = intent.getStringExtra(EXTRA_ORIGINAL_PATH)
        processedPath = intent.getStringExtra(EXTRA_PROCESSED_PATH)

        setupViews()
        loadImages()
    }

    private fun setupViews() {
        binding.btnBack.setOnClickListener {
            finish()
        }

        binding.btnSave.setOnClickListener {
            saveToGallery()
        }

        binding.btnRetake.setOnClickListener {
            finish()
        }
    }

    private fun loadImages() {
        // Load original (before) image
        originalPath?.let { path ->
            Glide.with(this)
                .load(File(path))
                .into(binding.ivBefore)
        }

        // Load processed (after) image
        processedPath?.let { path ->
            Glide.with(this)
                .load(File(path))
                .into(binding.ivAfter)
        }
    }

    private fun saveToGallery() {
        val processedFile = File(processedPath ?: return)

        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                // Use MediaStore for Android 10+
                val contentValues = ContentValues().apply {
                    put(MediaStore.MediaColumns.DISPLAY_NAME, processedFile.name)
                    put(MediaStore.MediaColumns.MIME_TYPE, "image/jpeg")
                    put(MediaStore.MediaColumns.RELATIVE_PATH, "Pictures/FrameFix")
                }

                val uri = contentResolver.insert(
                    MediaStore.Images.Media.EXTERNAL_CONTENT_URI,
                    contentValues
                )

                uri?.let {
                    contentResolver.openOutputStream(it)?.use { outputStream ->
                        processedFile.inputStream().use { inputStream ->
                            inputStream.copyTo(outputStream)
                        }
                    }
                }
            } else {
                // For older Android versions
                val bitmap = ImageUtils.loadBitmap(processedPath!!)
                if (bitmap != null) {
                    MediaStore.Images.Media.insertImage(
                        contentResolver,
                        bitmap,
                        processedFile.name,
                        "Deblurred by FrameFix"
                    )
                }
            }

            Toast.makeText(this, R.string.image_saved, Toast.LENGTH_SHORT).show()
            
            // Return to main activity
            val intent = Intent(this, MainActivity::class.java).apply {
                flags = Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_NEW_TASK
            }
            startActivity(intent)
            finish()
            
        } catch (e: Exception) {
            e.printStackTrace()
            Toast.makeText(this, R.string.save_error, Toast.LENGTH_SHORT).show()
        }
    }

    companion object {
        const val EXTRA_ORIGINAL_PATH = "original_path"
        const val EXTRA_PROCESSED_PATH = "processed_path"
    }
}


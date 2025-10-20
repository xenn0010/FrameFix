package com.framefix

import android.Manifest
import android.content.Intent
import android.os.Bundle
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import com.permissionx.guolindev.PermissionX

/**
 * MainActivity - Simple camera launcher
 * Directly opens camera when launched
 */
class MainActivity : AppCompatActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        
        // Check if launched from camera intent
        val isCameraIntent = intent?.action == "android.media.action.IMAGE_CAPTURE"
        
        // Request camera permission and launch
        requestCameraPermission()
    }

    private fun requestCameraPermission() {
        PermissionX.init(this)
            .permissions(Manifest.permission.CAMERA)
            .onExplainRequestReason { scope, deniedList ->
                scope.showRequestReasonDialog(
                    deniedList,
                    "Camera permission is required to take photos",
                    "OK",
                    "Cancel"
                )
            }
            .request { allGranted, _, _ ->
                if (allGranted) {
                    openCamera()
                } else {
                    Toast.makeText(
                        this,
                        "Camera permission denied",
                        Toast.LENGTH_SHORT
                    ).show()
                    finish()
                }
            }
    }

    private fun openCamera() {
        val intent = Intent(this, CameraActivity::class.java)
        startActivity(intent)
        finish() // Close MainActivity after launching camera
    }

    companion object {
        const val TAG = "MainActivity"
    }
}


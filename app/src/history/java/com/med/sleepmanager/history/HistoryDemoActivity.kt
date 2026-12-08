package com.med.sleepmanager.history

import android.annotation.SuppressLint
import android.app.Activity
import android.graphics.Color
import android.os.Bundle
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import androidx.core.view.ViewCompat
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.doOnAttach

/** Offline, simulated dashboard. Never starts automation or writes recorded history. */
class HistoryDemoActivity : Activity() {
    private lateinit var demo: WebView

    @SuppressLint("SetJavaScriptEnabled") // Only our bundled, network-blocked prototype is loaded.
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val background = Color.rgb(16, 21, 29)
        val root = FrameLayout(this).apply { setBackgroundColor(background) }
        WindowCompat.setDecorFitsSystemWindows(window, false)
        // API 35 does not create the decor view in setDecorFitsSystemWindows.
        // Wait for attachment before requesting its insets controller.
        root.doOnAttach {
            WindowCompat.getInsetsController(window, it).apply {
                isAppearanceLightStatusBars = false
                isAppearanceLightNavigationBars = false
            }
        }
        ViewCompat.setOnApplyWindowInsetsListener(root) { view, insets ->
            val bars = insets.getInsets(
                WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout()
            )
            view.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            insets
        }
        demo = WebView(this).apply {
            setBackgroundColor(background)
            settings.javaScriptEnabled = true
            settings.allowFileAccess = false
            settings.allowContentAccess = false
            settings.blockNetworkLoads = true
            webViewClient = object : WebViewClient() {
                override fun shouldOverrideUrlLoading(
                    view: WebView?, request: WebResourceRequest?
                ): Boolean = true
            }
        }
        root.addView(demo, FrameLayout.LayoutParams(-1, -1))
        setContentView(root)
        val html = assets.open("history-demo.html").bufferedReader().use { it.readText() }
        demo.loadDataWithBaseURL("https://demo.sleepmanager.invalid/", html, "text/html", "UTF-8", null)
    }

    override fun onPause() {
        demo.onPause()
        super.onPause()
    }

    override fun onResume() {
        super.onResume()
        demo.onResume()
    }

    override fun onDestroy() {
        demo.destroy()
        super.onDestroy()
    }
}

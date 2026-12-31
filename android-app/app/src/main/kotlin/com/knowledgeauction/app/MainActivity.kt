package com.knowledgeauction.app

import android.app.Activity
import android.annotation.SuppressLint
import android.graphics.Color
import android.os.Bundle
import android.view.ViewGroup
import android.view.WindowManager
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import androidx.activity.ComponentActivity
import androidx.activity.OnBackPressedCallback
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color as ComposeColor
import androidx.compose.ui.viewinterop.AndroidView
import com.knowledgeauction.app.data.MobileDatabase

class MainActivity : ComponentActivity() {

  private var webViewRef: WebView? = null

  @SuppressLint("SetJavaScriptEnabled")
  override fun onCreate(savedInstanceState: Bundle?) {
    super.onCreate(savedInstanceState)

    enableEdgeToEdge(
      statusBarStyle = SystemBarStyle.dark(Color.parseColor("#070B14")),
      navigationBarStyle = SystemBarStyle.dark(Color.parseColor("#070B14")),
    )
    window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)

    val mobileDb = MobileDatabase(applicationContext, onMinimize = { moveTaskToBack(true) })

    onBackPressedDispatcher.addCallback(
      this,
      object : OnBackPressedCallback(true) {
        override fun handleOnBackPressed() {
          val wv = webViewRef
          if (wv != null) {
            wv.evaluateJavascript("window.dispatchEvent(new CustomEvent('android-back'));", null)
          } else {
            moveTaskToBack(true)
          }
        }
      },
    )

    setContent {
      Box(
        modifier = Modifier
          .fillMaxSize()
          .background(ComposeColor(0xFF070B14))
          .windowInsetsPadding(WindowInsets.safeDrawing),
      ) {
        AndroidView(
          modifier = Modifier.fillMaxSize(),
          factory = { ctx ->
            WebView(ctx).apply {
              layoutParams = ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT,
              )
              setBackgroundColor(Color.parseColor("#070B14"))
              settings.javaScriptEnabled = true
              settings.domStorageEnabled = true
              settings.allowFileAccess = false
              settings.allowContentAccess = false
              settings.mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
              settings.textZoom = 100

              addJavascriptInterface(mobileDb, "AndroidDb")

              webViewClient = object : WebViewClient() {
                override fun shouldInterceptRequest(
                  view: WebView?,
                  request: WebResourceRequest,
                ): WebResourceResponse? {
                  val url = request.url
                  if (url.host != "knowledgeauction.local") {
                    return super.shouldInterceptRequest(view, request)
                  }
                  val rawPath = url.path?.trimStart('/').orEmpty()
                  val assetPath = if (rawPath.isEmpty()) "web/index.html" else "web/$rawPath"
                  return try {
                    val stream = ctx.assets.open(assetPath)
                    WebResourceResponse(guessMimeType(assetPath), "UTF-8", stream)
                  } catch (_: Exception) {
                    // Fallback to index.html for SPA routes
                    try {
                      val fallback = ctx.assets.open("web/index.html")
                      WebResourceResponse("text/html", "UTF-8", fallback)
                    } catch (_: Exception) {
                      null
                    }
                  }
                }
              }

              loadUrl("https://knowledgeauction.local/")
              webViewRef = this
            }
          },
        )
      }
    }
  }

  override fun onPause() {
    super.onPause()
    webViewRef?.evaluateJavascript("window.dispatchEvent(new CustomEvent('android-pause'));", null)
  }

  private fun guessMimeType(path: String): String =
    when {
      path.endsWith(".html") -> "text/html"
      path.endsWith(".js") || path.endsWith(".mjs") -> "application/javascript"
      path.endsWith(".css") -> "text/css"
      path.endsWith(".svg") -> "image/svg+xml"
      path.endsWith(".png") -> "image/png"
      path.endsWith(".json") || path.endsWith(".webmanifest") -> "application/json"
      path.endsWith(".woff2") -> "font/woff2"
      else -> "application/octet-stream"
    }
}

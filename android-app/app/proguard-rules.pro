# Keep @JavascriptInterface methods exposed to the WebView React UI
-keepattributes *Annotation*
-keepclassmembers class * {
    @android.webkit.JavascriptInterface <methods>;
}
-keep class com.knowledgeauction.app.data.MobileDatabase {
    public *;
}

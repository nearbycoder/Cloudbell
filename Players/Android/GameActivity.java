package com.nearbycoder.cloudbell;

import android.app.Activity;
import android.os.Bundle;
import android.view.View;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.IOException;
import java.io.InputStream;

public final class GameActivity extends Activity {
    private WebView game;

    private static String mimeType(String name) {
        if (name.endsWith(".wasm")) return "application/wasm";
        if (name.endsWith(".js")) return "text/javascript";
        if (name.endsWith(".css")) return "text/css";
        if (name.endsWith(".ttf")) return "font/ttf";
        if (name.endsWith(".mp3")) return "audio/mpeg";
        if (name.endsWith(".jpg")) return "image/jpeg";
        if (name.endsWith(".svg")) return "image/svg+xml";
        if (name.endsWith(".html")) return "text/html";
        if (name.endsWith(".json")) return "application/json";
        if (name.endsWith(".wav")) return "audio/wav";
        if (name.endsWith(".png")) return "image/png";
        return "application/octet-stream";
    }

    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        game = new WebView(this);
        WebSettings settings = game.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMediaPlaybackRequiresUserGesture(false);
        game.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return true;
            }

            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                String path = request.getUrl().getPath();
                if (!"appassets.androidplatform.net".equals(request.getUrl().getHost())
                    || path == null || path.contains("..") || !path.startsWith("/play/")) return null;
                try {
                    InputStream stream = getAssets().open(path.substring(1));
                    return new WebResourceResponse(mimeType(path), null, stream);
                } catch (IOException missing) {
                    return new WebResourceResponse("text/plain", "UTF-8", null);
                }
            }
        });
        setContentView(game);
        game.loadUrl("https://appassets.androidplatform.net/play/index.html");
    }

    @Override public void onWindowFocusChanged(boolean focused) {
        super.onWindowFocusChanged(focused);
        if (focused) game.setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY |
            View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION);
    }

    @Override protected void onPause() {
        game.onPause();
        game.pauseTimers();
        super.onPause();
    }

    @Override protected void onResume() {
        super.onResume();
        game.resumeTimers();
        game.onResume();
    }
}

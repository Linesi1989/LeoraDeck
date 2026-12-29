package org.leoraos.leoradeck;

import android.app.Activity;
import android.app.Dialog;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.ViewGroup;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.WebChromeClient;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.widget.Button;
import android.widget.FrameLayout;

final class QrScannerDialog extends Dialog {
    interface OnScanListener {
        void onScanned(String text);
        void onFallbackMessage(String msg);
    }

    private final WebView camWeb;

    QrScannerDialog(Activity owner, OnScanListener listener) {
        super(owner, android.R.style.Theme_Black_NoTitleBar_Fullscreen);

        FrameLayout root = new FrameLayout(owner);
        root.setBackgroundColor(Color.BLACK);

        camWeb = new WebView(owner);
        camWeb.setBackgroundColor(Color.BLACK);
        WebSettings s = camWeb.getSettings();
        s.setJavaScriptEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setDomStorageEnabled(true);

        camWeb.setWebChromeClient(new WebChromeClient() {
            @Override
            public void onPermissionRequest(PermissionRequest request) {
                if (Build.VERSION.SDK_INT >= 21) {
                    owner.runOnUiThread(() -> request.grant(request.getResources()));
                }
            }
        });

        camWeb.addJavascriptInterface(new Object() {
            @JavascriptInterface
            public void onQr(String value) {
                owner.runOnUiThread(() -> {
                    dismiss();
                    listener.onScanned(value);
                });
            }

            @JavascriptInterface
            public void onError(String msg) {
                owner.runOnUiThread(() -> {
                    dismiss();
                    listener.onFallbackMessage(msg);
                });
            }
        }, "LeoraQR");

        root.addView(camWeb, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT
        ));

        Button close = new Button(owner);
        close.setText("✕ Cerrar cámara");
        close.setTextColor(Color.WHITE);
        close.setAllCaps(false);
        close.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(Color.parseColor("#CC0F172A"));
        bg.setCornerRadius(28f);
        bg.setStroke(1, Color.parseColor("#66FFFFFF"));
        close.setBackground(bg);
        close.setPadding(28, 14, 28, 14);
        close.setOnClickListener(v -> dismiss());
        FrameLayout.LayoutParams clp = new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT,
                ViewGroup.LayoutParams.WRAP_CONTENT,
                Gravity.TOP | Gravity.END
        );
        clp.setMargins(0, 22, 24, 0);
        root.addView(close, clp);

        setContentView(root);
        camWeb.loadDataWithBaseURL("https://leoradeck.local/", SCANNER_HTML, "text/html", "UTF-8", null);
    }

    @Override
    public void dismiss() {
        try {
            camWeb.loadUrl("about:blank");
            camWeb.destroy();
        } catch (Exception ignored) {
        }
        super.dismiss();
    }

    private static final String SCANNER_HTML = ""
            + "<!doctype html><html><head><meta charset='utf-8'>"
            + "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            + "<style>"
            + "html,body{margin:0;padding:0;width:100%;height:100%;background:#000;overflow:hidden;font-family:sans-serif;color:#fff;}"
            + "video{position:fixed;inset:0;width:100%;height:100%;object-fit:cover;}"
            + ".frame{position:fixed;left:50%;top:50%;transform:translate(-50%,-50%);width:220px;height:220px;"
            + "border:3px solid #38BDF8;border-radius:24px;box-shadow:0 0 0 9999px rgba(0,0,0,0.52);}"
            + ".hint{position:fixed;bottom:18px;left:0;right:0;text-align:center;font-size:14px;font-weight:700;text-shadow:0 2px 8px #000;}"
            + "</style></head><body>"
            + "<video id='v' autoplay playsinline muted></video>"
            + "<div class='frame'></div>"
            + "<div class='hint' id='h'>Apunta al código QR de LeoraDeck en tu PC…</div>"
            + "<script>"
            + "(async function(){"
            + "  try{"
            + "    if(!('BarcodeDetector' in window)){"
            + "      LeoraQR.onError('Tu WebView no soporta escáner integrado: escanea el QR con la cámara del celular o usa Buscar LeoraPC.');"
            + "      return;"
            + "    }"
            + "    const det = new BarcodeDetector({formats:['qr_code']});"
            + "    const stream = await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'}},audio:false});"
            + "    const v = document.getElementById('v');"
            + "    v.srcObject = stream;"
            + "    await v.play();"
            + "    let done = false;"
            + "    async function tick(){"
            + "      if(done) return;"
            + "      try{"
            + "        const codes = await det.detect(v);"
            + "        if(codes && codes.length && codes[0].rawValue){"
            + "          done = true;"
            + "          stream.getTracks().forEach(t => t.stop());"
            + "          LeoraQR.onQr(codes[0].rawValue);"
            + "          return;"
            + "        }"
            + "      }catch(e){}"
            + "      setTimeout(tick, 220);"
            + "    }"
            + "    tick();"
            + "  }catch(err){"
            + "    LeoraQR.onError('No se pudo abrir la cámara (' + (err && err.message || err) + '). Usa Buscar LeoraPC.');"
            + "  }"
            + "})();"
            + "</script></body></html>";
}

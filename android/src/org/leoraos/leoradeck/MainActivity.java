package org.leoraos.leoradeck;

import android.Manifest;
import android.app.Activity;
import android.content.ClipboardManager;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.text.InputType;
import android.util.TypedValue;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

public class MainActivity extends Activity {
    private static final String PREFS = "leoradeck_prefs";
    private static final String KEY_URL = "deck_url";
    private static final int REQ_CAM = 4102;

    private SharedPreferences prefs;
    private WebView webView;
    private View setupOverlay;
    private EditText urlInput;
    private TextView statusTxt;
    private boolean pageFailed = false;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        prefs = getSharedPreferences(PREFS, MODE_PRIVATE);

        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(Color.parseColor("#05070E"));

        webView = buildWebView();
        root.addView(webView, new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT
        ));

        Button cfgChip = new Button(this);
        cfgChip.setText("⚙");
        cfgChip.setTextColor(Color.parseColor("#E2E8F0"));
        cfgChip.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14);
        cfgChip.setAlpha(0.45f);
        GradientDrawable chipBg = new GradientDrawable();
        chipBg.setColor(Color.parseColor("#CC0F172A"));
        chipBg.setCornerRadius(dp(18));
        chipBg.setStroke(1, Color.parseColor("#55FFFFFF"));
        cfgChip.setBackground(chipBg);
        cfgChip.setOnClickListener(v -> showSetup("Escanea el QR de tu PC, busca por Wi-Fi o conecta por USB"));
        FrameLayout.LayoutParams chipLp = new FrameLayout.LayoutParams(dp(44), dp(36), Gravity.BOTTOM | Gravity.START);
        chipLp.setMargins(dp(10), 0, 0, dp(10));
        root.addView(cfgChip, chipLp);

        setupOverlay = buildSetupOverlay();
        root.addView(setupOverlay, new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT,
                FrameLayout.LayoutParams.MATCH_PARENT
        ));

        setContentView(root);
        applyImmersive();
        bootstrapConnection(getIntent());
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        String incoming = extractIntentUrl(intent);
        if (!incoming.isEmpty()) connectTo(incoming);
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) applyImmersive();
    }

    @Override
    public void onRequestPermissionsResult(int requestCode, String[] permissions, int[] grantResults) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults);
        if (requestCode == REQ_CAM) {
            if (grantResults.length > 0 && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                launchQrScanner();
            } else {
                showSetup("Permiso de cámara denegado. Usa «🔍 Buscar LeoraPC» o pega la URL.");
            }
        }
    }

    private void bootstrapConnection(Intent intent) {
        String incoming = extractIntentUrl(intent);
        if (!incoming.isEmpty()) {
            connectTo(incoming);
            return;
        }
        String saved = prefs.getString(KEY_URL, "");
        if (saved != null && !saved.isEmpty() && !saved.contains(":8787")) {
            showSetup("Reconectando con tu LeoraPC…");
            new Thread(() -> {
                if (LanDiscovery.isEndpointReachable(saved, 900)) {
                    runOnUiThread(() -> connectTo(saved));
                } else {
                    autoDiscoverPc();
                }
            }).start();
        } else {
            autoDiscoverPc();
        }
    }

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }

    private void applyImmersive() {
        View decor = getWindow().getDecorView();
        decor.setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                        | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                        | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                        | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_FULLSCREEN
        );
    }

    private String extractIntentUrl(Intent intent) {
        if (intent == null || intent.getData() == null) return "";
        Uri data = intent.getData();
        String scheme = data.getScheme();
        if ("leoradeck".equalsIgnoreCase(scheme)) {
            String u = data.getQueryParameter("url");
            return u != null ? u.trim() : "";
        }
        if ("http".equalsIgnoreCase(scheme) || "https".equalsIgnoreCase(scheme)) {
            return data.toString().trim();
        }
        return "";
    }

    private WebView buildWebView() {
        WebView wv = new WebView(this);
        wv.setBackgroundColor(Color.parseColor("#05070E"));
        WebSettings s = wv.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setMediaPlaybackRequiresUserGesture(false);
        wv.setWebChromeClient(new WebChromeClient());
        wv.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageStarted(WebView view, String url, Bitmap favicon) {
                pageFailed = false;
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                if (!pageFailed && url != null && url.startsWith("http")) {
                    setupOverlay.setVisibility(View.GONE);
                }
            }

            @Override
            public void onReceivedError(WebView view, WebResourceRequest req, WebResourceError err) {
                if (Build.VERSION.SDK_INT >= 23 && req != null && req.isForMainFrame()) {
                    pageFailed = true;
                    view.loadUrl("about:blank");
                    showSetup("No respondió el servidor. Pulsa «📷 Escanear QR» o «🔍 Buscar LeoraPC».");
                }
            }

            @SuppressWarnings("deprecation")
            @Override
            public void onReceivedError(WebView view, int errorCode, String description, String failingUrl) {
                if (Build.VERSION.SDK_INT < 23) {
                    pageFailed = true;
                    view.loadUrl("about:blank");
                    showSetup("Sin conexión con el PC. Pulsa «📷 Escanear QR» o «🔍 Buscar LeoraPC».");
                }
            }
        });
        return wv;
    }

    private View buildSetupOverlay() {
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setBackgroundColor(Color.parseColor("#F505070E"));

        LinearLayout wrap = new LinearLayout(this);
        wrap.setOrientation(LinearLayout.VERTICAL);
        wrap.setGravity(Gravity.CENTER);
        wrap.setPadding(dp(24), dp(14), dp(24), dp(14));

        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(20), dp(16), dp(20), dp(16));
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(Color.parseColor("#111827"));
        bg.setCornerRadius(dp(18));
        bg.setStroke(dp(1), Color.parseColor("#38BDF8"));
        card.setBackground(bg);

        TextView title = new TextView(this);
        title.setText("⚡ Leora Deck · Consola Horizontal");
        title.setTextColor(Color.WHITE);
        title.setTextSize(TypedValue.COMPLEX_UNIT_SP, 19);
        card.addView(title);

        statusTxt = new TextView(this);
        statusTxt.setText("Conecta por QR, Wi-Fi automático o USB (puerto 8766)");
        statusTxt.setTextColor(Color.parseColor("#94A3B8"));
        statusTxt.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13);
        statusTxt.setPadding(0, dp(6), 0, dp(12));
        card.addView(statusTxt);

        LinearLayout inputRow = new LinearLayout(this);
        inputRow.setOrientation(LinearLayout.HORIZONTAL);
        inputRow.setGravity(Gravity.CENTER_VERTICAL);

        urlInput = new EditText(this);
        urlInput.setHint("http://192.168.1.x:8766/?token=...");
        urlInput.setHintTextColor(Color.parseColor("#64748B"));
        urlInput.setTextColor(Color.WHITE);
        urlInput.setSingleLine(true);
        urlInput.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_URI);
        urlInput.setText(prefs.getString(KEY_URL, ""));
        GradientDrawable inBg = new GradientDrawable();
        inBg.setColor(Color.parseColor("#0B1120"));
        inBg.setCornerRadius(dp(10));
        inBg.setStroke(1, Color.parseColor("#475569"));
        urlInput.setBackground(inBg);
        urlInput.setPadding(dp(14), dp(10), dp(14), dp(10));
        LinearLayout.LayoutParams inLp = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
        inLp.setMargins(0, 0, dp(8), 0);
        inputRow.addView(urlInput, inLp);

        Button btnPaste = makePillButton("📋 Pegar", "#334155");
        btnPaste.setOnClickListener(v -> pasteFromClipboard());
        inputRow.addView(btnPaste);
        card.addView(inputRow);

        LinearLayout row = new LinearLayout(this);
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setPadding(0, dp(14), 0, 0);

        Button btnQr = makePillButton("📷 Escanear QR", "#0A84FF");
        btnQr.setOnClickListener(v -> openQrWithPermission());
        row.addView(btnQr, weightLp(1.1f, true));

        Button btnScan = makePillButton("🔍 Buscar PC", "#6366F1");
        btnScan.setOnClickListener(v -> autoDiscoverPc());
        row.addView(btnScan, weightLp(1.0f, true));

        Button btnUsb = makePillButton("🔌 USB", "#10B981");
        btnUsb.setOnClickListener(v -> probeAndConnectHost(LanDiscovery.USB_HOST));
        row.addView(btnUsb, weightLp(0.75f, true));

        Button btnConn = makePillButton("Conectar", "#475569");
        btnConn.setOnClickListener(v -> connectTo(urlInput.getText().toString()));
        row.addView(btnConn, weightLp(0.8f, false));

        card.addView(row);
        wrap.addView(card, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT,
                LinearLayout.LayoutParams.WRAP_CONTENT
        ));
        scroll.addView(wrap);
        return scroll;
    }

    private LinearLayout.LayoutParams weightLp(float weight, boolean rightMargin) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, weight);
        if (rightMargin) lp.setMargins(0, 0, dp(8), 0);
        return lp;
    }

    private Button makePillButton(String text, String hexColor) {
        Button b = new Button(this);
        b.setText(text);
        b.setTextColor(Color.WHITE);
        b.setAllCaps(false);
        b.setTextSize(TypedValue.COMPLEX_UNIT_SP, 13);
        GradientDrawable d = new GradientDrawable();
        d.setColor(Color.parseColor(hexColor));
        d.setCornerRadius(dp(12));
        b.setBackground(d);
        b.setPadding(dp(10), dp(10), dp(10), dp(10));
        return b;
    }

    private void pasteFromClipboard() {
        ClipboardManager cm = (ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE);
        if (cm != null && cm.hasPrimaryClip() && cm.getPrimaryClip() != null && cm.getPrimaryClip().getItemCount() > 0) {
            CharSequence txt = cm.getPrimaryClip().getItemAt(0).coerceToText(this);
            if (txt != null && txt.length() > 0) {
                urlInput.setText(txt.toString().trim());
                connectTo(txt.toString().trim());
                return;
            }
        }
        showSetup("El portapapeles está vacío.");
    }

    private void openQrWithPermission() {
        if (Build.VERSION.SDK_INT >= 23 && checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{Manifest.permission.CAMERA}, REQ_CAM);
            return;
        }
        launchQrScanner();
    }

    private void launchQrScanner() {
        new QrScannerDialog(this, new QrScannerDialog.OnScanListener() {
            @Override
            public void onScanned(String text) {
                connectTo(text);
            }

            @Override
            public void onFallbackMessage(String msg) {
                showSetup(msg);
            }
        }).show();
    }

    private void showSetup(String msg) {
        runOnUiThread(() -> {
            statusTxt.setText(msg);
            setupOverlay.setVisibility(View.VISIBLE);
        });
    }

    private void probeAndConnectHost(String host) {
        showSetup("Conectando a " + host + ":" + LanDiscovery.DECK_PORT + "…");
        new Thread(() -> {
            String url = LanDiscovery.probeHost(host, LanDiscovery.DECK_PORT, 1200);
            if (url != null) {
                runOnUiThread(() -> connectTo(url));
            } else {
                showSetup("No respondió LeoraDeck en " + host + ":8766. Activa LeoraDeck en tu PC o usa 📷 Escanear QR.");
            }
        }).start();
    }

    private void autoDiscoverPc() {
        showSetup("Buscando tu LeoraPC en USB y Wi-Fi (puerto 8766)…");
        LanDiscovery.scanAsync(new LanDiscovery.Callback() {
            @Override
            public void onFound(String fullUrl) {
                runOnUiThread(() -> connectTo(fullUrl));
            }

            @Override
            public void onNotFound(String reason) {
                showSetup(reason);
            }
        });
    }

    private void connectTo(String rawUrl) {
        String u = rawUrl == null ? "" : rawUrl.trim();
        if (u.isEmpty()) {
            showSetup("Pulsa «📷 Escanear QR» o «🔍 Buscar PC».");
            return;
        }
        if (u.startsWith("leoradeck://")) {
            Uri uri = Uri.parse(u);
            String inner = uri.getQueryParameter("url");
            if (inner != null && !inner.isEmpty()) u = inner.trim();
        }
        if (!u.startsWith("http://") && !u.startsWith("https://")) {
            u = "http://" + u;
        }
        prefs.edit().putString(KEY_URL, u).apply();
        urlInput.setText(u);
        pageFailed = false;
        setupOverlay.setVisibility(View.GONE);
        webView.loadUrl(u);
    }
}

package org.leoraos.leoradeck;

import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.NetworkInterface;
import java.net.URL;
import java.util.Collections;
import java.util.Enumeration;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;

final class LanDiscovery {
    static final int DECK_PORT = 8766;
    static final String USB_HOST = "127.0.0.1";

    interface Callback {
        void onFound(String fullUrl);
        void onNotFound(String reason);
    }

    static boolean isEndpointReachable(String rawUrl, int timeoutMs) {
        HttpURLConnection conn = null;
        try {
            URL base = new URL(rawUrl);
            int port = base.getPort() > 0 ? base.getPort() : 80;
            URL ping = new URL(base.getProtocol(), base.getHost(), port, "/ping");
            conn = (HttpURLConnection) ping.openConnection();
            conn.setConnectTimeout(timeoutMs);
            conn.setReadTimeout(timeoutMs);
            return conn.getResponseCode() == 200;
        } catch (Exception ignored) {
            return false;
        } finally {
            if (conn != null) conn.disconnect();
        }
    }

    static String probeHost(String host, int port, int timeoutMs) {
        HttpURLConnection conn = null;
        try {
            URL u = new URL("http://" + host + ":" + port + "/ping");
            conn = (HttpURLConnection) u.openConnection();
            conn.setConnectTimeout(timeoutMs);
            conn.setReadTimeout(timeoutMs);
            if (conn.getResponseCode() != 200) return null;
            BufferedReader br = new BufferedReader(new InputStreamReader(conn.getInputStream()));
            StringBuilder sb = new StringBuilder();
            String ln;
            while ((ln = br.readLine()) != null) sb.append(ln);
            br.close();
            JSONObject obj = new JSONObject(sb.toString());
            if (!obj.optBoolean("ok", false)) return null;
            String tok = obj.optString("token", "");
            if (!tok.isEmpty()) {
                return "http://" + host + ":" + port + "/?token=" + tok;
            }
            return "http://" + host + ":" + port + "/";
        } catch (Exception ignored) {
            return null;
        } finally {
            if (conn != null) conn.disconnect();
        }
    }

    static void scanAsync(Callback cb) {
        new Thread(() -> {
            String usbUrl = probeHost(USB_HOST, DECK_PORT, 450);
            if (usbUrl != null) {
                cb.onFound(usbUrl);
                return;
            }
            String prefix = detectLanPrefix();
            if (prefix == null) {
                cb.onNotFound("Conecta el celular al mismo Wi-Fi que tu LeoraPC o escanea el QR.");
                return;
            }
            AtomicBoolean found = new AtomicBoolean(false);
            ExecutorService pool = Executors.newFixedThreadPool(36);
            for (int i = 1; i <= 254; i++) {
                final String ip = prefix + i;
                pool.submit(() -> {
                    if (found.get()) return;
                    String u = probeHost(ip, DECK_PORT, 420);
                    if (u != null && found.compareAndSet(false, true)) {
                        cb.onFound(u);
                    }
                });
            }
            pool.shutdown();
            try {
                pool.awaitTermination(5, TimeUnit.SECONDS);
            } catch (InterruptedException ignored) {
            }
            if (!found.get()) {
                cb.onNotFound("No se detectó LeoraDeck en " + prefix + "*:8766. Inicia LeoraDeck en tu PC o usa 📷 Escanear QR.");
            }
        }).start();
    }

    private static String detectLanPrefix() {
        try {
            Enumeration<NetworkInterface> ifaces = NetworkInterface.getNetworkInterfaces();
            for (NetworkInterface nif : Collections.list(ifaces)) {
                if (!nif.isUp() || nif.isLoopback()) continue;
                for (InetAddress addr : Collections.list(nif.getInetAddresses())) {
                    if (addr instanceof Inet4Address && !addr.isLoopbackAddress()) {
                        String ip = addr.getHostAddress();
                        if (ip != null && (ip.startsWith("192.168.") || ip.startsWith("10.") || ip.startsWith("172."))) {
                            int dot = ip.lastIndexOf('.');
                            if (dot > 0) return ip.substring(0, dot + 1);
                        }
                    }
                }
            }
        } catch (Exception ignored) {
        }
        return null;
    }
}

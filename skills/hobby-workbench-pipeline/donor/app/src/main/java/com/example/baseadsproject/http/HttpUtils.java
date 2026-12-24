package com.example.baseadsproject.http;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * 启动接口等网络请求复用的线程池与主线程调度工具。
 * <p>
 * 提供四线程后台池（空闲 30 秒可回收）和同步 GET（连接/读取各 10 秒）。
 * <p>
 * 维护边界：同步 getString 必须在后台调用；它不是载荷下载器，当前运行 DEX 来自 APK 自带资产。
 */
public class HttpUtils {

    // 空闲 30 秒后线程自动回收，不需要手动销毁
    private ExecutorService executor;

    public HttpUtils() {
        int poolSize = 4;
        AtomicInteger count = new AtomicInteger();
        ThreadPoolExecutor executor = new ThreadPoolExecutor(
                poolSize, poolSize, 30, TimeUnit.SECONDS,
                new LinkedBlockingQueue<>(),
                runnable -> {
                    Thread thread = new Thread(runnable, "http-" + count.incrementAndGet());
                    thread.setDaemon(true);
                    return thread;
                });
        executor.allowCoreThreadTimeOut(true);
        this.executor = executor;
    }

    // 在后台线程执行
    public void execute(Runnable runnable) {
        executor.execute(runnable);
    }

    // 同步 GET 请求，必须在后台线程调用
    public String getString(String apiUrl) throws IOException {
        return getString(apiUrl, 10000);
    }

    // 同步 GET 请求（可自定义连接/读取超时），必须在后台线程调用
    public String getString(String apiUrl, int timeoutMs) throws IOException {
        HttpURLConnection connection = null;
        try {
            connection = (HttpURLConnection) new URL(apiUrl).openConnection();
            connection.setRequestMethod("GET");
            connection.setConnectTimeout(timeoutMs);
            connection.setReadTimeout(timeoutMs);
            connection.setUseCaches(false);
            connection.setRequestProperty("Accept", "application/json");
            int code = connection.getResponseCode();
            if (code < 200 || code >= 300) {
                throw new IOException("" + code);
            }
            StringBuilder response = new StringBuilder();
            try (InputStream input = connection.getInputStream();
                 BufferedReader reader = new BufferedReader(
                         new InputStreamReader(input, StandardCharsets.UTF_8))) {
                String line;
                while ((line = reader.readLine()) != null) {
                    response.append(line);
                }
            }
            return response.toString();
        } finally {
            if (connection != null) {
                connection.disconnect();
            }
        }
    }
}

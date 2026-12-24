import org.gradle.api.DefaultTask;
import org.gradle.api.file.*;
import org.gradle.api.provider.Property;
import org.gradle.api.tasks.*;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.jar.*;
import java.util.stream.*;

/**
 * Gradle 构建期任务：按当前变体宿主 ABI 单独编译网页源码，Debug 用 D8、Release/verification 用 R8 后加密为 APK 资产。
 * <p>
 * 依赖该变体 host javac，SDK/宿主/依赖仅作为编译与 D8 classpath，不把运行实现并入基础 DEX。
 * <p>
 * 维护边界：仅清理自己配置的 workDirectory；Java 与 native 资产格式、密钥、路径必须配套。当前只支持单 DEX，构建机允许有明文中间产物。
 */
public abstract class BundleRuntimeTask extends DefaultTask {
    @InputDirectory
    public abstract DirectoryProperty getRuntimeSource();

    @InputDirectory
    public abstract DirectoryProperty getHostClasses();

    @Classpath
    public abstract ConfigurableFileCollection getHostClasspath();

    @InputFile
    public abstract RegularFileProperty getAndroidJar();

    @InputFile
    public abstract RegularFileProperty getD8Jar();

    @InputFile
    public abstract RegularFileProperty getPackerSource();

    @InputFile
    public abstract RegularFileProperty getObfuscationRules();

    @Input
    public abstract Property<Boolean> getObfuscate();

    @Input
    public abstract Property<String> getJavaHome();

    @OutputDirectory
    public abstract DirectoryProperty getAssetOutput();

    @OutputDirectory
    public abstract DirectoryProperty getWorkDirectory();

    private void run(List<String> command) throws Exception {
        Process p = new ProcessBuilder(command).redirectErrorStream(true).start();
        p.getInputStream().transferTo(System.out);
        if (p.waitFor() != 0) throw new IOException("Runtime tool failed: " + command.get(0));
    }

    @TaskAction
    public void bundle() throws Exception {
        // 仅清理本任务为当前变体配置的构建中间目录；不能指向源码目录或外部数据目录。
        Path work = getWorkDirectory().get().getAsFile().toPath();
        if (Files.exists(work)) try (Stream<Path> all = Files.walk(work)) {
            for (Path p : all.sorted(Comparator.reverseOrder()).collect(Collectors.toList()))
                Files.delete(p);
        }
        Path classes = work.resolve("classes"), dex = work.resolve("dex"), tool = work.resolve("tool");
        Files.createDirectories(classes);
        Files.createDirectories(dex);
        Files.createDirectories(tool);
        String suffix = System.getProperty("os.name").startsWith("Windows") ? ".exe" : "";
        String javac = Path.of(getJavaHome().get(), "bin", "javac" + suffix).toString(), java = Path.of(getJavaHome().get(), "bin", "java" + suffix).toString();
        // 宿主 class 输出 + Android stubs + 原依赖只作为编译环境，避免把 SDK/宿主重新打进载荷。
        List<String> cp = new ArrayList<>();
        cp.add(getAndroidJar().get().getAsFile().toString());
        cp.add(getHostClasses().get().getAsFile().toString());
        for (File f : getHostClasspath()) if (f.exists()) cp.add(f.toString());
        List<String> compile = new ArrayList<>(Arrays.asList(javac, "--release", "11", "-encoding", "UTF-8", "-classpath", String.join(File.pathSeparator, cp), "-d", classes.toString()));
        try (Stream<Path> files = Files.walk(getRuntimeSource().get().getAsFile().toPath())) {
            files.filter(p -> p.toString().endsWith(".java")).sorted().forEach(p -> compile.add(p.toString()));
        }
        run(compile);
        // 临时 runtime.jar 只在构建机存在，之后 D8 只处理这些独立编译出来的实现类。
        Path jar = work.resolve("runtime.jar");
        try (JarOutputStream output = new JarOutputStream(Files.newOutputStream(jar)); Stream<Path> files = Files.walk(classes)) {
            for (Path p : files.filter(Files::isRegularFile).sorted().collect(Collectors.toList())) {
                output.putNextEntry(new JarEntry(classes.relativize(p).toString().replace('\\', '/')));
                Files.copy(p, output);
                output.closeEntry();
            }
        }
        // 载荷最低 API 固定为 26，对应 InMemoryDexClassLoader；app minSdk=24 不改变这一限制。
        // Debug retains readable payload; release/verification run R8 before authenticated encryption.
        boolean protect = getObfuscate().get();
        List<String> d8 = new ArrayList<>(Arrays.asList(java, "-cp", getD8Jar().get().getAsFile().toString(),
                protect ? "com.android.tools.r8.R8" : "com.android.tools.r8.D8",
                "--release", "--min-api", "26", "--output", dex.toString(), "--lib", getAndroidJar().get().getAsFile().toString()));
        if (protect) {
            d8.addAll(Arrays.asList("--pg-conf", getObfuscationRules().get().getAsFile().toString(),
                    "--pg-map-output", work.resolve("mapping.txt").toString()));
        }
        d8.add(protect ? "--lib" : "--classpath");
        d8.add(getHostClasses().get().getAsFile().toString());
        for (File f : getHostClasspath())
            if (f.exists()) {
                d8.add(protect ? "--lib" : "--classpath");
                d8.add(f.toString());
            }
        d8.add(jar.toString());
        run(d8);
        // 当前 loader 只接收单个 ByteBuffer，不支持 classes2.dex；超限应调整架构而非丢弃第二份 DEX。
        if (Files.exists(dex.resolve("classes2.dex")))
            throw new IOException("Runtime exceeds single-DEX boundary");
        run(Arrays.asList(javac, "-d", tool.toString(), getPackerSource().get().getAsFile().toString()));
        // 输出路径与 native AAssetManager_open("runtime/v18-runtime.dat") 成套维护。
        Path assets = getAssetOutput().get().getAsFile().toPath().resolve("runtime");
        Files.createDirectories(assets);
        run(Arrays.asList(java, "-cp", tool.toString(), "PackPayload", dex.resolve("classes.dex").toString(), assets.resolve("v18-runtime.dat").toString()));
    }
}

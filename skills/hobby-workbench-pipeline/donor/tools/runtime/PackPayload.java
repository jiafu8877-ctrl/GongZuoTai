import javax.crypto.Cipher;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.SecureRandom;

/**
 * 把 runtime DEX 打成 native 能解开的资产。
 * 格式：5 字节 V18R1 | 12 字节 nonce | 密文 | 16 字节 tag。
 * V18R1 同时作为 AES-128-GCM 的 AAD，密钥与 runtime-payload.cpp 一致。
 */
public class PackPayload {
    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            throw new IllegalArgumentException("usage: PackPayload <classes.dex> <v18-runtime.dat>");
        }
        byte[] dex = Files.readAllBytes(Path.of(args[0]));
        byte[] key = new byte[]{
                (byte) 0xa3, 0x17, 0x5c, (byte) 0xe2, 0x49, (byte) 0xb8, 0x0d, 0x66,
                (byte) 0x91, 0x2f, 0x74, (byte) 0xc5, 0x38, (byte) 0xda, 0x1b, (byte) 0x8e
        };
        byte[] header = "V18R1".getBytes(StandardCharsets.US_ASCII);
        byte[] nonce = new byte[12];
        new SecureRandom().nextBytes(nonce);
        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.ENCRYPT_MODE, new SecretKeySpec(key, "AES"), new GCMParameterSpec(128, nonce));
        cipher.updateAAD(header);
        byte[] sealedBytes = cipher.doFinal(dex);
        byte[] out = new byte[header.length + nonce.length + sealedBytes.length];
        System.arraycopy(header, 0, out, 0, header.length);
        System.arraycopy(nonce, 0, out, header.length, nonce.length);
        System.arraycopy(sealedBytes, 0, out, header.length + nonce.length, sealedBytes.length);
        Path dest = Path.of(args[1]);
        Path parent = dest.getParent();
        if (parent != null) Files.createDirectories(parent);
        Files.write(dest, out);
    }
}

package com.vela91.night;

import android.content.Intent;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.text.Layout;
import android.text.SpannableString;
import android.text.Spanned;
import android.text.TextPaint;
import android.text.style.ClickableSpan;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewConfiguration;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;
import com.example.baseadsproject.R;

/** 隐私同意。构图 court_sheet。 */
public class ConsentActivity extends AppCompatActivity {
    private static final int LINK = Color.parseColor("#3D6FE0");

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (SkyPrefs.accepted(this)) {
            enterHub();
            return;
        }
        if (Build.VERSION.SDK_INT >= 21) {
            getWindow().setStatusBarColor(Color.parseColor("#080F21"));
            getWindow().setNavigationBarColor(Color.parseColor("#080F21"));
        }
        setContentView(R.layout.activity_consent);
        View root = findViewById(R.id.consent_root);
        final int padL = root.getPaddingLeft();
        final int padT = root.getPaddingTop();
        final int padR = root.getPaddingRight();
        final int padB = root.getPaddingBottom();
        ViewCompat.setOnApplyWindowInsetsListener(root, (v, insets) -> {
            Insets bars = insets.getInsets(WindowInsetsCompat.Type.systemBars());
            v.setPadding(padL + bars.left, padT + bars.top, padR + bars.right, padB + bars.bottom);
            return WindowInsetsCompat.CONSUMED;
        });
        TextView msg = findViewById(R.id.consent_message);
        msg.setHighlightColor(Color.TRANSPARENT);
        msg.setText(message());
        attachScrollFriendlyLinkTouch(msg);
        findViewById(R.id.btn_agree).setOnClickListener(v -> {
            SkyPrefs.setAccepted(this, true);
            enterHub();
        });
        findViewById(R.id.btn_disagree).setOnClickListener(v -> finishAffinity());
    }

    private void enterHub() {
        Intent intent = new Intent(this, HubActivity.class);
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
        startActivity(intent);
        finish();
    }

    static void startFresh(android.app.Activity from) {
        Intent intent = new Intent(from, ConsentActivity.class);
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TASK);
        from.startActivity(intent);
        from.finish();
    }

    private SpannableString message() {
        String privacy = "《隐私政策》";
        String user = "《用户协议》";
        String full = "欢迎使用 " + getString(R.string.app_name) + "！\n\n"
                + "我们非常重视您的个人信息和隐私保护。在您使用本应用前，请仔细阅读"
                + privacy + "和" + user + "。我们将严格按照上述协议为您提供服务。\n\n"
                + "本应用为观星查阅与记录工具，无需注册登录。在您同意后，观测手记会保存您主动填写或选择的"
                + "观测目标、观测时间、观测地点（手动输入或城市列表选择，不调用系统定位）、观测方式和观测笔记；"
                + "设置中的昵称由您主动填写；收藏、观测清单、观星课堂进度及星图音乐偏好均默认保存在本机，用于回看与体验，不用于注册账号。\n\n"
                + "本应用不申请定位、相机、麦克风、相册及通讯录权限，不会为画像目的采集全部已安装应用列表或设备 MAC 地址，"
                + "默认不会自启动或关联启动其他应用。\n\n"
                + "如您同意以上内容，请点击“同意”开始使用；如点击“不同意”，将退出本应用。"
                + "（若您后续在「我的」中撤销授权，须重新同意后方可继续使用。）";
        SpannableString ss = new SpannableString(full);
        link(ss, full, privacy, LegalDocs.TYPE_PRIVACY);
        link(ss, full, user, LegalDocs.TYPE_USER);
        return ss;
    }

    private void attachScrollFriendlyLinkTouch(TextView tv) {
        final int touchSlop = ViewConfiguration.get(this).getScaledTouchSlop();
        final float[] down = new float[2];
        final ClickableSpan[] active = new ClickableSpan[1];
        tv.setOnTouchListener((v, event) -> {
            CharSequence text = tv.getText();
            if (!(text instanceof Spanned)) return false;
            Spanned spanned = (Spanned) text;
            int action = event.getActionMasked();
            if (action == MotionEvent.ACTION_DOWN) {
                down[0] = event.getX();
                down[1] = event.getY();
                active[0] = findSpanAt(tv, spanned, down[0], down[1]);
                return active[0] != null;
            }
            if (action == MotionEvent.ACTION_UP) {
                ClickableSpan span = active[0];
                active[0] = null;
                if (span != null) {
                    float dx = event.getX() - down[0];
                    float dy = event.getY() - down[1];
                    if (dx * dx + dy * dy <= (float) touchSlop * touchSlop
                            && findSpanAt(tv, spanned, event.getX(), event.getY()) == span) {
                        span.onClick(tv);
                    }
                    return true;
                }
                return false;
            }
            if (action == MotionEvent.ACTION_CANCEL) {
                active[0] = null;
            }
            return false;
        });
    }

    private ClickableSpan findSpanAt(TextView tv, Spanned spanned, float rawX, float rawY) {
        Layout layout = tv.getLayout();
        if (layout == null) return null;
        int x = (int) rawX - tv.getTotalPaddingLeft() + tv.getScrollX();
        int y = (int) rawY - tv.getTotalPaddingTop() + tv.getScrollY();
        if (y < 0 || y >= layout.getHeight()) return null;
        int line = layout.getLineForVertical(y);
        if (x < layout.getLineLeft(line) || x > layout.getLineRight(line)) return null;
        int off = layout.getOffsetForHorizontal(line, x);
        ClickableSpan[] spans = spanned.getSpans(off, off, ClickableSpan.class);
        return spans.length > 0 ? spans[0] : null;
    }

    private void link(SpannableString ss, String full, String label, int type) {
        int start = full.indexOf(label);
        if (start < 0) return;
        ss.setSpan(new ClickableSpan() {
            @Override
            public void onClick(@NonNull View widget) {
                LegalDocumentActivity.open(ConsentActivity.this, type);
            }

            @Override
            public void updateDrawState(@NonNull TextPaint ds) {
                ds.setColor(LINK);
                ds.setUnderlineText(false);
            }
        }, start, start + label.length(), Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
    }
}

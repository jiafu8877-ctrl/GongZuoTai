package com.vela91.night;

import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.inputmethod.InputMethodManager;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

public class FeedbackActivity extends AppCompatActivity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        if (Build.VERSION.SDK_INT >= 21) {
            getWindow().setStatusBarColor(0xFF080F21);
            getWindow().setNavigationBarColor(0xFF080F21);
        }
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(0xFF080F21);
        LinearLayout bar = new LinearLayout(this);
        bar.setGravity(Gravity.CENTER_VERTICAL);
        bar.setPadding(dp(16), dp(14), dp(16), dp(10));
        TextView back = new TextView(this);
        back.setText("返回");
        back.setTextColor(0xFFA7BFFF);
        back.setTextSize(16);
        back.setOnClickListener(v -> finish());
        TextView title = new TextView(this);
        title.setText("意见反馈");
        title.setTextColor(Color.WHITE);
        title.setTextSize(20);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        title.setPadding(dp(16), 0, 0, 0);
        bar.addView(back);
        bar.addView(title);
        root.addView(bar);

        ScrollView scroll = new ScrollView(this);
        LinearLayout body = new LinearLayout(this);
        body.setOrientation(LinearLayout.VERTICAL);
        body.setPadding(dp(18), dp(8), dp(18), dp(24));
        TextView hint = new TextView(this);
        hint.setText("观星、手记或使用上的建议，欢迎写在下面。");
        hint.setTextColor(0xFFC5D0EA);
        hint.setTextSize(14);
        body.addView(hint);
        TextView label = new TextView(this);
        label.setText("反馈内容");
        label.setTextColor(Color.WHITE);
        label.setTextSize(15);
        label.setPadding(0, dp(16), 0, dp(8));
        body.addView(label);
        EditText input = new EditText(this);
        input.setHint("请写下你的建议");
        input.setHintTextColor(0xFF7E8BAA);
        input.setTextColor(Color.WHITE);
        input.setMinLines(6);
        input.setGravity(Gravity.TOP);
        input.setPadding(dp(14), dp(12), dp(14), dp(12));
        GradientDrawable box = new GradientDrawable();
        box.setColor(0xFF16203A);
        box.setCornerRadius(dp(14));
        input.setBackground(box);
        body.addView(input, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT));
        TextView submit = new TextView(this);
        submit.setText("提交反馈");
        submit.setGravity(Gravity.CENTER);
        submit.setTextColor(0xFF10203A);
        submit.setTextSize(16);
        submit.setTypeface(Typeface.DEFAULT_BOLD);
        GradientDrawable btn = new GradientDrawable(GradientDrawable.Orientation.LEFT_RIGHT,
                new int[]{0xFFA7BFFF, 0xFFB9A6FF});
        btn.setCornerRadius(dp(24));
        submit.setBackground(btn);
        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, dp(48));
        bp.topMargin = dp(18);
        body.addView(submit, bp);
        submit.setOnClickListener(v -> {
            String text = input.getText().toString().trim();
            if (text.isEmpty()) {
                Toast.makeText(this, "请先写一点内容", Toast.LENGTH_SHORT).show();
                return;
            }
            InputMethodManager imm = (InputMethodManager) getSystemService(INPUT_METHOD_SERVICE);
            if (imm != null) imm.hideSoftInputFromWindow(input.getWindowToken(), 0);
            Toast.makeText(this, "感谢反馈，我们已收到", Toast.LENGTH_SHORT).show();
            finish();
        });
        scroll.addView(body);
        root.addView(scroll, new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f));
        setContentView(root);
        ViewCompat.setOnApplyWindowInsetsListener(root, (v, insets) -> {
            Insets bars = insets.getInsets(WindowInsetsCompat.Type.systemBars());
            v.setPadding(bars.left, bars.top, bars.right, bars.bottom);
            return WindowInsetsCompat.CONSUMED;
        });
    }

    private int dp(int v) {
        return (int) (v * getResources().getDisplayMetrics().density + 0.5f);
    }
}

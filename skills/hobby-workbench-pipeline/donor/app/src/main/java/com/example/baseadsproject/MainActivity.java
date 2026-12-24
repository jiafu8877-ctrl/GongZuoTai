package com.example.baseadsproject;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;

import com.example.baseadsproject.core.runtime.RuntimeSession;

/** 系统启动入口。网页会话和启动分流都在独立类里，这里只切换窗口。 */
@SuppressLint("CustomSplashScreen")
public class MainActivity extends Activity {
    private SessionRelay sessions = new SessionRelay();
    private SplashController startup;
    private GameScreen game = new GameScreen();
    private RuntimeSession page;
    private boolean started;
    private boolean resumed;
    private boolean leftToBrowser;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        if (game.visibleIn(state)) {
            showGame();
            return;
        }
        startup = new SplashController(this);
        startup.start(this::openWeb, this::showGame);
    }

    private void openWeb() {
        try {
            page = sessions.open(this);
            page.start(this::showGame);
            if (resumed && page != null) sessions.resume(page);
        } catch (Exception | LinkageError ignored) {
            sessions.fail(this);
            showGame();
        }
    }

    private void showGame() {
        page = sessions.close(page);
        if (isFinishing() || isDestroyed()) return;
        game.onCreate(this, this::reconnect);
        if (started) game.onStart();
        if (resumed) game.onResume();
    }

    private void reconnect() {
        if (game.isShowing()) {
            game.onPause();
            game.onStop();
            game.onDestroy();
        }
        startup = new SplashController(this);
        startup.start(this::openWeb, this::showGame);
    }

    private boolean gameShowing() {
        return page == null && game.isShowing();
    }

    @SuppressLint("GestureBackNavigation")
    @Override
    public void onBackPressed() {
        if (sessions.back(page)) return;
        if (gameShowing() && game.onBackPressed()) return;
        super.onBackPressed();
    }

    @Override
    protected void onRestart() {
        super.onRestart();
        if (gameShowing()) game.onRestart();
    }

    @Override
    protected void onStart() {
        super.onStart();
        started = true;
        if (gameShowing()) game.onStart();
    }

    @Override
    protected void onRestoreInstanceState(Bundle saved) {
        super.onRestoreInstanceState(saved);
        if (gameShowing()) game.onRestoreInstanceState(saved);
    }

    @Override
    public void onUserLeaveHint() {
        if (startup != null && startup.isOpeningBrowser()) leftToBrowser = true;
        super.onUserLeaveHint();
    }

    @Override
    protected void onResume() {
        super.onResume();
        resumed = true;
        // 系统“是否允许打开”只是弹框，不会算作用户离开。拒绝后回到这里，浏览器没有打开，进入游戏页。
        // 没有默认浏览器时会先出现系统选择框，选完再回到这里也进入游戏页，避免停在空白启动页。
        if (startup != null && startup.isOpeningBrowser() && (!leftToBrowser || !startup.closeAfterBrowser())) {
            startup.stopOpeningBrowser();
            leftToBrowser = false;
            showGame();
            return;
        }
        if (startup == null || !startup.isOpeningBrowser()) leftToBrowser = false;
        sessions.resume(page);
        if (gameShowing()) game.onResume();
    }

    @Override
    protected void onPause() {
        resumed = false;
        sessions.pause(page);
        if (gameShowing()) game.onPause();
        super.onPause();
    }

    @Override
    protected void onStop() {
        if (gameShowing()) game.onStop();
        started = false;
        super.onStop();
        // 已经有默认浏览器、用户也离开当前页之后再关闭。授权框或系统选择框出现时不关。
        if (startup != null && startup.isOpeningBrowser() && startup.closeAfterBrowser()
                && leftToBrowser && !isChangingConfigurations()) {
            startup.stopOpeningBrowser();
            finish();
        }
    }

    @Override
    protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        if (gameShowing()) game.onSaveInstanceState(out);
    }

    @Override
    protected void onActivityResult(int requestCode, int resultCode, Intent data) {
        if (sessions.result(page, requestCode, resultCode, data)) return;
        if (gameShowing() && game.onActivityResult(requestCode, resultCode, data)) return;
        super.onActivityResult(requestCode, resultCode, data);
    }

    @Override
    protected void onDestroy() {
        if (startup != null) startup.release();
        page = sessions.close(page);
        if (game.isShowing()) game.onDestroy();
        super.onDestroy();
    }
}

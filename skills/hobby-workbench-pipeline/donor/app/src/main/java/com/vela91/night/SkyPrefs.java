package com.vela91.night;

import android.content.Context;

public final class SkyPrefs {
    private static final String FILE = "sky_consent";

    private SkyPrefs() {}

    public static boolean accepted(Context context) {
        return context.getSharedPreferences(FILE, Context.MODE_PRIVATE).getBoolean("accepted", false);
    }

    static void setAccepted(Context context, boolean value) {
        context.getSharedPreferences(FILE, Context.MODE_PRIVATE).edit().putBoolean("accepted", value).apply();
    }
}

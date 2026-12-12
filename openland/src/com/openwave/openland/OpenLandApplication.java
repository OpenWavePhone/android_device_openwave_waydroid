package com.openwave.openland;

import android.app.Application;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.IntentFilter;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.SystemClock;
import android.provider.Settings;
import android.util.Log;

public final class OpenLandApplication extends Application {
    private static final String TAG = "OpenLand";
    private static final String HANDLERS_SETTING = "openwave_android_handlers";
    private static final String HANDLERS_SEQ_SETTING = "openwave_android_handlers_seq";
    private static final long STARTUP_MS = 5000;
    private static final long SETTLE_MS = 2000;

    private final Runnable publish = this::publish;
    private Handler queue;
    private String published;

    @Override
    public void onCreate() {
        super.onCreate();
        HandlerThread thread = new HandlerThread("openland");
        thread.start();
        queue = new Handler(thread.getLooper());

        IntentFilter changes = new IntentFilter();
        changes.addAction(Intent.ACTION_PACKAGE_ADDED);
        changes.addAction(Intent.ACTION_PACKAGE_REMOVED);
        changes.addAction(Intent.ACTION_PACKAGE_REPLACED);
        changes.addAction(Intent.ACTION_PACKAGE_CHANGED);
        changes.addDataScheme("package");
        registerReceiver(new BroadcastReceiver() {
            @Override
            public void onReceive(Context context, Intent intent) {
                schedule(SETTLE_MS);
            }
        }, changes, null, queue, Context.RECEIVER_NOT_EXPORTED);
        schedule(STARTUP_MS);
    }

    private void schedule(long delay) {
        queue.removeCallbacks(publish);
        queue.postDelayed(publish, delay);
    }

    private void publish() {
        try {
            String text = Links.encode(Links.handlers(this));
            if (text.equals(published)) {
                return;
            }
            Settings.Global.putString(getContentResolver(), HANDLERS_SETTING, text);
            int stamp = ((int) (SystemClock.elapsedRealtime() / 100) & 0x3fffffff) | 1;
            Settings.Global.putInt(getContentResolver(), HANDLERS_SEQ_SETTING, stamp);
            published = text;
        } catch (RuntimeException error) {
            Log.w(TAG, "could not publish the link handlers", error);
        }
    }
}

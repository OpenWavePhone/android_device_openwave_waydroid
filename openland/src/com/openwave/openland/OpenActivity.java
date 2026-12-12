package com.openwave.openland;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.util.Log;

public final class OpenActivity extends Activity {
    private static final String TAG = "OpenLand";
    private static final String ACTION_OPEN = "com.openwave.openland.action.OPEN";
    private static final String REQUEST_SCHEME = "openwave-view";
    private static final int MAX_LINK = 2048;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        try {
            open(getIntent());
        } finally {
            finish();
        }
    }

    private void open(Intent request) {
        if (request == null || !ACTION_OPEN.equals(request.getAction())) {
            return;
        }
        Uri data = request.getData();
        if (data == null || !data.isHierarchical() || !REQUEST_SCHEME.equals(data.getScheme())) {
            return;
        }
        String target = data.getAuthority();
        String link = data.getQueryParameter("u");
        if (target == null || link == null || link.length() > MAX_LINK) {
            return;
        }
        Intent view = Links.open(this, target, Uri.parse(link));
        if (view == null) {
            Log.w(TAG, target + " does not open this kind of link");
            return;
        }
        try {
            startActivity(view);
        } catch (ActivityNotFoundException | SecurityException error) {
            Log.w(TAG, target + " could not open the link", error);
        }
    }
}

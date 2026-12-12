package com.openwave.openland;

import android.content.Context;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.net.Uri;

import java.util.Map;
import java.util.SortedMap;
import java.util.SortedSet;
import java.util.TreeMap;
import java.util.TreeSet;

final class Links {
    private static final int MAX_TEXT = 60000;

    private static final class Kind {
        final String scheme;
        final String token;
        final String action;
        final String sample;
        final boolean browsable;

        Kind(String scheme, String token, String action, String sample, boolean browsable) {
            this.scheme = scheme;
            this.token = token;
            this.action = action;
            this.sample = sample;
            this.browsable = browsable;
        }

        Intent intent(Uri uri) {
            Intent intent = new Intent(action, uri);
            if (browsable) {
                intent.addCategory(Intent.CATEGORY_BROWSABLE);
            }
            return intent;
        }
    }

    private static final Kind[] KINDS = {
        new Kind("http", "http", Intent.ACTION_VIEW, "http://example.com/", true),
        new Kind("https", "https", Intent.ACTION_VIEW, "https://example.com/", true),
        new Kind("mailto", "mailto", Intent.ACTION_SENDTO, "mailto:user@example.com", false),
        new Kind("tel", "tel", Intent.ACTION_DIAL, "tel:+10000000000", false),
        new Kind("sms", "sms", Intent.ACTION_SENDTO, "sms:+10000000000", false),
        new Kind("smsto", "sms", Intent.ACTION_SENDTO, "smsto:+10000000000", false),
    };

    private Links() {
    }

    static Map<String, SortedSet<String>> handlers(Context context) {
        PackageManager manager = context.getPackageManager();
        SortedMap<String, SortedSet<String>> result = new TreeMap<>();
        PackageManager.ResolveInfoFlags flags =
                PackageManager.ResolveInfoFlags.of(PackageManager.MATCH_ALL);
        for (Kind kind : KINDS) {
            for (ResolveInfo info : manager.queryIntentActivities(kind.intent(Uri.parse(kind.sample)), flags)) {
                ActivityInfo activity = info.activityInfo;
                if (activity == null || !activity.exported || !activity.enabled) {
                    continue;
                }
                if (activity.packageName.equals(context.getPackageName())
                        || activity.packageName.equals("android")) {
                    continue;
                }
                result.computeIfAbsent(activity.packageName, name -> new TreeSet<>()).add(kind.token);
            }
        }
        return result;
    }

    static String encode(Map<String, SortedSet<String>> handlers) {
        StringBuilder text = new StringBuilder();
        for (Map.Entry<String, SortedSet<String>> handler : handlers.entrySet()) {
            String entry = handler.getKey() + "=" + String.join(",", handler.getValue());
            if (text.length() + entry.length() + 1 > MAX_TEXT) {
                break;
            }
            if (text.length() > 0) {
                text.append(';');
            }
            text.append(entry);
        }
        return text.toString();
    }

    static Intent open(Context context, String target, Uri link) {
        Uri uri = link.normalizeScheme();
        for (Kind kind : KINDS) {
            if (!kind.scheme.equals(uri.getScheme())) {
                continue;
            }
            SortedSet<String> tokens = handlers(context).get(target);
            if (tokens == null || !tokens.contains(kind.token)) {
                return null;
            }
            return kind.intent(uri).setPackage(target).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        }
        return null;
    }
}

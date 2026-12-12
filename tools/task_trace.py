#!/usr/bin/env python3
"""Step 1 of ANDROID-INTEGRATION-PLAN.md: which Android activities share a task?

Reads an Android *events* log (``logcat -b events -v threadtime``) and reports, per task,
the packages whose activities were created in it. A task that holds activities of more
than one package is the "APP PARADOX" cause (a): Android placed B into A's task.

Read-only: parses a file, changes nothing. Usage:
    task_trace.py LOGFILE
    task_trace.py --self-test
"""
import re
import sys
from collections import OrderedDict

# Packages that legitimately join another app's task (pickers, share sheet, permission UI, system).
HELPERS = {
    "android", "com.android.systemui", "com.android.documentsui", "com.android.intentresolver",
    "com.android.permissioncontroller", "com.google.android.permissioncontroller",
    "com.android.packageinstaller", "com.android.settings", "com.android.providers.media.module",
    "com.android.inputmethod.latin", "com.android.launcher3", "com.openwave.tinh",
}
LINE = re.compile(r"^\S+\s+\S+\s+\d+\s+\d+\s+\w\s+(wm_\w+)\s*:\s*\[(.*)\]\s*$")


def parse(lines):
    """Return (tasks, events). tasks: id -> ordered list of (package, component, time)."""
    tasks = OrderedDict()
    events = []
    for raw in lines:
        m = LINE.match(raw.rstrip("\n"))
        if not m:
            continue
        tag, body = m.groups()
        stamp = raw.split()[1]
        f = body.split(",")
        if tag == "wm_create_activity" and len(f) >= 5:
            task, comp = int(f[2]), f[3]
            pkg = comp.split("/")[0]
            tasks.setdefault(task, []).append((pkg, comp, stamp))
            events.append((stamp, "create", task, comp))
        elif tag == "wm_task_created":
            tasks.setdefault(int(f[0]), [])
            events.append((stamp, "task created", int(f[0]), ""))
        elif tag == "wm_task_removed":
            events.append((stamp, "task removed", int(f[0]), f[1] if len(f) > 1 else ""))
        elif tag == "wm_task_to_front":
            events.append((stamp, "to front", int(f[1]), ""))
        elif tag == "wm_task_moved":
            events.append((stamp, "moved", int(f[0]), "top" if f[1] == "1" else "back"))
        elif tag == "wm_focused_root_task":
            events.append((stamp, "focused", int(f[2]), f[-1]))
    return tasks, events


def report(tasks, events, out=sys.stdout):
    shared = []
    for task, acts in tasks.items():
        pkgs = list(OrderedDict.fromkeys(a[0] for a in acts))
        apps = [p for p in pkgs if p not in HELPERS]
        mark = ""
        if len(apps) > 1:
            mark = "  <-- SHARED BY APPS: " + ", ".join(apps)
            shared.append(task)
        elif len(pkgs) > 1:
            mark = "  (app + helper: normal)"
        print("task %-4d packages: %s%s" % (task, ", ".join(pkgs) or "-", mark), file=out)
    print(file=out)
    if shared:
        print("VERDICT: cause (a) OBSERVED. Tasks %s contain activities of more than one app." % shared, file=out)
        print("         Android places app B in app A's task; the split policy in 5.2 addresses this.", file=out)
    else:
        print("VERDICT: no task held two different apps in this log.", file=out)
        print("         Either B was started with its own task, or the case was not exercised.", file=out)
    print("\ntimeline (%d events):" % len(events), file=out)
    for stamp, kind, task, extra in events:
        print("  %s  %-13s task %-4d %s" % (stamp, kind, task, extra), file=out)
    return shared


SAMPLE = """\
11-28 08:50:01.000   329   350 I wm_create_activity: [0,111,15,com.example.a/.Main,android.intent.action.MAIN,NULL,NULL,268435456]
11-28 08:50:01.100   329   350 I wm_task_created: [15,15]
11-28 08:50:05.000   329   350 I wm_create_activity: [0,222,15,com.example.b/.Home,android.intent.action.MAIN,NULL,NULL,0]
11-28 08:50:07.000   329   350 I wm_create_activity: [0,333,16,com.android.documentsui/.picker.PickActivity,android.intent.action.OPEN_DOCUMENT,NULL,NULL,0]
11-28 08:50:07.500   329   350 I wm_create_activity: [0,444,16,com.example.a/.Second,android.intent.action.VIEW,NULL,content://x,y,0]
11-28 08:50:09.000   329   350 I wm_task_to_front: [0,15]
11-28 08:50:10.000   329   350 I wm_task_removed: [15,removeTask]
"""


def self_test():
    tasks, events = parse(SAMPLE.splitlines())
    assert list(tasks[15]) and [a[0] for a in tasks[15]] == ["com.example.a", "com.example.b"], tasks
    assert [a[0] for a in tasks[16]] == ["com.android.documentsui", "com.example.a"], tasks
    import io
    buf = io.StringIO()
    shared = report(tasks, events, buf)
    assert shared == [15], shared          # a+b shared; documentsui+a is a normal helper join
    assert "SHARED BY APPS" in buf.getvalue() and "app + helper" in buf.getvalue()
    print("self-test ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]:
        self_test()
    elif len(sys.argv) == 2:
        with open(sys.argv[1], errors="replace") as fh:
            t, e = parse(fh)
        report(t, e)
    else:
        sys.exit(__doc__)

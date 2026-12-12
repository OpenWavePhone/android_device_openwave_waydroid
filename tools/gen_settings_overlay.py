#!/usr/bin/env python3
"""Generate the A13 settings overlay from the installed tree, not an A17 snapshot."""
from pathlib import Path
import argparse
from xml.dom import minidom

KEEP = {'top_level_connected_devices','top_level_apps','top_level_storage','top_level_system','top_level_about_device',
        'top_level_privacy','top_level_location','top_level_accessibility','top_level_security'}
ANDROID_NS = 'http://schemas.android.com/apk/res/android'
REL = 'packages/apps/Settings/res/xml/top_level_settings.xml'

def transform(data):
    doc = minidom.parseString(data)
    root = doc.documentElement
    if root is None or root.tagName.split(':')[-1] != 'PreferenceScreen':
        raise ValueError('Unexpected A13 Settings layout: PreferenceScreen root absent')
    removed = []
    # The real A13 root has android:key="top_level_settings".
    # Filter descendants only; never remove the document root.
    for node in list(root.getElementsByTagName('*')):
        key = node.getAttributeNS(ANDROID_NS, 'key')
        if key.startswith('top_level_') and key not in KEEP and not key.endswith('_category'):
            node.parentNode.removeChild(node)
            removed.append(key)
    if not any(n.getAttributeNS(ANDROID_NS, 'key') == 'top_level_apps' for n in root.getElementsByTagName('*')):
        raise ValueError('Unexpected A13 Settings layout: apps entry absent')
    return doc.toxml(encoding='utf-8'), removed

def main():
    p=argparse.ArgumentParser(); p.add_argument('--tree',type=Path,default=Path(__file__).resolve().parents[4]); args=p.parse_args()
    tree=args.tree.resolve(); data, removed=transform((tree/REL).read_bytes())
    dest=tree/'device/openwave/waydroid/overlay'/REL
    dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data)
    print('Settings overlay: removed',len(removed),'entries')
if __name__=='__main__': main()

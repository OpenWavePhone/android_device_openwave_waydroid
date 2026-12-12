# Forward Android notifications to the host over D-Bus (org.freedesktop.Notifications).
# WayDroidService reads this once at start; default is false. A user-set value
# (waydroid prop set persist.waydroid.forward_notifications ...) still overrides this.
PRODUCT_SYSTEM_DEFAULT_PROPERTIES += persist.waydroid.forward_notifications=true

PRODUCT_COPY_FILES += \
    device/openwave/waydroid/sysconfig/openwave-trust.xml:$(TARGET_COPY_OUT_PRODUCT)/etc/sysconfig/openwave-trust.xml

PRODUCT_PACKAGES += OpenLand

PRODUCT_PACKAGES += OpenWaveKeyboard

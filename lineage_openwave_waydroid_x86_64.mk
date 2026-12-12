# Inherit the existing Android 13 phone product, including its vendor options.
$(call inherit-product, device/waydroid/waydroid/waydroid_x86_64/lineage_waydroid_x86_64.mk)
$(call inherit-product, device/openwave/waydroid/device.mk)

DEVICE_PACKAGE_OVERLAYS += device/openwave/waydroid/overlay

PRODUCT_BRAND := openwave
PRODUCT_DEVICE := waydroid_x86_64
PRODUCT_MANUFACTURER := OpenWave
PRODUCT_NAME := lineage_openwave_waydroid_x86_64
PRODUCT_MODEL := OpenWave Android Runtime (x86_64)

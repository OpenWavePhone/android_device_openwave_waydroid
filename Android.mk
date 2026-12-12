LOCAL_PATH := $(call my-dir)
ifeq ($(TARGET_PRODUCT),lineage_openwave_waydroid_x86_64)
include $(call all-makefiles-under,$(LOCAL_PATH))
endif

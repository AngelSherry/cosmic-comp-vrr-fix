# 選用：NVIDIA 喚醒防護

繁體中文 · [English](README.en.md)

以下檔案獨立於 PKGBUILD，不會隨安裝自動啟用。觸控板調整工具及 Steam 疊加層防護已[隨套件提供](../INSTALL.md)。

- 喚醒防護：`system/` 對應系統根目錄，保留雙顯卡筆電的恢復程序、限量休眠紀錄及選用的 DRM 診斷。這組工具不是一般桌面的必裝元件。
- 喚醒防護使用 `cosmic-nvidia-resume-guard.service` 與 `cosmic-sleep-record-boot.service`。`cosmic-drm-master-trace.service` 只在診斷時使用。還原前核對顯示卡、TTY、systemd 及 NVIDIA 休眠服務；異常恢復可能短暫黑屏。請勿整個目錄直接覆蓋系統。

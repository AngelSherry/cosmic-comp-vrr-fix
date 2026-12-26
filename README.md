# COSMIC Comp Plus

繁體中文 · [English](README.en.md)

適用於 Arch Linux 的 COSMIC 視窗合成器修補版，改善多螢幕顯示、遊戲滑鼠控制和視窗選單。套件名稱為 `cosmic-comp-plus`，前身為 `cosmic-comp-vrr-fix`。

[下載 x86_64 套件](https://github.com/AngelSherry/cosmic-comp-plus/releases/tag/v1.12.0-3.45) · [安裝、升級與回退](INSTALL.md) · [選用設定](integration/README.md)

## 顯示與串流

- 依照螢幕支援的範圍調整可變更新率（VRR），減少低幀率時的閃爍。
- 減少雙顯卡環境下，視窗陰影和背景模糊留下的殘影。
- 修正外接螢幕已停用時，筆電合蓋後無法自動睡眠的問題。
- 避免 Sunshine 擷取到還沒畫完的影格。
- 使用 Moonlight 觸控時，在串流畫面上顯示手指落點。

## 遊戲與滑鼠

- 讓 XWayland 游標在分數縮放下與桌面的尺寸、主題一致。
- [Steam 疊加層防護](INSTALL.md#steam)：遊戲結束後，清理卡住的疊加層，讓 Steam 開著時也能自動睡眠。
- 修正遊戲鎖定或釋放滑鼠時，視角突然跳轉或卡住的問題。

<table><tr><td width="512">

https://github.com/user-attachments/assets/4191e6b4-5760-49d6-9660-7855c117852f

</td></tr></table>

## 視窗與選單

- 修正 Qt 程式切換下拉選單時，選單一打開就關閉的問題。
- 修正 GTK 程式的下拉選單或右鍵選單偶爾打不開的問題。
- 修正 Wine 下拉選單和子選單偏離點擊位置的問題。
- 修正開啟或切換 Wine 下拉選單時，選單短暫閃黑或閃白的問題。
- 移除下拉選單和子選單周圍多餘的外框。
- 避免收起下拉選單時意外切回原本的工作區。
- 避免透明輔助視窗在 Dock 裡多出只有一個點的縮圖。
- 用 `Super + Alt + 右鍵` 開啟無標題列視窗的選單，方便置頂。

## 觸控板加速曲線

COSMIC 設定裡還沒有曲線選項。安裝套件並重新登入後，可直接在終端機調整：

```sh
cosmic-touchpad-curve --curve balanced-low --gain 0.8 --apply
```

- `--curve`：`aur` 為原始曲線，`balanced` 加速較平緩，`balanced-low` 在低速時比 `balanced` 稍快。
- `--gain`：數值越大，整體速度越快。覺得太快可從 `0.8` 降到 `0.75`。
- 省略 `--apply` 只會預覽設定，不會寫入。

# 在 Arch Linux 安裝 COSMIC Comp Plus

繁體中文 · [English](INSTALL.en.md)

[上游固定版本](https://github.com/pop-os/cosmic-comp/tree/0681eaf68324d2afd8cac175d1e10a22b7d34cdf) · `cosmic-comp-plus 1:1.12.0-3.45` · 55 份補丁

## 安裝或從舊版升級

`cosmic-comp-plus`、`cosmic-comp` 和 `cosmic-comp-vrr-fix` 都是完整的合成器，只能安裝其中一個。請先保留目前的套件檔供回退，無須事先移除舊包。

從[同版 Release](https://github.com/AngelSherry/cosmic-comp-plus/releases/tag/v1.12.0-3.45) 下載套件與 `SHA256SUMS`。這一版需要 `libdisplay-info.so.3`。若 `pacman -T` 列出缺少的相依項目，請改用[原始碼建置](#從原始碼建置)。

在兩個檔案所在的目錄執行：

```sh
sha256sum -c SHA256SUMS &&
pacman -T 'libdisplay-info.so=3-64' &&
sudo pacman -U ./cosmic-comp-plus-1.12.0-3.45-x86_64.pkg.tar.zst
```

若 pacman 提示衝突，確認要移除的是原本的合成器，再同意於同一筆交易中換包。安裝後請儲存工作，登出並重新登入。

## 回退

用 `sudo pacman -U` 安裝先前保留的套件檔，確認換包後重新登入。若系統的函式庫版本與預編譯套件不符，請改從原始碼重建，不要略過相依性檢查。

## 觸控板

以桌面使用者執行 [README 範例](README.md#觸控板加速曲線)，不用下載腳本或使用 `sudo`。預設為 `balanced-low`、`0.8`，安裝和更新都不會主動修改設定。套用前會核對使用中的合成器，若剛更新請先重新登入。

只會修改 `$XDG_CONFIG_HOME/cosmic/com.system76.CosmicComp/v1/input_touchpad` 的加速欄位（未設定時以 `~/.config` 為準）。原檔存在時，會在同一目錄保留上一份設定 `input_touchpad.before-custom-accel`。

## Steam

選用的使用者服務，預設不啟用。適用於已啟動過的原生 Steam，不適用於 Flatpak。安裝選用依賴後，執行：

```sh
sudo pacman -S --needed python-gobject
systemctl --user daemon-reload
systemctl --user enable --now steam-overlay-idle-guard.service
```

遊戲結束至少 90 秒後，服務會核對 Steam 已停止追蹤該遊戲、沒有其他遊戲在跑，而且對應的 `gameoverlayui` 已進入關閉流程。只清理符合條件的殘留程序，不關閉 Steam、不直接要求睡眠。未包含需管理員權限的診斷服務。

- 唯讀檢查：`python -IB /usr/lib/cosmic-comp-plus/steam-overlay-idle-guard.py check`，沒有待清理的程序時不輸出。
- 停用或回退前：`systemctl --user disable --now steam-overlay-idle-guard.service`。
- 若先前手動裝過同名使用者服務，`~/.config/systemd/user/` 下的版本會優先。用 `systemctl --user cat steam-overlay-idle-guard.service` 確認實際載入的路徑，不必重複啟用。

## 從原始碼建置

在 x86_64 Arch Linux 安裝 `archlinux-keyring`、`bubblewrap`、`curl`、`python`、`libarchive` 和 `zstd`。系統需允許一般使用者建立 user namespace。

在倉庫根目錄用一般使用者執行 `./build-clean`。每次都從官方 `core`、`extra` 建立獨立環境，驗證套件簽章及成品後才輸出 `.pkg.tar.zst`，不會安裝到主機。只想驗證套用補丁時可用 `./build-clean --prepare-only`。

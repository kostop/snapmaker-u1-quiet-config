# 打印机端静音固件配置（`quiet-firmware/`）

本目录包含 Snapmaker U1（paxx12 扩展固件 `1.6.0-paxx12-22`）的 Klipper 静音配置文件与局域网部署/还原脚本。

## 文件说明

| 文件 | 用途 |
|---|---|
| `90_quiet.cfg` | **推荐主配置（v7）**：XY 250 / 5000、Z 300、归零回中 100、换头 250/4000/30/10、电源风扇 SoC `<70°C` 时 50% / `≥73°C` 恢复原厂 60%/100% |
| `90_quiet_alt55.cfg` | **备选版（v7-55）**：如果主控升温至 73°C 切回 60% 后仍觉得吵，此版本将热态规则改为 55%（100% 高温保护不变） |
| `deploy_quiet.py` | 局域网一键部署脚本（拒绝在打印中运行；上传+字节回读校验+重启固件；Klipper 异常自动回滚） |
| `disable_quiet.py` | 局域网一键停用 `90_quiet.cfg` 并恢复原厂 |

## 最简安装（Fluidd 网页）

1. 打印机空闲时，浏览器打开 `http://<你的打印机IP>`。
2. 左侧 **配置 (Configuration)** → 进入 `extended/klipper/`。
3. 上传 `90_quiet.cfg`（若目录下有 `10_max_speed.cfg`，将其改名为 `10_max_speed.cfg.disabled`）。
4. 执行 **`FIRMWARE_RESTART`**，重启后温度面板出现 `soc` 即生效。

## 脚本一键部署 / 还原

```bash
# 部署推荐版 v7
python quiet-firmware/deploy_quiet.py --host <你的打印机IP>

# 切换热态 55% 备选版
python quiet-firmware/deploy_quiet.py --host <你的打印机IP> --cfg quiet-firmware/90_quiet_alt55.cfg

# 一键停用并恢复原厂
python quiet-firmware/disable_quiet.py --host <你的打印机IP>
```

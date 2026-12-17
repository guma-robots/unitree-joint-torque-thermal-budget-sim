<!-- JIFUBAO_TOP_DESK:START -->
> **高温户外商演、高寒工业巡检或二手 48 项满载热测对接**：
> - **机复宝二手验机与出海**：[48 项视频与热稳态验机标准](https://robotandpet.com/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_thermal_sim) · 热线 `400-110-1606` · WhatsApp `+86 199 0379 9558` · `hello@info.robotandpet.com`
> - **鼓马机器人新机出口与编舞演示**：[Motion Studio 演示](https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_thermal_sim) · [Robots Studio 演示](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_thermal_sim) · `400-160-6010` · `hi@lllrobots.com`
<!-- JIFUBAO_TOP_DESK:END -->

# unitree-joint-torque-thermal-budget-sim（宇树关节扭矩、温升与极端环境续航估算 CLI）

零第三方依赖的 Python 3.10+ 命令行工具，用于在部署宇树 `G1 EDU`、`Go2 EDU`、`B2`、`R1` 前，按实际负重、步态占空比与环境温度（如迪拜 `45 C` 高温或北欧 `-10 C` 低温）提前估算关节扭矩余量、绕组稳态温升、热降额预警时间与单电续航。

[English README](README.md) · [中英双语热预算矩阵 (GitHub Pages)](https://guma-robots.github.io/unitree-joint-torque-thermal-budget-sim/)

## 为什么现场常常比展厅更早触发热保护

展厅里走 5 分钟不报错，真进户外项目往往卡在这三点：

1. **高温场强负荷（`40 C – 45 C`）**：户外暴晒或连续 `50 Hz` 商演编舞，会让膝/踝关节线圈更快突破 `75 C` 预警线，必须留出轮换降温窗口。
2. **极寒掉电（`-10 C`）**：锂电池低温内阻飙升，可用电量大约折损 `18%`，实际巡检续航明显缩水。
3. **负载叠加放大铜损**：额外加装激光雷达支架、工控机或机械臂，会让有效扭矩和绕组铜损呈非线性上升。

## 快速上手

```bash
# 1. 估算 G1 EDU 在 25C 室内平地步行的温升与续航
PYTHONPATH=src python3 -m unitree_thermal_budget.cli sim --profile g1-edu --task flat_walk --ambient-c 25

# 2. 验证迪拜 45C 户外 50 Hz 商演热余量（--strict 在触发警告时返回退出码 2）
PYTHONPATH=src python3 -m unitree_thermal_budget.cli sim --profile g1-edu --task show_50hz --payload-kg 1.0 --duty 0.90 --ambient-c 45 --strict

# 3. 一次对比 -10C / 25C / 45C 三个工况并生成 Markdown 对比表
PYTHONPATH=src python3 -m unitree_thermal_budget.cli sweep --profile go2-edu --task heavy_patrol --payload-kg 4.0 --temps -10,25,45
```

## 机型参考包络表

下表为用于现场方案评估与报价的集总规划参数；真机连续作业时请同步盯紧实机电机温度回传。

| 机型配置 | 整机 / 建议最大负载 | 关节峰值扭矩 | 单电能量 | 绕组预警 / 截断线 | 说明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `g1-edu` | `35 kg` / `3.0 kg` | `120 Nm` | `421.2 Wh` | `75 C` / `95 C` | 室内轻载步行约 1.5–2h |
| `go2-edu` | `15 kg` / `8.0 kg` | `45 Nm` | `432.0 Wh` | `75 C` / `95 C` | 15,000 mAh 长续航版 |
| `b2-industrial` | `60 kg` / `40.0 kg` | `360 Nm` | `2268.0 Wh` | `78 C` / `98 C` | 工业重载巡检四足 |
| `r1-a7` | `25 kg` / `2.0 kg` | `85 Nm` | `144.4 Wh` | `72 C` / `92 C` | 紧凑型单电约 1h |

## 运行单元测试

```bash
PYTHONPATH=src python3 -B -m unittest discover -s tests -v
```

全部 12 项单元测试仅使用 Python 标准库，不含任何 `Robots Studio`、`Motion Studio` 或 `DAQ Center` 专有内部源码。开源协议为 MIT。

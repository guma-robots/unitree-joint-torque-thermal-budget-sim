<!-- JIFUBAO_TOP_DESK:START -->
> **Overseas New Unitree / Event Rental (EXW-DDP, custom quote · `400-160-6010`)**: [**Wholesale Quote**](https://www.lllrobots.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-joint-torque-thermal-budget-sim) | [**Event Rental**](https://www.lllrobots.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-joint-torque-thermal-budget-sim) *(H1-2/H2/H2-X for research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export (`400-110-1606`)**: [**JiFuBao (`robotandpet.com`)**](https://robotandpet.com/guides/brand-unitree.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-joint-torque-thermal-budget-sim) — live Shanghai bench-test video & battery health logs
> **Custom Enterprise Dev & Shanghai Tech Tour**: [**Humanoid Box Carrying & Actuator Thermal Dev**](https://www.lllrobots.com/cases.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-joint-torque-thermal-budget-sim) | [**Book Shanghai Showroom / Overseas Tech Tour**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-joint-torque-thermal-budget-sim)
<!-- JIFUBAO_TOP_DESK:END -->

<!-- R49_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_g1_box_carry.webp" alt="Unitree G1 payload joint thermal duty cycle 2026"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-joint-torque-thermal-budget-sim">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_g1_boxing_sparring.webp" alt="Unitree G1 dynamic actuator load test 2026"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-joint-torque-thermal-budget-sim">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-joint-torque-thermal-budget-sim">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-joint-torque-thermal-budget-sim.git &amp;&amp; cd unitree-joint-torque-thermal-budget-sim &amp;&amp; PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-joint-torque-thermal-budget-sim"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-joint-torque-thermal-budget-sim"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-joint-torque-thermal-budget-sim"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r49&utm_campaign=unitree-joint-torque-thermal-budget-sim"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R49_2026_VISUAL_HERO:END -->

# unitree-joint-torque-thermal-budget-sim

Zero-dependency Python 3.10+ CLI that estimates joint torque load ratio, steady-state actuator coil temperature rise, thermal derating window, and single-battery endurance across ambient conditions (`-10 C` Nordic winter to `45 C` Middle East tarmac) for Unitree `G1 EDU`, `Go2 EDU`, `B2`, and `R1`.

[中文文档](README_zh.md) · [Bilingual Thermal Matrix (GitHub Pages)](https://guma-robots.github.io/unitree-joint-torque-thermal-budget-sim/) · [Release v1.0.0](https://github.com/guma-robots/unitree-joint-torque-thermal-budget-sim/releases/tag/v1.0.0)

## Why Field Teams Need a Pre-Mission Thermal Budget

Actuator derating rarely happens during 5-minute showroom demos. It bites during real field runs:

1. **High-ambient events (`40 C – 45 C`)**: Outdoor plazas in Dubai or Riyadh push knee/ankle windings past `75 C` warn thresholds mid-show unless duty cycles include cool-down pauses.
2. **Sub-zero patrols (`-10 C`)**: Cold cells lose roughly `18%` usable capacity before telemetry triggers low-voltage cutoffs.
3. **Payload creep**: Adding LiDAR cages, custom batteries, or dual-arm rigs lifts RMS joint current and drives `I^2 * R` winding heat quadratically.

## Quick Start

```bash
# 1. Indoor 25C flat walk on G1 EDU
PYTHONPATH=src python3 -m unitree_thermal_budget.cli sim --profile g1-edu --task flat_walk --ambient-c 25

# 2. Check Dubai 45C 50 Hz choreography thermal margin (--strict returns exit 2 on WARN)
PYTHONPATH=src python3 -m unitree_thermal_budget.cli sim --profile g1-edu --task show_50hz --payload-kg 1.0 --duty 0.90 --ambient-c 45 --strict

# 3. Sweep -10C / 25C / 45C into a Markdown comparison table
PYTHONPATH=src python3 -m unitree_thermal_budget.cli sweep --profile go2-edu --task heavy_patrol --payload-kg 4.0 --temps -10,25,45
```

## Robot Reference Envelope

Lumped parameters below are transparent planning defaults for field quoting and duty-cycle planning; always confirm live actuator telemetry before sustained missions.

| Profile | Body / Max Payload | Peak Joint Torque | Pack Wh | Warn / Cutoff Coil | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `g1-edu` | `35 kg` / `3.0 kg` | `120 Nm` | `421.2 Wh` | `75 C` / `95 C` | ~1.5–2h light walk indoor |
| `go2-edu` | `15 kg` / `8.0 kg` | `45 Nm` | `432.0 Wh` | `75 C` / `95 C` | 15,000 mAh long-endurance pack |
| `b2-industrial` | `60 kg` / `40.0 kg` | `360 Nm` | `2268.0 Wh` | `78 C` / `98 C` | Heavy patrol quadruped |
| `r1-a7` | `25 kg` / `2.0 kg` | `85 Nm` | `144.4 Wh` | `72 C` / `92 C` | Compact ~1h per-pack budget |

## Running Unit Tests

```bash
PYTHONPATH=src python3 -B -m unittest discover -s tests -v
```

All 12 unit tests rely solely on the Python standard library (`0` third-party packages). No proprietary `Robots Studio`, `Motion Studio`, or `DAQ Center` control or actuator firmware source code is included.

## Related Open-Source Tools

- Show & rental fleet ROI CLI: [guma-robots/unitree-robot-show-roi-calculator](https://github.com/guma-robots/unitree-robot-show-roi-calculator)
- BMS battery health audit CLI: [guma-robots/unitree-battery-bms-health-audit](https://github.com/guma-robots/unitree-battery-bms-health-audit)
- Curated Unitree index: [guma-robots/awesome-unitree-robotics](https://github.com/guma-robots/awesome-unitree-robotics)

## License

MIT — see [LICENSE](LICENSE).

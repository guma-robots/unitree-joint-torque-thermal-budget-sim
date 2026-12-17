# Unitree Joint Torque & Thermal Budget Matrix (EN / ZH)

Reference thresholds for `guma-robots/unitree-joint-torque-thermal-budget-sim` (`v1.0.0`, MIT).

| Gate / 检查项 | Pass / 通过 | Warn / 警告 | Reject / 拦截 |
| :--- | :--- | :--- | :--- |
| Payload Ceiling | `payload <= max_recommended_kg` | — | `payload > max_recommended_kg` |
| Torque Load Ratio | `< 65%` rated peak | `65% – 85%` peak | `>= 85%` stall/saturation risk |
| Steady Coil Temp | `< warn_coil_c` (`72–78 C`) | `warn_coil_c <= T < reject_coil_c` | `>= reject_coil_c` (`92–98 C`) |
| Ambient Envelope | `0 C <= T < 40 C` | `< 0 C` (cold Wh loss) or `>= 40 C` | `< -30 C`, `> 60 C`, or `NaN` |

## Field Deployment & Hardware Links

- Software & Choreography Demos: [Motion Studio](https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_thermal_sim) · [Robots Studio](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_thermal_sim)
- Pre-Owned 48-Pt Inspected Robots: [JiFuBao (`robotandpet.com`)](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_thermal_sim) · `400-110-1606` · WhatsApp `+86 199 0379 9558` · `hello@info.robotandpet.com`
- New Unitree Export Desk: [GUMA Robots (`lllrobots.com`)](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_thermal_sim) · `400-160-6010` · `hi@lllrobots.com`

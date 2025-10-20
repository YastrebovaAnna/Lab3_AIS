import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import skfuzzy as fuzz
from skfuzzy import control as ctrl

print("ЗАВДАННЯ №2: СИСТЕМА КЕРУВАННЯ КОНДИЦІОНЕРОМ")

temp_err_universe = np.arange(-10, 10.1, 0.1)
velocity_universe = np.arange(-1, 1.01, 0.01)
output_universe = np.arange(-90, 91, 1)

temp_err = ctrl.Antecedent(temp_err_universe, 'temp_err')
velocity = ctrl.Antecedent(velocity_universe, 'velocity')
output_fan = ctrl.Consequent(output_universe, 'output_fan')

temp_err['дуже_холодна'] = fuzz.trapmf(temp_err_universe, [-10, -10, -6, -4])
temp_err['холодна'] = fuzz.trimf(temp_err_universe, [-5, -3, -1])
temp_err['в_нормі'] = fuzz.trimf(temp_err_universe, [-2, 0, 2])
temp_err['тепла'] = fuzz.trimf(temp_err_universe, [1, 3, 5])
temp_err['дуже_тепла'] = fuzz.trapmf(temp_err_universe, [4, 6, 10, 10])

velocity['від_ємна'] = fuzz.trapmf(velocity_universe, [-1, -1, -0.2, 0])
velocity['дорівнює_0'] = fuzz.trimf(velocity_universe, [-0.1, 0, 0.1])
velocity['додатня'] = fuzz.trapmf(velocity_universe, [0, 0.2, 1, 1])

output_fan['великий_вліво'] = fuzz.trapmf(output_universe, [-90, -90, -75, -45])
output_fan['невеликий_вліво'] = fuzz.trimf(output_universe, [-45, -30, -15])
output_fan['вимкнути'] = fuzz.trimf(output_universe, [-15, 0, 15])
output_fan['невеликий_вправо'] = fuzz.trimf(output_universe, [15, 30, 45])
output_fan['великий_вправо'] = fuzz.trapmf(output_universe, [45, 75, 90, 90])

fig, axes = plt.subplots(3, 1, figsize=(10, 10))
ax_temp = axes[0]
for label, mf in temp_err.terms.items():
    ax_temp.plot(temp_err_universe, mf.mf, label=label)
ax_temp.set_title('T: Різниця T (°C)', weight='bold')
ax_temp.legend(loc='upper right')

ax_vel = axes[1]
for label, mf in velocity.terms.items():
    ax_vel.plot(velocity_universe, mf.mf, label=label)
ax_vel.set_title('V: Швидкість зміни T (°C/хв)', weight='bold')
ax_vel.legend(loc='upper right')

ax_out = axes[2]
for label, mf in output_fan.terms.items():
    ax_out.plot(output_universe, mf.mf, label=label)
ax_out.set_title('Вихід: Кут повороту регулятора (°)', weight='bold')
ax_out.legend(loc='upper left')

plt.tight_layout()
plt.show()

rules = [
    ctrl.Rule(temp_err['дуже_тепла'] & velocity['додатня'], output_fan['великий_вліво']),
    ctrl.Rule(temp_err['дуже_тепла'] & velocity['від_ємна'], output_fan['невеликий_вліво']),
    ctrl.Rule(temp_err['тепла'] & velocity['додатня'], output_fan['великий_вліво']),
    ctrl.Rule(temp_err['тепла'] & velocity['від_ємна'], output_fan['вимкнути']),
    ctrl.Rule(temp_err['дуже_холодна'] & velocity['від_ємна'], output_fan['великий_вправо']),
    ctrl.Rule(temp_err['дуже_холодна'] & velocity['додатня'], output_fan['невеликий_вправо']),
    ctrl.Rule(temp_err['холодна'] & velocity['від_ємна'], output_fan['великий_вправо']),
    ctrl.Rule(temp_err['холодна'] & velocity['додатня'], output_fan['вимкнути']),
    ctrl.Rule(temp_err['дуже_тепла'] & velocity['дорівнює_0'], output_fan['великий_вліво']),
    ctrl.Rule(temp_err['тепла'] & velocity['дорівнює_0'], output_fan['невеликий_вліво']),
    ctrl.Rule(temp_err['дуже_холодна'] & velocity['дорівнює_0'], output_fan['великий_вправо']),
    ctrl.Rule(temp_err['холодна'] & velocity['дорівнює_0'], output_fan['невеликий_вправо']),
    ctrl.Rule(temp_err['в_нормі'] & velocity['додатня'], output_fan['невеликий_вліво']),
    ctrl.Rule(temp_err['в_нормі'] & velocity['від_ємна'], output_fan['невеликий_вправо']),
    ctrl.Rule(temp_err['в_нормі'] & velocity['дорівнює_0'], output_fan['вимкнути']),
]

ac_ctrl = ctrl.ControlSystem(rules)
ac_sim = ctrl.ControlSystemSimulation(ac_ctrl)

test_scenarios = [
    (6.0, 0.4, "Жара, t швидко росте (Правило 1)"),
    (-4.0, 0.0, "Холодно, стабільно (Правило 12) "),
    (0.5, 0.0, "Комфорт, стабільно (Правило 15)"),
    (1.5, -0.3, "Норма, t падає (Правило 14)"),
]

print("\n{:<30} {:>8} {:>8} {:>10}".format("Сценарій", "ΔT", "ΔV", "Кут (°)"))

for dt, dv, description in test_scenarios:
    ac_sim.input['temp_err'] = dt
    ac_sim.input['velocity'] = dv
    ac_sim.compute()
    output_angle = ac_sim.output['output_fan']
    print(f"{description:<35} {dt:>8.1f} {dv:>8.1f} {output_angle:>10.1f}")

n_surf = 30
temp_range = np.linspace(-10, 10, n_surf)
vel_range = np.linspace(-1, 1, n_surf)
Temp_mesh, Vel_mesh = np.meshgrid(temp_range, vel_range)
Output_surf = np.zeros_like(Temp_mesh)

for i in range(len(temp_range)):
    for j in range(len(vel_range)):
        ac_sim.input['temp_err'] = Temp_mesh[j, i]
        ac_sim.input['velocity'] = Vel_mesh[j, i]
        try:
            ac_sim.compute()
            Output_surf[j, i] = ac_sim.output['output_fan']
        except:
            Output_surf[j, i] = 0

fig = plt.figure(figsize=(10, 7))
ax = fig.add_subplot(111, projection='3d')
surf = ax.plot_surface(Temp_mesh, Vel_mesh, Output_surf,
                       cmap='viridis', alpha=0.9, edgecolor='none')
ax.set_xlabel('Різниця T (°C)')
ax.set_ylabel('Швидкість зміни T (°C/хв)')
ax.set_zlabel('Вихідний вплив (°)')
ax.set_title('Поверхня  керування кондиціонером', fontsize=14, weight='bold')
ax.set_zlim(-90, 90)
fig.colorbar(surf, shrink=0.5, aspect=10)
plt.tight_layout()
plt.show()

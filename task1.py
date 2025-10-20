import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import skfuzzy as fuzz
from skfuzzy import control as ctrl

print("ЗАВДАННЯ №1: СИСТЕМА КЕРУВАННЯ КРАНАМИ ГАРЯЧОЇ І ХОЛОДНОЇ ВОДИ")

temperatura = ctrl.Antecedent(np.arange(0, 101, 1), 'temperatura')
napir = ctrl.Antecedent(np.arange(0, 21, 0.5), 'napir')
kran_hot = ctrl.Consequent(np.arange(-90, 91, 1), 'kran_hot')
kran_cold = ctrl.Consequent(np.arange(-90, 91, 1), 'kran_cold')

temperatura['холодна'] = fuzz.trapmf(temperatura.universe, [0, 0, 15, 30])
temperatura['прохолодна'] = fuzz.trimf(temperatura.universe, [20, 32.5, 45])
temperatura['тепла'] = fuzz.trimf(temperatura.universe, [35, 47.5, 60])
temperatura['не_дуже_гаряча'] = fuzz.trimf(temperatura.universe, [50, 62.5, 75])
temperatura['гаряча'] = fuzz.trapmf(temperatura.universe, [65, 80, 100, 100])

fig, ax = plt.subplots(figsize=(12, 5))
for label, mf in temperatura.terms.items():
    ax.plot(temperatura.universe, mf.mf, label=label)
ax.set_title('Функції належності для температури води', fontsize=14, weight='bold')
ax.set_xlabel('Температура (°C)')
ax.set_ylabel('Ступінь належності')
ax.legend(loc='best')
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

napir['слабий'] = fuzz.trapmf(napir.universe, [0, 0, 4, 8])
napir['не_дуже_сильний'] = fuzz.trimf(napir.universe, [5, 10, 15])
napir['сильний'] = fuzz.trapmf(napir.universe, [12, 16, 20, 20])

fig, ax = plt.subplots(figsize=(12, 5))
for label, mf in napir.terms.items():
    ax.plot(napir.universe, mf.mf, label=label)
ax.set_title('Функції належності для напору води', fontsize=14, weight='bold')
ax.set_xlabel('Напір (л/хв)')
ax.set_ylabel('Ступінь належності')
ax.legend(loc='best')
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

for kran in [kran_hot, kran_cold]:
    kran['великий_вліво'] = fuzz.trapmf(kran.universe, [-90, -90, -75, -45])
    kran['середній_вліво'] = fuzz.trimf(kran.universe, [-60, -45, -30])
    kran['невеликий_вліво'] = fuzz.trimf(kran.universe, [-45, -30, -15])
    kran['залишити'] = fuzz.trimf(kran.universe, [-15, 0, 15])
    kran['невеликий_вправо'] = fuzz.trimf(kran.universe, [15, 30, 45])
    kran['середній_вправо'] = fuzz.trimf(kran.universe, [30, 45, 60])
    kran['великий_вправо'] = fuzz.trapmf(kran.universe, [45, 75, 90, 90])

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8))
for label, mf in kran_hot.terms.items():
    ax1.plot(kran_hot.universe, mf.mf, label=label)
for label, mf in kran_cold.terms.items():
    ax2.plot(kran_cold.universe, mf.mf, label=label)

ax1.set_title('Функції належності для крану гарячої води', fontsize=12, weight='bold')
ax1.set_xlabel('Кут повороту (°)')
ax1.set_ylabel('Ступінь належності')
ax1.legend(loc='upper left', fontsize=8)
ax1.grid(True, alpha=0.3)

ax2.set_title('Функції належності для крану холодної води', fontsize=12, weight='bold')
ax2.set_xlabel('Кут повороту (°)')
ax2.set_ylabel('Ступінь належності')
ax2.legend(loc='upper left', fontsize=8)
ax2.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

rules = []

rules.append(ctrl.Rule(temperatura['гаряча'] & napir['сильний'], kran_hot['середній_вліво']))
rules.append(ctrl.Rule(temperatura['гаряча'] & napir['сильний'], kran_cold['середній_вправо']))

rules.append(ctrl.Rule(temperatura['гаряча'] & napir['не_дуже_сильний'], kran_cold['середній_вправо']))

rules.append(ctrl.Rule(temperatura['не_дуже_гаряча'] & napir['сильний'], kran_hot['невеликий_вліво']))

rules.append(ctrl.Rule(temperatura['не_дуже_гаряча'] & napir['слабий'], kran_hot['невеликий_вправо']))
rules.append(ctrl.Rule(temperatura['не_дуже_гаряча'] & napir['слабий'], kran_cold['невеликий_вправо']))

rules.append(ctrl.Rule(temperatura['тепла'] & napir['не_дуже_сильний'], kran_hot['залишити']))
rules.append(ctrl.Rule(temperatura['тепла'] & napir['не_дуже_сильний'], kran_cold['залишити']))

rules.append(ctrl.Rule(temperatura['прохолодна'] & napir['сильний'], kran_hot['середній_вправо']))
rules.append(ctrl.Rule(temperatura['прохолодна'] & napir['сильний'], kran_cold['середній_вліво']))

rules.append(ctrl.Rule(temperatura['прохолодна'] & napir['не_дуже_сильний'], kran_hot['середній_вправо']))
rules.append(ctrl.Rule(temperatura['прохолодна'] & napir['не_дуже_сильний'], kran_cold['невеликий_вліво']))

rules.append(ctrl.Rule(temperatura['холодна'] & napir['слабий'], kran_hot['великий_вправо']))

rules.append(ctrl.Rule(temperatura['холодна'] & napir['сильний'], kran_hot['середній_вліво']))
rules.append(ctrl.Rule(temperatura['холодна'] & napir['сильний'], kran_cold['середній_вправо']))

rules.append(ctrl.Rule(temperatura['тепла'] & napir['сильний'], kran_hot['невеликий_вліво']))
rules.append(ctrl.Rule(temperatura['тепла'] & napir['сильний'], kran_cold['невеликий_вліво']))

rules.append(ctrl.Rule(temperatura['тепла'] & napir['слабий'], kran_hot['невеликий_вправо']))
rules.append(ctrl.Rule(temperatura['тепла'] & napir['слабий'], kran_cold['невеликий_вправо']))

print(f" Всього створено {len(rules)} правил (11 евристичних правил).")

water_ctrl = ctrl.ControlSystem(rules)
water_sim = ctrl.ControlSystemSimulation(water_ctrl)

print("\nТестування системи")
test_scenarios = [
    (80, 15, "Гаряча/Сильний"),  # Правило 1
    (75, 10, "Гаряча/Середній"),  # Правило 2
    (45, 7, "Тепла/Слабий"),  # Правило 11
    (35, 12, "Тепла/Сильний"),  # Правило 10
    (25, 15, "Прохолодна/Сильний"),  # Правило 6
    (15, 5, "Холодна/Слабий"),  # Правило 8
    (50, 10, "Не дуже гаряча/Середній"),  # Активація кількох правил
]
print("{:<30} {:>8} {:>8} {:>10} {:>10}".format(
    "Сценарій", "Темп.", "Напір", "Hot (°)", "Cold (°)"))

for temp, nap, description in test_scenarios:
    water_sim.input['temperatura'] = temp
    water_sim.input['napir'] = nap
    water_sim.compute()

    try:
        hot_angle = water_sim.output['kran_hot']
    except KeyError:
        hot_angle = 0.0

    try:
        cold_angle = water_sim.output['kran_cold']
    except KeyError:
        cold_angle = 0.0

    print(f"{description:<30} {temp:>8.1f} {nap:>8.1f} {hot_angle:>10.1f} {cold_angle:>10.1f}")
print("-" * 60)

print("\nПобудова поверхонь та контурних графіків")
temp_range = np.linspace(0, 100, 30)
napir_range = np.linspace(0, 20, 30)
Temp_mesh, Napir_mesh = np.meshgrid(temp_range, napir_range)
Hot_output = np.zeros_like(Temp_mesh)
Cold_output = np.zeros_like(Temp_mesh)

for i in range(len(temp_range)):
    for j in range(len(napir_range)):
        water_sim.input['temperatura'] = Temp_mesh[j, i]
        water_sim.input['napir'] = Napir_mesh[j, i]
        try:
            water_sim.compute()
            Hot_output[j, i] = water_sim.output['kran_hot']
            Cold_output[j, i] = water_sim.output['kran_cold']
        except:
            Hot_output[j, i] = 0
            Cold_output[j, i] = 0

fig = plt.figure(figsize=(16, 6))
ax1 = fig.add_subplot(121, projection='3d')
surf1 = ax1.plot_surface(Temp_mesh, Napir_mesh, Hot_output, cmap='Reds', alpha=0.8, edgecolor='none')
ax1.set_xlabel('Температура (°C)')
ax1.set_ylabel('Напір (л/хв)')
ax1.set_zlabel('Кут повороту (°)')
ax1.set_title('Керування краном ГАРЯЧОЇ води (3D)', fontsize=12, weight='bold')
fig.colorbar(surf1, ax=ax1, shrink=0.5, aspect=10)

ax2 = fig.add_subplot(122, projection='3d')
surf2 = ax2.plot_surface(Temp_mesh, Napir_mesh, Cold_output, cmap='Blues', alpha=0.8, edgecolor='none')
ax2.set_xlabel('Температура (°C)')
ax2.set_ylabel('Напір (л/хв)')
ax2.set_zlabel('Кут повороту (°)')
ax2.set_title('Керування краном ХОЛОДНОЇ води (3D)', fontsize=12, weight='bold')
fig.colorbar(surf2, ax=ax2, shrink=0.5, aspect=10)
plt.tight_layout()
plt.show()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
contour1 = ax1.contourf(Temp_mesh, Napir_mesh, Hot_output, levels=15, cmap='Reds', alpha=0.8)
ax1.set_title('Кран ГАРЯЧОЇ води (Контурний графік)', fontsize=12, weight='bold')
fig.colorbar(contour1, ax=ax1, label='Кут повороту (°)')

contour2 = ax2.contourf(Temp_mesh, Napir_mesh, Cold_output, levels=15, cmap='Blues', alpha=0.8)
ax2.set_title('Кран ХОЛОДНОЇ води (Контурний графік)', fontsize=12, weight='bold')
fig.colorbar(contour2, ax=ax2, label='Кут повороту (°)')

for ax in [ax1, ax2]:
    ax.set_xlabel('Температура (°C)', fontsize=11)
    ax.set_ylabel('Напір (л/хв)', fontsize=11)
    ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

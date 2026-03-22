import random

# --- Налаштування симуляції ---
NUM_ORDERS = 100
TRAFFIC_PENALTY_VANS = 1.5  # Затори уповільнюють фургони на 50% на коротких дистанціях
BIKE_MAX_WEIGHT = 15  # Максимальна вага для велосипеда (кг)
BIKE_MAX_DIST = 5  # Ефективна зона велосипеда (км)


class Order:
    def __init__(self, order_id):
        self.order_id = order_id
        # Випадкова відстань (від 1 до 20 км) та вага (від 1 до 50 кг)
        self.distance = random.uniform(1, 20)
        self.weight = random.uniform(1, 50)
        self.is_peak_hour = random.choice([True, False])


def simulate_homogeneous(orders):
    """
    Лише фургони, штатні кур'єри, проста черга (без сортування).
    """
    total_time = 0
    total_cost = 0
    late_deliveries = 0

    for order in orders:  # Простий алгоритм: беремо як є
        # Фургони страждають від заторів у центрі (на коротких дистанціях)
        time_multiplier = TRAFFIC_PENALTY_VANS if order.distance < 7 else 1.0

        delivery_time = (order.distance * 3) * time_multiplier  # Базовий час 3 хв/км
        cost = 50 + (order.distance * 10)  # 50 грн фіксовано + 10 грн/км

        # Якщо година пік, фургон стоїть у заторі, ризик запізнення
        if order.is_peak_hour:
            delivery_time += 20
            late_deliveries += 1

        total_time += delivery_time
        total_cost += cost

    return {"cost": total_cost, "time": total_time, "late": late_deliveries}


def simulate_heterogeneous(orders):
    """
    Комбінований підхід: Фургони + Велосипеди (Технологічний),
    Фрілансери в пік (Організаційний), Смарт-сортування (Інформаційний).
    """
    total_time = 0
    total_cost = 0
    late_deliveries = 0

    # Інформаційний підхід: розумне сортування алгоритмом
    # Спочатку обробляємо легкі та близькі замовлення, щоб віддати їх велосипедам
    sorted_orders = sorted(orders, key=lambda x: (x.weight, x.distance))

    for order in sorted_orders:
        if order.weight <= BIKE_MAX_WEIGHT and order.distance <= BIKE_MAX_DIST:
            # Технологічний підхід: Електровелосипед (не боїться заторів, дешевший)
            delivery_time = order.distance * 4  # Трохи повільніше за порожній фургон, але стабільно
            cost = 20 + (order.distance * 5)  # Дешевше в експлуатації
        else:
            # Технологічний підхід: Фургон (для важких і далеких)
            delivery_time = order.distance * 3
            cost = 50 + (order.distance * 10)

            # Організаційний підхід: підключення краудсорс-кур'єрів у години пік
            if order.is_peak_hour:
                # Замість заторів віддаємо фрілансеру з власною машиною в тому ж районі
                delivery_time -= 5
                cost += 30  # Премія фрілансеру, але економимо на штрафах за запізнення
            else:
                if order.distance < 7:  # Тільки штатні фургони страждають у центрі
                    delivery_time *= TRAFFIC_PENALTY_VANS

        # Перевірка на запізнення (умовний ліміт 60 хвилин)
        if delivery_time > 60:
            late_deliveries += 1

        total_time += delivery_time
        total_cost += cost

    return {"cost": total_cost, "time": total_time, "late": late_deliveries}


def main():
    # Генеруємо однакові дані для обох підходів
    random.seed(42)  # Для відтворюваності результатів
    orders = [Order(i) for i in range(1, NUM_ORDERS + 1)]

    print("Замовлень: 100")

    # Запуск однорідної моделі
    homo_res = simulate_homogeneous(orders)
    print("\n1. Однорідний підхід (Тільки фургони, проста черга):")
    print(f"Загальна вартість: {homo_res['cost']:.2f} грн")
    print(f"Загальний витрачений час: {homo_res['time']:.2f} хв")
    print(f"Кількість запізнень: {homo_res['late']} шт.")

    # Запуск різнотипної моделі
    hetero_res = simulate_heterogeneous(orders)
    print("\n2. Різнотипний підхід (Фургони+Велосипеди, Штатні+Фрілансери, Смарт-розподіл):")
    print(f"Загальна вартість: {hetero_res['cost']:.2f} грн")
    print(f"Загальний витрачений час: {hetero_res['time']:.2f} хв")
    print(f"Кількість запізнень: {hetero_res['late']} шт.")

    # Розрахунок ефективності
    cost_saved = homo_res['cost'] - hetero_res['cost']
    time_saved = homo_res['time'] - hetero_res['time']
    late_reduced = homo_res['late'] - hetero_res['late']

    print("\nВисновки")
    print(f"Економія коштів: {cost_saved:.2f} грн ({(cost_saved / homo_res['cost']) * 100:.1f}%)")
    print(f"Економія часу: {time_saved:.2f} хв ({(time_saved / homo_res['time']) * 100:.1f}%)")
    print(f"Зменшення запізнень на: {late_reduced} шт.")


if __name__ == "__main__":
    main()
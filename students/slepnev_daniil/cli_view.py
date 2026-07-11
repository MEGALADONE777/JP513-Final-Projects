#Автор: Слепнёв Даниил
def print_calendar_grind(progress_data: dict):
    days = progress_data["days"]
    matrix = progress_data["matrix"]

    if not matrix:
        print("\nУ вас нет созданных привычек для отображения прогресса.")
        return

    print("\n" + "=" * 10 + "КАЛЕНДАРНАЯ СЕТКА ПРОГРЕССА ЗА 7 ДНЕЙ" + "=" * 10)

    #шапка с датами
    header = f"{'Название привычки':<20} |"
    header += "| ".join([d.strftime("%m-%d") for d in days])
    print(header)
    print("=" * len(header))

    #строки привычек
    for title, checks in matrix.items():
        row_icons = ["✔" if check else "✘" for check in checks]
        formatted_icons = "  |  ".join(row_icons)
        print(f"{title:<20} |  {formatted_icons}  |")
        print("=" * len(header) + "\n")

def print_user_profile(user_data: dict):
    print("\n" + "=" * 15 + "ПРОФИЛЬ ПЕРСОНАЖА" + "=" * 15)
    print(f"Игрок: {user_data['username']}")

    #подсчет нужного опыта для шкалы
    xp_needed = user_data['level'] * 100

    percent = (user_data['experience'] / xp_needed) if xp_needed > 0 else 0
    progress  = int(percent * 10)
    progress_view = "■" * progress + "□" * (10 - progress)
    print(f" Опыт: {user_data['experience']}/{xp_needed} XP [{progress_view}]")

    if user_data['skills']:
        print("Прокаченные навыки по категориям:")
        for category, lvl in user_data['skills'].items():
            print(f" --- {category}: Level {lvl}")
    print("=" * 49)

def print_habits_list(habits_list):
    print("\n" + "=" * 10 + " ТЕКУЩИЕ ПРИВЫЧКИ " + "=" * 10)
    if not habits_list:
        print("Список привычек пуст. Добавьте новую через меню.")
        return
    for i, h in enumerate(habits_list, 1):
        print(f"{i}. [{h.category}] {h.title} (Текущий страйк: {h.current_streak}, Максимальный страйк: {h.max_streak})")
    print("=" * 38)


def print_menu():
    print("\n" + "=" * 15 + " ГЛАВНОЕ МЕНЮ " + "=" * 15)
    print("1. Мой профиль и привычки")
    print("2. Отметить выполнение")
    print("3. Создать новую привычку")
    print("4. Удалить привычку")
    print("5. Выход")
    print("=" * 44)
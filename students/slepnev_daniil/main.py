#Автор: Слепнёв Даниил
from datetime import date
import json
import os
import classes
import cli_view

FILENAME = "habits.json"

def load_manager():
    # if файла нет, возвращаем пустой файл
    if not os.path.exists(FILENAME):
        return classes.HabitManager(user=None)

    with open(FILENAME, "r", encoding="utf-8") as f:
        raw = json.load(f)

    # восстановление объекта персонажа из JSON
    u_data = raw["user"]
    user_obj = classes.UserCharacter(
        username=u_data["username"],
        level=u_data["level"],
        experience=u_data["experience"],
        skills=u_data["skills"]
    )

    manager = classes.HabitManager(user=user_obj)

    # восстановление списка привычек
    for h in raw["habits"]:
        habit_obj = classes.Habit(
            title=h["title"],
            description=h["description"],
            category=h["category"],
            schedule_type=h["schedule_type"],
            schedule_days=h["schedule_days"]
        )

        habit_obj.creation_date = date.fromisoformat(h["creation_date"])
        habit_obj.dates_completed = [date.fromisoformat(d) for d in h["dates_completed"]]
        habit_obj.max_streak = h["max_streak"]
        habit_obj.current_streak = h["current_streak"]

        manager.habits.append(habit_obj)

    return manager


def save_manager(manager):
    if manager.user is None:
        return

    # сериализация данных
    export_data = {
        "user": manager.user.to_dict(),
        "habits": [h.to_dict() for h in manager.habits]
    }

    with open(FILENAME, "w", encoding="utf-8") as f:
        json.dump(export_data, f, ensure_ascii=False, indent=2)


def create_profile(manager):
    print("\n=== РЕГИСТРАЦИЯ НОВОГО ПОЛЬЗОВАТЕЛЯ ===")
    username = input("Введите username: ").strip()
    while not username:
        username = input("Имя не может быть пустым: ").strip()

    # инициализация нового персонажа
    manager.user = classes.UserCharacter(
        username=username,
        level=1,
        experience=0,
        skills={"Спорт": 1, "Интеллект": 1, "Быт": 1}
    )
    save_manager(manager)


def handle_complete(manager):
    if not manager.habits:
        print("\nУ вас нет созданных привычек!")
        return

    today = date.today()
    #привычки которые еще не выполнены сегодня
    uncompleted_habits = [h for h in manager.habits if today not in h.dates_completed]

    if not uncompleted_habits:
        print("\nВсе привычки на сегодня уже выполнены!")
        return

    # вывод списка через cli_view
    cli_view.print_habits_list(uncompleted_habits)

    try:
        choice = int(input("\nКакая привычка выполнена? Введите номер: ")) - 1
        if 0 <= choice < len(uncompleted_habits):
            target_habit = uncompleted_habits[choice]

            result = manager.complete_habit(target_habit.title)

            if result["status"] == "success":
                print(f"\nУспешно! Начислено: {result['xp_gained']} XP.")
                print(f"Текущий страйк привычки: {target_habit.current_streak}")

                if result["is_level_up"]:
                    print("\n LEVEL UP! Уровень повышен! ")
            else:
                print(f"\nОшибка: {result['message']}")
        else:
            print("Нет привычки под таким номером.")
    except ValueError:
        print("Ошибка ввода. Нужно ввести целое число.")


def handle_add(manager):
    print("\n--- СОЗДАНИЕ ПРИВЫЧКИ ---")

    title = input("Название: ").strip()
    while any(h.title.lower() == title.lower() for h in manager.habits):
        print("\nПривычка с таким названием уже создана, выберете другое название\n")
        title = input("Название: ").strip()
    desc = input("Описание: ").strip()
    cat = input("Категория: ").strip()

    if not title or not cat:
        print("Название и категория не могут быть пустыми.")
        return


    print("Выберите тип расписания (1 - Каждый день, 2 - Выборочно): ")
    stype_choice = input("Пункт: ").strip()

    schedule_days = []

    if stype_choice == "2":
        schedule_type = "custom"

        #пока пользователь не введет корректные дни
        while True:
            try:
                user_input = input("Введите номера дней через пробел (0 - Пн, 6 - Вс): ")

                days = [int(d) for d in user_input.split()]

                #if список пустой
                if not days:
                    print("Вы не ввели ни одного дня! Попробуйте еще раз.")
                    continue

                if all(0 <= d <= 6 for d in days):

                    schedule_days = days
                    break
                else:
                    print("Ошибка: в неделе только 7 дней! Используйте индексы от 0 до 6.")

            except ValueError:
                #if пользователь ввёл буквы
                print("Ошибка: введите только ЦИФРЫ через пробел!")
    else:
        schedule_type = "everyday"
        schedule_days = [0, 1 ,2 ,3 ,4 ,5 ,6]

    #метод добавления привычки
    manager.add_habit(title, desc, cat, schedule_type, schedule_days)
    print(f"Привычка '{title}' добавлена!")

def handle_delete(manager):
    if not manager.habits:
        print("\nСписок привычек пуст.")
        return

    cli_view.print_habits_list(manager.habits)
    title = input("\nВведите точное название привычки для удаления: ").strip()
    if title:
        #метод удаления
        manager.delete_habit(title)
        print(f"Привычка '{title}' удалена.")


def main():
    manager = load_manager()

    #Принудительная регистрация при отсутствии профиля
    if manager.user is None:
        create_profile(manager)

    #метод проверки штрафов за пропущенные дни запускается при старте
    penalties = manager.update_streaks_and_penalties()
    if penalties:
        print("\n--- Проверка пропущенных дней ---")
        for log in penalties:
            print(f"[Внимание] {log}")

    # Бесконечный цикл текстового меню
    while True:
        try:
            cli_view.print_menu()
            choice = input("Выбери пункт (1-5): ").strip()

            if choice == "1":
                #передача словарь через to_dict()
                cli_view.print_user_profile(manager.user.to_dict())
                cli_view.print_habits_list(manager.habits)

                #передача структуры из  get_progress_data()
                progress_data = manager.get_progress_data()
                cli_view.print_calendar_grind(progress_data)

            elif choice == "2":
                handle_complete(manager)
            elif choice == "3":
                handle_add(manager)
            elif choice == "4":
                handle_delete(manager)
            elif choice == "5":
                save_manager(manager)
                print("\nДанные успешно сохранены в habits.json. Пока!")
                break
            else:
                print("Неверный ввод. Введите число от 1 до 5.")
        except Exception as e:
            print(f"Произошла ошибка в интерфейсе: {e}. продолжение работы.")

if __name__ == "__main__":
    main()

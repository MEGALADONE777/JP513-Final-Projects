#Автор: Слепнёв Даниил
import datetime

class Habit:
    def __init__(self, title : str,
            description : str,
            category : str,
            schedule_type: str,
            schedule_days: list[int]):

        self.title = title
        self.description = description
        self.category = category
        self.schedule_type = schedule_type
        self.schedule_days = schedule_days

        self.creation_date = datetime.date.today()
        self.dates_completed = []

        self.max_streak =  int(0)
        self.current_streak = int(0)

    def check_in(self, date = None):

        # if нет даты то использовать сегодняшнюю
        if date is None:
            date = datetime.date.today()
        #if дата пришла строкой - перевод в объект дата
        elif isinstance(date, str):
            date = datetime.date.fromisoformat(date)

        self.dates_completed.append(date)
        self.current_streak += 1

        # проверка на всякий случай
        # if серия больше максимальной, то максимальная серия равна текущей
        if self.current_streak > self.max_streak:
            self.max_streak = self.current_streak

    # сериализация для JSON
    def to_dict(self) -> dict:
        return {
            "title" : self.title,
            "description" : self.description,
            "category" : self.category,
            "schedule_type" : self.schedule_type,
            "schedule_days" : self.schedule_days,
            "creation_date" : self.creation_date.isoformat(),
            "dates_completed" : [d.isoformat() for d in self.dates_completed],
            "max_streak" : self.max_streak,
            "current_streak" : self.current_streak
        }

class HabitManager:
    def __init__(self, user):
        self.user = user
        self.habits = []

    #создание и добавление новой привычки
    def add_habit(self, title: str, description: str, category: str, schedule_type: str, schedule_days: list[int] = None):
        new_habit = Habit(title, description, category, schedule_type, schedule_days)
        self.habits.append(new_habit)

    #удалить привычку по названию
    def delete_habit(self, title: str):
        self.habits = [habit for habit in self.habits if habit.title != title]

    def complete_habit(self, title: str)  -> dict:
        for habit in self.habits:
            if habit.title == title:
                old_max = habit.max_streak

                # отметка выполнения привычки
                habit.check_in()

                #проверка, обновился ли рекорд после check_in()
                is_new_record = habit.max_streak > old_max

                #подсчет опыта 10 + страйк * 2 бонусных
                xp_gained = 10 + (habit.current_streak * 2)

                # начисление опыта and узнаем поднялся ли лвл
                is_level_up = self.user.add_xp(xp_gained, habit.category)

                return {
                    "status": "success",
                    "xp_gained" : xp_gained,
                    "current_streak" : habit.current_streak,
                    "is_level_up" : is_level_up,
                    "new_record": is_new_record,
                }
        return {
            "status": "error",
            "message": "привычка не найдена"
        }

    def update_streaks_and_penalties(self) -> list[str]:
        logs = []
        today = datetime.date.today()

        # number дня недели для beautiful лога
        days_text = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]
        for habit in self.habits:

            #if привычка создана сегодня, то не штрафовать
            if habit.creation_date == today:
                continue

            if habit.schedule_type == "everyday":
                #if привычку ни разу не отмечали - подсчет от даты создания

                last_date = habit.dates_completed[-1] if habit.dates_completed else habit.creation_date
                days_passed = (today - last_date).days
                if days_passed >= 2:
                    habit.current_streak = 0
                    self.user.deduct_xp(15)

                    yesterday = today - datetime.timedelta(days=1)
                    day_name = days_text[yesterday.weekday()]

                    logs.append(f"привычка [{habit.title}] прервана, страйк сброшен, расчетный день: {day_name}")

            elif habit.schedule_type == "custom":
                # поиск последнего расчётного дня
                check_date = today - datetime.timedelta(days=1)
                found_calculate_day = False

                while check_date >= habit.creation_date:
                    if check_date.weekday() in habit.schedule_days:
                        found_calculate_day = True
                        break

                    check_date -= datetime.timedelta(days=1)
                #if расчетный день есть but даты нет в выполненных
                if found_calculate_day and (check_date not in habit.dates_completed):

                    #проверка не сброшен ли страйк уже, чтобы не штрафовать бесконечно
                    if habit.current_streak > 0 or not habit.dates_completed:

                        habit.current_streak = 0
                        self.user.deduct_xp(15)


                        day_name = days_text[check_date.weekday()]
                        logs.append(f"привычка [{habit.title}] прервана, страйк сброшен, расчетный день: {day_name}")
        return logs

    # для cli_view.py
    def get_progress_data(self) -> dict:
        today = datetime.date.today()
        #подсчет последних 7 дней
        last_7_days = [today - datetime.timedelta(days=i) for i in range(6, -1, -1) ]

        return {
            "days": last_7_days,
            "matrix":{
                habit.title: [d in habit.dates_completed for d in last_7_days]
                for habit in self.habits

            }
        }

class UserCharacter:
    def __init__(self,
                 username: str,
                 level: int = 1,
                 experience: int = 0,
                 skills: dict[str, int] = None):

        self.username = username
        self.level = level
        self.experience = experience
        self.skills = skills
    #добавляет опыт
    def add_xp(self, amount: int, category: str) -> bool:
        #общий опыт
        self.experience +=  amount

        #прокачка навыка по категории, если категории нет в словаре то 1
        if category not in self.skills:
            self.skills[category] = 1

        xp_needed = self.level * 100

        if self.experience >= xp_needed:
            self.experience -= xp_needed
            self.skills[category] += 1
            self.level += 1
            return True      #lvl up
        return False         #lvl прежний

    #штраф за пропуск
    def deduct_xp(self, amount: int):
        self.experience -= amount
        if self.experience <= 0:
            self.experience = 0

    #Сериализация для JSON
    def to_dict(self) -> dict:
        return {
            "username" : self.username,
            "level" : self.level,
            "experience" : self.experience,
            "skills" : self.skills
        }
import telebot
from telebot import types
import datetime
import time
import threading
import config
bot = telebot.TeleBot(config.TOKEN)

tasks=[]
habits=[]
user_chat_id=None
count=0
count2=0

try:
    with open("tasks.txt", "r", encoding="utf-8") as f:
        for line in f:
            tasks.append(line.strip())
except FileNotFoundError:
    pass

try:
    with open("habits.txt", "r", encoding="utf-8") as f:
        for line in f:
            habits.append(line.strip())
except FileNotFoundError:
    pass

def save_tasks():
    with open("tasks.txt", "w", encoding="utf-8") as f:
        for task in tasks:
            f.write(task + "\n")

@bot.message_handler(commands=['start'])
def start_message(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1=types.KeyboardButton("Добавить задачу")
    btn2=types.KeyboardButton("Мои задачи")
    btn3=types.KeyboardButton("Удалить задачу")
    btn4 = types.KeyboardButton("Напомнить")
    btn5=types.KeyboardButton("Мои привычки")
    btn6=types.KeyboardButton("Статистика")
    btn7=types.KeyboardButton("Удалить привычку")
    btn8=types.KeyboardButton("Отметить задачу")
    markup.add(btn1, btn2, btn3, btn4, btn5, btn6, btn7, btn8)
    
    bot.send_message(message.chat.id, "Выбери действие: ", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text=="Мои задачи")
def list_tasks(message):
        if not tasks:
            bot.send_message(message.chat.id, "Список задач пуст")
        else:
            # result="\n".join(tasks)
            # bot.send_message(message.chat.id, "Твои задачи\n"+result)
            result=""
            for task in tasks:
                if "|" in task:
                    parts=task.split("|")
                    name=parts[0]
                    status=parts[1]
                    mark="Выполнена" if status=="True" else "Не выполнена"
                    result+=f"{name} - {mark}\n"
                else:
                    result+=f"{task} Не выполнена\n"
            bot.send_message(message.chat.id, "Твои задачи:\n" + result)
                
            
@bot.message_handler(func=lambda message: message.text == "Добавить задачу")
def ask_task(message):
    bot.send_message(message.chat.id, "Напиши задачу, которую хочешь добавить: ")
    bot.register_next_step_handler(message, save_task)
    
def save_task(message):
    tasks.append(f"{message.text}|False")   
    save_tasks()
    markup=types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1=types.KeyboardButton("Добавить задачу")
    btn2=types.KeyboardButton("Мои задачи")
    btn3=types.KeyboardButton("Удалить задачу")
    btn4 = types.KeyboardButton("Напомнить")
    btn5=types.KeyboardButton("Мои привычки")
    btn6=types.KeyboardButton("Статистика")
    btn7=types.KeyboardButton("Удалить привычку")
    btn8=types.KeyboardButton("Отметить задачу")
    markup.add(btn1, btn2, btn3, btn4, btn5, btn6, btn7, btn8)
    bot.send_message(message.chat.id, "Задача добавлена", reply_markup=markup)
    
    
@bot.message_handler(func=lambda message: message.text=="Удалить задачу")
def delete(message):
    bot.send_message(message.chat.id, 'Напиши задачу, которую хочешь удалить')
    bot.register_next_step_handler(message, save_changes)
    
def save_changes(message):
    markup=types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1=types.KeyboardButton("Добавить задачу")
    btn2=types.KeyboardButton("Мои задачи")
    btn3=types.KeyboardButton("Удалить задачу")
    btn4 = types.KeyboardButton("Напомнить")
    btn5=types.KeyboardButton("Мои привычки")
    btn6=types.KeyboardButton("Статистика")
    btn7=types.KeyboardButton("Удалить привычку")
    btn8=types.KeyboardButton("Отметить задачу")
    markup.add(btn1, btn2, btn3, btn4, btn5, btn6, btn7, btn8)
    found=False
    for task in tasks:
        if "|" not in task:
            continue
        parts=task.split("|")
        name=parts[0]
        if name == message.text:
            tasks.remove(task)
            found=True
            break
    if found:
        save_tasks()
        bot.send_message(message.chat.id, "Изменения сохранены", reply_markup=markup)
    else:
        bot.send_message(message.chat.id, "Задача не найдена", reply_markup=markup)
        
@bot.message_handler(func=lambda message: message.text=="Напомнить")
def ask_reminder(message):
    bot.send_message(message.chat.id, "Напиши время и задачу")
    bot.register_next_step_handler(message, save_reminder)

def send_reminder_later(chat_id, seconds, text):
    time.sleep(seconds)
    bot.send_message(chat_id, f"Напоминание: {text}")
    
def save_reminder(message):
    parts=message.text.split(" ", 1)# Разбиваем только 1 раз по первому пробелу
    if len(parts)<2:
        bot.send_message(message.chat.id, "Неверный формат")
        return
    
    time_str=parts[0]
    text_str=parts[1]
    
    now=datetime.datetime.now()
    
    try:
        reminder_time=datetime.datetime.strptime(time_str, "%H:%M")
        reminder_time=reminder_time.replace(year=now.year, month=now.month, day=now.day)
    except ValueError:
        bot.send_message(message.chat.id, "Неверный формат времени. Используй ЧЧ:ММ (например, 15:30)")
        return
    

    # print(f"Сейчас: {now}")
    # print(f"Напоминание: {reminder_time}")
    
    difference=reminder_time-now
    seconds_to_wait=difference.total_seconds()
    if seconds_to_wait <= 0:
        bot.send_message(message.chat.id, "Это время уже прошло!")
        bot.send_message(message.chat.id, f"Бот видит время: {now}")
        return
    
    # bot.send_message(message.chat.id, f"Ждать секунд: {seconds_to_wait}")
    threading.Thread(target=send_reminder_later, args=(message.chat.id, seconds_to_wait, text_str)).start()
    bot.send_message(message.chat.id, f"Ок! Напомню в {time_str}")
    
@bot.message_handler(func=lambda message: message.text=="Мои привычки")
def ask_habit(message):
    bot.send_message(message.chat.id, "Напиши привычку, котороую надо выполнять")
    bot.register_next_step_handler(message, save_habit)
    
def save_habit(message):
    global user_chat_id
    user_chat_id=message.chat.id
    habit_str = f"{message.text}|0"
    habits.append(habit_str)
    
    with open('habits.txt', 'a', encoding='utf-8') as f:
        f.write(habit_str + "\n")
    
    bot.send_message(message.chat.id, "Привычка добавлена")
    threading.Thread(target=evening_check).start()
    
def evening_check():
    global user_chat_id
    now=datetime.datetime.now()
    
    target_time=now.replace(hour=17, minute=28,second=0, microsecond=0)
    
    if target_time<now:
        target_time+=datetime.timedelta(days=1)
        
    second_to_wait=(target_time-now).total_seconds()
    
    time.sleep(second_to_wait)
    
    if user_chat_id is not None:
        for habit in habits:
            habit_name=habit.split("|")[0]
            markup=types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
            btn_yes=types.KeyboardButton("Да")
            btn_no=types.KeyboardButton("Нет")
            markup.add(btn_yes, btn_no)
        
            bot.send_message(user_chat_id, f"Ты выполнил свою привычку '{habit_name}'?", reply_markup=markup)
            bot.register_next_step_handler_by_chat_id(user_chat_id, save_habit_answer, habit_name)
            time.sleep(2)
            
            
def save_habit_answer(message, habit_name):
    markup=types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1=types.KeyboardButton("Добавить задачу")
    btn2=types.KeyboardButton("Мои задачи")
    btn3=types.KeyboardButton("Удалить задачу")
    btn4 = types.KeyboardButton("Напомнить")
    btn5=types.KeyboardButton("Мои привычки")
    btn6=types.KeyboardButton("Статистика")
    btn7=types.KeyboardButton("Удалить привычку")
    btn8=types.KeyboardButton("Отметить задачу")
    markup.add(btn1, btn2, btn3, btn4, btn5, btn6, btn7, btn8)
    
    if message.text == "Да":
        for i in range(len(habits)):
            parts = habits[i].split("|")
            name = parts[0]
            days = int(parts[1])
                        
            if name == habit_name:
                new_days = days + 1
                habits[i] = f"{name}|{new_days}"
                            
                with open("habits.txt", "w", encoding="utf-8") as f:
                    for h in habits:
                        f.write(h + "\n")

                bot.send_message(message.chat.id, f"Круто! Ты выполняешь '{name}' уже {new_days} дней подряд", reply_markup=markup)
                break 
    else:
        bot.send_message(message.chat.id, "Ничего страшного, завтра новый день. Все только будет", reply_markup=markup)
        
        
@bot.message_handler(func=lambda message: message.text=="Статистика")
def show_stats(message):
    done_count=0
    
    for task in tasks:
        if "|" in task:
            parts=task.split("|")
            if parts[1]=="True":
                done_count+=1
    total_count=len(tasks)
    
    habits_text=""
    if not habits:
        habits_text="У тебя пока нет привычек"
    else:
        for habit in habits:
            if "|" not in habit:
                continue
            parts=habit.split("|")
            name=parts[0]
            days=parts[1]
            habits_text+=f"-{name}: {days} дней подряд\n"
    
    final_text=f"Твоя статистика: \n\n Задач: {total_count} Выполнено: {done_count}\n\n Привычек: \n{habits_text}"
    if total_count>10:
        final_text+="\nМожет сократишь количество задач? Их слишком много"
    bot.send_message(message.chat.id, final_text)
    
@bot.message_handler(func=lambda message: message.text=="Удалить привычку")
def delete(message):
    bot.send_message(message.chat.id, 'Напиши привычку, которую хочешь удалить')
    bot.register_next_step_handler(message, save_habit_changes)
    
def save_habit_changes(message):
    markup=types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1=types.KeyboardButton("Добавить задачу")
    btn2=types.KeyboardButton("Мои задачи")
    btn3=types.KeyboardButton("Удалить задачу")
    btn4 = types.KeyboardButton("Напомнить")
    btn5=types.KeyboardButton("Мои привычки")
    btn6=types.KeyboardButton("Статистика")
    btn7=types.KeyboardButton("Удалить привычку")
    btn8=types.KeyboardButton("Отметить задачу")
    markup.add(btn1, btn2, btn3, btn4, btn5, btn6, btn7, btn8)
    
    found=False
    for habit in habits:
        if "|" not in habit:
            continue
        parts=habit.split("|")
        name=parts[0]
    
        if name==message.text:
            habits.remove(habit)
            found=True
            break
    if found:
        with open("habits.txt", "w", encoding='utf-8') as f:
            for h in habits:
                f.write(h+"\n")
        bot.send_message(message.chat.id, "Привычка удалена")
    else:
        bot.send_message(message.chat.id, "Привычка не найдена", reply_markup=markup)
@bot.message_handler(func=lambda message: message.text=="Отметить задачу")
def ask_mark_task(message):
    bot.send_message(message.chat.id, "Напиши задачу, которую хочешь отметить как выполненную:")
    bot.register_next_step_handler(message, mark_task_done)

def mark_task_done(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("Добавить задачу")
    btn2 = types.KeyboardButton("Мои задачи")
    btn3 = types.KeyboardButton("Удалить задачу")
    btn4 = types.KeyboardButton("Напомнить")
    btn5 = types.KeyboardButton("Мои привычки")
    btn6 = types.KeyboardButton("Статистика")
    btn7 = types.KeyboardButton("Удалить привычку")
    btn8 = types.KeyboardButton("Отметить задачу")
    markup.add(btn1, btn2, btn3, btn4, btn5, btn6, btn7, btn8)
    
    found=False
    for i in range(len(tasks)):
        if "|" not in tasks[i]:
            continue
        parts=tasks[i].split("|")
        name=parts[0]
        
        if name==message.text:
            tasks[i]=f"{name}|True"
            found=True
            break
        
    if found:
        save_tasks()
        bot.send_message(message.chat.id, "Задача отмечена как выполненная",reply_markup=markup)
    else:
        bot.send_message(message.chat.id, "Задача не найдена", reply_markup=markup)

@bot.message_handler(commands=['add'])
def cmd_add(message):
    ask_task(message)
    
@bot.message_handler(commands=['list'])
def cmd_List(message):
    list_tasks(message)
    
@bot.message_handler(commands=['stats'])
def cmd_stats(message):
    show_stats(message)

bot.polling()
    
    

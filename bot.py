import telebot
from telebot import types
import datetime
import time
import threading
bot=telebot.TeleBot("9289776932:AAHz3pqqCnfLfb-Pk9qz9eHsHaTFPEmlYy4")

tasks=[]

try:
    with open("tasks.txt", "r", encoding="utf-8") as f:
        for line in f:
            tasks.append(line.strip())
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
    markup.add(btn1, btn2, btn3, btn4)
    
    bot.send_message(message.chat.id, "Выбери действие: ", reply_markup=markup)

@bot.message_handler(func=lambda message: message.text=="Мои задачи")
def list_tasks(message):
        if not tasks:
            bot.send_message(message.chat.id, "Список задач пуст")
        else:
            result="\n".join(tasks)
            bot.send_message(message.chat.id, "Твои задачи\n"+result)
            
@bot.message_handler(func=lambda message: message.text == "Добавить задачу")
def ask_task(message):
    bot.send_message(message.chat.id, "Напиши задачу, которую хочешь добавить: ")
    bot.register_next_step_handler(message, save_task)
    
def save_task(message):
    tasks.append(message.text)   
    save_tasks()
    markup=types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1=types.KeyboardButton("Добавить задачу")
    btn2=types.KeyboardButton("Мои задачи")
    btn3=types.KeyboardButton("Удалить задачу")
    btn4 = types.KeyboardButton("Напомнить")
    markup.add(btn1, btn2, btn3, btn4)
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
    markup.add(btn1, btn2, btn3, btn4)
    if message.text in tasks:
        tasks.remove(message.text)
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
    # bot.send_message(message.chat.id, "Я запомнил: " + message.text)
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
    # bot.send_message(message.chat.id, f"Время: {parts[0]}, задача: {parts[1]}")

    bot.send_message(message.chat.id, f"Сейчас: {now}")
    bot.send_message(message.chat.id, f"Напоминание: {reminder_time}")
    
    difference=reminder_time-now
    seconds_to_wait=difference.total_seconds()
    if seconds_to_wait <= 0:
        bot.send_message(message.chat.id, "Это время уже прошло!")
        bot.send_message(message.chat.id, f"Бот видит время: {now}")
        return
    
    # bot.send_message(message.chat.id, f"Ждать секунд: {seconds_to_wait}")
    threading.Thread(target=send_reminder_later, args=(message.chat.id, seconds_to_wait, text_str)).start()
    bot.send_message(message.chat.id, f"Ок! Напомню в {time_str}")
bot.polling()
    
    

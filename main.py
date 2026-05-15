import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd

st.set_page_config(page_title="Family Market", page_icon="💰")

# Ссылка на твою таблицу
url = "[connections.gsheets]
spreadsheet = "https://docs.google.com/spreadsheets/d/1kYHbFw1DTZqk-nOVhPigplhiIj44uOBqTWsPT-LlnX0/edit""

conn = st.connection("gsheets", type=GSheetsConnection)

def get_data():
    # Читаем данные и принудительно убираем пробелы из названий колонок
    data = conn.read(spreadsheet=url)
    data.columns = data.columns.str.strip() 
    return data

def update_balance(name, new_balance):
    df = get_data()
    # Обновляем баланс, убедившись, что имя совпадает
    df.loc[df['Name'].str.strip() == name.strip(), 'Balance'] = new_balance
    conn.update(spreadsheet=url, data=df)

# Инициализация списков в памяти (чтобы не пропадали при обновлении)
if 'tasks' not in st.session_state:
    st.session_state.tasks = {"Посуда": 10, "Ужин": 20, "Кот": 5}
if 'rewards' not in st.session_state:
    st.session_state.rewards = {"Массаж": 50, "Кино": 30}

try:
    df = get_data()
    
    st.title("💰 Семейный Маркетплейс")
    
    # Берем список имен прямо из таблицы
    names = df['Name'].dropna().unique().tolist()
    user = st.sidebar.radio("Кто зашел?", names)
    
    # Получаем текущий баланс
    current_balance = int(df[df['Name'] == user]['Balance'].values[0])
    st.header(f"Баланс {user}: {current_balance} 🪙")

    t1, t2, t3 = st.tabs(["🎯 Задания", "🛍️ Маркетплейс", "⚙️ Настройки"])

    with t1:
        for task, price in st.session_state.tasks.items():
            if st.button(f"{task} (+{price})", key=f"t_{task}"):
                update_balance(user, current_balance + price)
                st.success("Готово! Обновляю...")
                st.rerun()

    with t2:
        for reward, price in st.session_state.rewards.items():
            can_buy = current_balance >= price
            if st.button(f"{reward} (-{price})", key=f"r_{reward}", disabled=not can_buy):
                update_balance(user, current_balance - price)
                st.balloons()
                st.rerun()

    with t3:
        st.subheader("Настроить списки")
        new_item = st.text_input("Название")
        new_p = st.number_input("Цена", min_value=1, value=10)
        c1, c2 = st.columns(2)
        if c1.button("В задания"):
            st.session_state.tasks[new_item] = new_p
            st.rerun()
        if c2.button("В награды"):
            st.session_state.rewards[new_item] = new_p
            st.rerun()

except Exception as e:
    st.error(f"Ошибка: {e}")
    st.write("Сейчас в таблице видны такие колонки:", df.columns.tolist())

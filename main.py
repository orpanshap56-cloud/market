import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd

st.set_page_config(page_title="Family Market", page_icon="💰")

# --- ПОДКЛЮЧЕНИЕ ---
# Вставь сюда ссылку (убедись, что она в кавычках и полная)
url = "https://docs.google.com/spreadsheets/d/1kYHbFw1DTZqk-nOVhPigplhiIj44uOBqTWsPT-LlnX0/edit"

conn = st.connection("gsheets", type=GSheetsConnection)

def get_data():
    # Читаем данные напрямую по ссылке
    df = conn.read(spreadsheet=url, ttl=0) # ttl=0 отключает кэш, чтобы цифры обновлялись сразу
    df.columns = df.columns.str.strip()
    return df.dropna(subset=['Name'])

def update_balance(name, new_balance):
    df = get_data()
    df.loc[df['Name'].str.strip() == name.strip(), 'Balance'] = new_balance
    # Принудительно обновляем именно эту таблицу
    conn.update(spreadsheet=url, data=df)
    st.cache_data.clear()

# Инициализация списков
if 'tasks' not in st.session_state:
    st.session_state.tasks = {"Посуда": 10, "Ужин": 20, "Кот": 5}
if 'rewards' not in st.session_state:
    st.session_state.rewards = {"Массаж": 50, "Кино": 30}

try:
    df = get_data()
    st.title("💰 Семейный Маркетплейс")
    
    names = df['Name'].tolist()
    user = st.sidebar.radio("Кто зашел?", names)
    
    # Ищем баланс
    balance = int(df[df['Name'] == user]['Balance'].values[0])
    st.header(f"Баланс {user}: {balance} 🪙")

    t1, t2, t3 = st.tabs(["🎯 Задания", "🛍️ Маркетплейс", "⚙️ Настройки"])

    with t1:
        for task, price in st.session_state.tasks.items():
            if st.button(f"{task} (+{price})", key=f"t_{task}"):
                update_balance(user, balance + price)
                st.success("Обновлено! Нажми ещё раз, если не видишь изменений.")
                st.rerun()

    with t2:
        for reward, price in st.session_state.rewards.items():
            can_buy = balance >= price
            if st.button(f"{reward} (-{price})", key=f"r_{reward}", disabled=not can_buy):
                update_balance(user, balance - price)
                st.balloons()
                st.rerun()

    with t3:
        st.subheader("Настройки")
        n = st.text_input("Название")
        p = st.number_input("Цена", min_value=1, value=10)
        if st.button("В задания"): st.session_state.tasks[n] = p
        if st.button("В награды"): st.session_state.rewards[n] = p

except Exception as e:
    st.error(f"Ошибка: {e}")

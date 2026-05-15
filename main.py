import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd

st.set_page_config(page_title="Family Market", page_icon="💰")

# --- ПОДКЛЮЧЕНИЕ К ТАБЛИЦЕ ---
# Вставь сюда свою ссылку!
url = "https://docs.google.com/spreadsheets/d/1kYHbFw1DTZqk-nOVhPigplhiIj44uOBqTWsPT-LlnX0/edit?usp=sharing"

conn = st.connection("gsheets", type=GSheetsConnection)

def get_data():
    return conn.read(spreadsheet=url, usecols=[0, 1])

def update_balance(name, new_balance):
    df = get_data()
    df.loc[df['Name'] == name, 'Balance'] = new_balance
    conn.update(spreadsheet=url, data=df)

# --- ИНИЦИАЛИЗАЦИЯ ИНТЕРФЕЙСА ---
if 'tasks' not in st.session_state:
    st.session_state.tasks = {"Посуда": 10, "Ужин": 20}
if 'rewards' not in st.session_state:
    st.session_state.rewards = {"Массаж": 50, "Кино": 30}

df = get_data()
st.title("💰 Семейный Маркетплейс")

user = st.sidebar.radio("Кто зашел?", df['Name'].tolist())
current_balance = df[df['Name'] == user]['Balance'].values[0]

st.header(f"Баланс: {current_balance} 🪙")

tab1, tab2, tab4 = st.tabs(["🎯 Задания", "🛍️ Маркетплейс", "⚙️ Настройки"])

with tab1:
    for task, price in st.session_state.tasks.items():
        if st.button(f"{task} (+{price})"):
            new_bal = current_balance + price
            update_balance(user, new_bal)
            st.success(f"Зачислено! Теперь у тебя {new_bal}")
            st.rerun()

with tab2:
    for reward, price in st.session_state.rewards.items():
        can_buy = current_balance >= price
        if st.button(f"{reward} (-{price})", disabled=not can_buy):
            new_bal = current_balance - price
            update_balance(user, new_bal)
            st.balloons()
            st.rerun()

with tab4:
    st.subheader("Настроить список")
    new_t = st.text_input("Новое дело")
    price_t = st.number_input("Цена", min_value=1, value=10)
    if st.button("Добавить"):
        st.session_state.tasks[new_t] = price_t
        st.rerun()

import streamlit as st

# Настройка страницы
st.set_page_config(page_title="Family Market", page_icon="💰")

# Инициализация баланса (пока без БД, для теста)
if 'balance' not in st.session_state:
    st.session_state.balance = {"Данило": 0, "Жена": 0}
if 'history' not in st.session_state:
    st.session_state.history = []

st.title("💰 Наш Маркетплейс")

# Выбор пользователя в боковой панели
user = st.sidebar.radio("Кто зашел?", ["Данило", "Жена"])
partner = "Жена" if user == "Данило" else "Данило"

st.header(f"Баланс: {st.session_state.balance[user]} 🪙")

tab1, tab2, tab3 = st.tabs(["🎯 Задания", "🛍️ Маркетплейс", "📜 История"])

# Список дел
TASKS = {
    "Помыть посуду": 10,
    "Приготовить ужин": 20,
    "Выгулять/покормить кота": 5,
    "Разбор хлама (15 мин)": 30,
    "Сделать уроки/работу": 25
}

# Список наград
REWARDS = {
    "Массаж спины": 50,
    "Выбор фильма": 30,
    "Вечер компьютерных игр": 100,
    "Завтрак в постель": 150
}

with tab1:
    st.subheader("Заработать монетки")
    for task, price in TASKS.items():
        if st.button(f"{task} (+{price})", key=f"t_{task}"):
            st.session_state.balance[user] += price
            st.session_state.history.append(f"✅ {user}: {task} (+{price})")
            st.rerun()

with tab2:
    st.subheader(f"Купить у партнера ({partner})")
    for reward, price in REWARDS.items():
        can_afford = st.session_state.balance[user] >= price
        if st.button(f"{reward} (-{price})", key=f"r_{reward}", disabled=not can_afford):
            st.session_state.balance[user] -= price
            st.session_state.history.append(f"🛒 {user} купил: {reward} (-{price})")
            st.balloons()
            st.success(f"Оплачено! Требуй награду!")
            st.rerun()

with tab3:
    st.subheader("История действий")
    for log in reversed(st.session_state.history):
        st.write(log)

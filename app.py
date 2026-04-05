import streamlit as st

st.title("Mi primera app 🚀")

nombre = st.text_input("Escribe tu nombre:")

if st.button("Saludar"):
    st.write(f"Hola {nombre}, bienvenido a Streamlit 😎")
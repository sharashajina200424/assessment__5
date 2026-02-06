import streamlit as st
import requests
API_URL = "http://127.0.0.1:8001/ask"
st.title("Healthcare Assistant")
patient_id = st.text_input("Patient ID")
question = st.text_input("Question")
if st.button("Get Answer"):
    payload = {"patient_id": patient_id,"query": question}
    response = requests.post(API_URL, json=payload)
    if response.status_code == 200:
        st.success("Status Code: 200")
        st.write("Answer:")
        st.write(response.json()["answer"])
    else:
        st.error(f"Error: Status Code{response.status_code}")

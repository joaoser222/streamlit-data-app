from core.base import BaseView
import streamlit as st

class HomeView(BaseView):
    title = "Página Inicial Padrão"
    icon = ":material/home:"
    url_path = "home"
    default = True

    def page(self):
        st.write("Página inicial comum")
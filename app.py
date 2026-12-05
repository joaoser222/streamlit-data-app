import os
from etl import *
import streamlit as st
import views
from core.helpers import get_child_classes

# Inicializa diretórios necessários
os.makedirs('storage',exist_ok=True)

# Carrega todas as views configuradas
pg = st.navigation([st.Page(**view.to_page())  for view in get_child_classes(views,True)])
pg.run()

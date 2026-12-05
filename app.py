import os
import streamlit as st
import views
from core.helpers import get_child_classes
from core.logging_setup import setup_logging
from core.settings import settings

settings.ensure_dirs()
setup_logging()

# Carrega todas as views configuradas
pg = st.navigation([st.Page(**view.to_page())  for view in get_child_classes(views,True)])
pg.run()

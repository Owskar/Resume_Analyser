# # components/navigation.py
# import streamlit as st
# from streamlit_option_menu import option_menu


# def show_navigation():
#     if st.session_state.get("logged_in"):
#         with st.sidebar:
#             selected = option_menu(
#                 menu_title="Navigation",
#                 options=[
#                     "Dashboard",
#                     "Upload Resume",
#                     "Profile",
#                     (
#                         "Admin Panel"
#                         if st.session_state.get("user_role") == "admin"
#                         else "Settings"
#                     ),
#                     "Logout",
#                 ],
#                 icons=["house", "cloud-upload", "person", "gear", "box-arrow-right"],
#                 menu_icon="cast",
#                 default_index=0,
#             )

#             if selected == "Dashboard":
#                 st.session_state.page = "dashboard"
#             elif selected == "Upload Resume":
#                 st.session_state.page = "upload"
#             elif selected == "Profile":
#                 st.session_state.page = "profile"
#             elif selected == "Admin Panel":
#                 st.session_state.page = "admin"
#             elif selected == "Logout":
#                 st.session_state.clear()
#                 st.rerun()
# components/navigation.py
import streamlit as st
from streamlit_option_menu import option_menu


def show_navigation():
    if st.session_state.get("logged_in"):
        with st.sidebar:
            # Define options and icons based on user role
            if st.session_state.get("user_role") == "admin":
                options = ["Dashboard", "Upload Resume", "Profile", "Admin Panel", "Logout"]
                icons = ["house", "cloud-upload", "person", "gear", "box-arrow-right"]
            else:
                options = ["Dashboard", "Upload Resume", "Profile", "Logout"]
                icons = ["house", "cloud-upload", "person", "box-arrow-right"]

            selected = option_menu(
                menu_title="Navigation",
                options=options,
                icons=icons,
                menu_icon="cast",
                default_index=0,
            )

            if selected == "Dashboard":
                st.session_state.page = "dashboard"
            elif selected == "Upload Resume":
                st.session_state.page = "upload"
            elif selected == "Profile":
                st.session_state.page = "profile"
            elif selected == "Admin Panel":
                st.session_state.page = "admin"
            elif selected == "Logout":
                st.session_state.clear()
                st.rerun()
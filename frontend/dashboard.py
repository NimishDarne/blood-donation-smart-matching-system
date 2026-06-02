"""Professional Streamlit dashboard for API-backed blood donation workflows."""

from __future__ import annotations

from datetime import date
from typing import Any

import pandas as pd
import plotly.express as px
import requests
import streamlit as st

from app.models.domain import BLOOD_GROUPS, GENDERS, REQUEST_STATUSES, URGENCY_LEVELS
from app.utils.config import API_BASE_URL

st.set_page_config(page_title="Blood Donation Smart Matching", page_icon="+", layout="wide")


def api(method: str, path: str, **kwargs: Any) -> Any:
    """Call the FastAPI service and show actionable UI errors."""
    try:
        response = requests.request(method, f"{API_BASE_URL}{path}", timeout=10, **kwargs)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        detail = getattr(error.response, "text", str(error))
        st.error(f"API request failed: {detail}")
        return None


def home() -> None:
    st.title("AI-Powered Blood Donation Smart Matching")
    st.write("Find compatible, eligible, available donors quickly during emergency requests.")
    analytics = api("GET", "/analytics")
    if not analytics:
        return
    columns = st.columns(4)
    columns[0].metric("Total Donors", analytics["total_donors"])
    columns[1].metric("Available Donors", analytics["available_donors"])
    columns[2].metric("Requests Created", analytics["requests_created"])
    columns[3].metric("Requests Fulfilled", analytics["requests_fulfilled"])


def donor_management() -> None:
    st.header("Donor Management")
    with st.expander("Register donor", expanded=True):
        with st.form("donor_form"):
            first, second, third = st.columns(3)
            name = first.text_input("Name")
            age = first.number_input("Age", 18, 65, 30)
            gender = first.selectbox("Gender", GENDERS)
            blood_group = second.selectbox("Blood group", BLOOD_GROUPS)
            phone = second.text_input("Phone", "+91 ")
            email = second.text_input("Email")
            city = third.text_input("City")
            latitude = third.number_input("Latitude", -90.0, 90.0, 28.6139, format="%.4f")
            longitude = third.number_input("Longitude", -180.0, 180.0, 77.2090, format="%.4f")
            available = st.checkbox("Available to donate", True)
            previous = st.number_input("Previous donations", 0, 100, 0)
            has_donated = st.checkbox("Has donated before")
            last_donation = st.date_input("Last donation date", date.today(), disabled=not has_donated)
            if st.form_submit_button("Register donor"):
                payload = {
                    "name": name, "age": age, "gender": gender, "blood_group": blood_group,
                    "phone": phone, "email": email, "city": city, "latitude": latitude,
                    "longitude": longitude, "availability_status": available,
                    "previous_donations": previous,
                    "last_donation_date": last_donation.isoformat() if has_donated else None,
                }
                if api("POST", "/donors", json=payload):
                    st.success("Donor registered")
    donors = api("GET", "/donors")
    if donors is not None:
        st.dataframe(pd.DataFrame(donors), use_container_width=True)


def blood_requests() -> None:
    st.header("Blood Requests")
    with st.form("request_form"):
        first, second, third = st.columns(3)
        patient = first.text_input("Patient name")
        blood_group = first.selectbox("Required blood group", BLOOD_GROUPS)
        units = first.number_input("Units", 1, 20, 1)
        hospital = second.text_input("Hospital")
        contact = second.text_input("Contact", "+91 ")
        city = second.text_input("City")
        latitude = third.number_input("Hospital latitude", -90.0, 90.0, 28.6139, format="%.4f")
        longitude = third.number_input("Hospital longitude", -180.0, 180.0, 77.2090, format="%.4f")
        urgency = third.selectbox("Urgency", URGENCY_LEVELS)
        if st.form_submit_button("Create request"):
            payload = {
                "patient_name": patient, "blood_group_required": blood_group, "units": units,
                "hospital_name": hospital, "contact_number": contact, "city": city,
                "latitude": latitude, "longitude": longitude, "urgency_level": urgency,
            }
            if api("POST", "/requests", json=payload):
                st.success("Blood request created")
    requests_data = api("GET", "/requests")
    if requests_data:
        st.dataframe(pd.DataFrame(requests_data), use_container_width=True)
        request_id = st.number_input("Request ID to update", 1, step=1)
        status = st.selectbox("New status", REQUEST_STATUSES)
        if st.button("Update request status"):
            if api("PUT", f"/requests/{request_id}/status", json={"status": status}):
                st.success("Request status updated")


def smart_matching() -> None:
    st.header("Smart Matching")
    requests_data = api("GET", "/requests")
    if not requests_data:
        st.info("Create a blood request first.")
        return
    options = {f"#{item['id']} - {item['patient_name']} ({item['blood_group_required']})": item["id"] for item in requests_data}
    label = st.selectbox("Patient request", options)
    limit = st.slider("Maximum recommendations", 1, 20, 10)
    if st.button("Find best donors"):
        result = api("POST", "/match", json={"request_id": options[label], "limit": limit})
        if result:
            st.success(f"Found {len(result['recommendations'])} qualified donors")
            st.dataframe(pd.DataFrame(result["recommendations"]), use_container_width=True)


def analytics_page() -> None:
    st.header("Analytics")
    data = api("GET", "/analytics")
    if not data:
        return
    home_metrics = st.columns(4)
    for column, title, value in zip(
        home_metrics,
        ["Total donors", "Available donors", "Requests", "Fulfilled"],
        [data["total_donors"], data["available_donors"], data["requests_created"], data["requests_fulfilled"]],
    ):
        column.metric(title, value)
    left, right = st.columns(2)
    if data["blood_group_distribution"]:
        left.plotly_chart(px.bar(data["blood_group_distribution"], x="blood_group", y="count", title="Blood group distribution"), use_container_width=True)
    if data["top_cities"]:
        right.plotly_chart(px.pie(data["top_cities"], names="city", values="count", title="Top donor cities"), use_container_width=True)
    if data["monthly_donation_trends"]:
        st.plotly_chart(px.line(data["monthly_donation_trends"], x="month", y="units", markers=True, title="Monthly donation trends"), use_container_width=True)


def ml_predictions() -> None:
    st.header("ML Response Prediction")
    st.caption("Predict whether a donor is likely to answer a request. Train the model before using this page.")
    with st.form("prediction_form"):
        first, second = st.columns(2)
        age = first.number_input("Donor age", 18, 65, 30)
        blood_group = first.selectbox("Donor blood group", BLOOD_GROUPS)
        distance = first.number_input("Distance (km)", 0.0, 500.0, 8.0)
        previous = second.number_input("Previous donations", 0, 100, 2)
        available = second.checkbox("Available", True)
        days = second.number_input("Days since last donation", 0, 2000, 120)
        if st.form_submit_button("Predict response"):
            result = api("POST", "/predict", json={
                "age": age, "blood_group": blood_group, "distance": distance,
                "previous_donations": previous, "availability": available,
                "days_since_last_donation": days,
            })
            if result:
                st.metric(result["prediction"], f"{result['probability']:.1%}")
                st.dataframe(pd.DataFrame(result["explanation"]["top_factors"]), use_container_width=True)


PAGES = {
    "Home": home,
    "Donor Management": donor_management,
    "Blood Requests": blood_requests,
    "Smart Matching": smart_matching,
    "Analytics": analytics_page,
    "ML Predictions": ml_predictions,
}

page = st.sidebar.radio("Navigation", PAGES)
PAGES[page]()

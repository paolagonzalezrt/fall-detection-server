import streamlit as st

from app.database.connection import SessionLocal
from app.database.incident_repository import IncidentRepository


st.set_page_config(
    page_title="Fall Detection Dashboard",
    page_icon="🚨",
    layout="wide"
)

st.title("Fall Detection System")
st.caption("Central incident monitoring")


def load_incidents():
    db = SessionLocal()

    try:
        return IncidentRepository.get_all(db)
    finally:
        db.close()


incidents = load_incidents()

total = len(incidents)

today = sum(
    1 for item in incidents
    if item.occurred_at.date() == __import__("datetime").datetime.now(
        item.occurred_at.tzinfo
    ).date()
)

devices = len(set(item.device_id for item in incidents))

col1, col2, col3 = st.columns(3)

col1.metric("Total incidents", total)
col2.metric("Incidents today", today)
col3.metric("Connected devices", devices)

st.divider()

st.subheader("Incident history")

if not incidents:
    st.info("No incidents have been received yet.")

else:
    for incident in incidents:
        with st.expander(
            f"Fall | {incident.device_id} | "
            f"{incident.occurred_at.strftime('%Y-%m-%d %H:%M:%S')}"
        ):
            left, right = st.columns([2, 1])

            with left:
                st.write(f"Event ID: `{incident.event_id}`")
                st.write(f"Device: {incident.device_id}")
                st.write(f"People detected: {incident.people_count}")
                st.write(
                    f"Evidence: {incident.evidence_hits}/"
                    f"{incident.evidence_total}"
                )

                if incident.confidence is not None:
                    st.write(
                        f"Confidence: {incident.confidence:.2%}"
                    )

            with right:
                try:
                    st.image(
                        incident.image_path,
                        caption="Incident evidence",
                        use_container_width=True
                    )
                except Exception:
                    st.warning("Evidence image is unavailable")
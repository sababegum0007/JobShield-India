import sqlite3
import pandas as pd
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import joblib
import streamlit as st


# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="JobShield India",
    page_icon="🛡️",
    layout="wide"
)

st.markdown("""
<style>

/* Main application background */
.stApp {
    background: #f7f9fc !important;
    color: #262730 !important;
}

/* Main content */
[data-testid="stAppViewContainer"] {
    background: #f7f9fc !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #eef2f7 !important;
    border-right: 1px solid #dce3ec !important;
}

[data-testid="stSidebar"] * {
    color: #263449 !important;
}

/* Headings */
h1, h2, h3, h4 {
    color: #172b4d !important;
}

/* General text */
p, label, li, .stMarkdown {
    color: #344054;
}

/* Dashboard metric cards */
[data-testid="stMetric"],
[data-testid="metric-container"] {
    background: #ffffff !important;
    border: 1px solid #dce5ef !important;
    border-radius: 12px !important;
    padding: 16px !important;
    box-shadow: 0 2px 7px rgba(20, 40, 70, 0.05);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] p {
    color: #526176 !important;
}

[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
    color: #172b4d !important;
}

/* Containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #ffffff !important;
    border-color: #dce5ef !important;
    border-radius: 12px !important;
}

/* Input fields */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input,
.stDateInput input {
    background: #ffffff !important;
    color: #263449 !important;
    border: 1px solid #cbd5e1 !important;
    border-radius: 8px !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #8492a6 !important;
}

/* Dropdowns */
[data-baseweb="select"] > div {
    background: #ffffff !important;
    color: #263449 !important;
    border-color: #cbd5e1 !important;
}

/* Buttons */
.stButton > button,
.stFormSubmitButton > button,
[data-testid="stDownloadButton"] button {
    background: #1769aa !important;
    color: #ffffff !important;
    border: 1px solid #1769aa !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #12558b !important;
    color: #ffffff !important;
}

/* Tabs */
.stTabs [data-baseweb="tab"] {
    color: #344054 !important;
}

.stTabs [aria-selected="true"] {
    color: #1769aa !important;
    border-bottom-color: #1769aa !important;
}

/* Radio buttons and checkboxes */
.stRadio label,
.stCheckbox label {
    color: #344054 !important;
}

/* Tables */
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: #ffffff !important;
}

/* Alerts */
[data-testid="stAlert"] {
    border-radius: 9px !important;
}

/* Risk indicator colours */
[data-testid="stAlert"][kind="success"] {
    background: #e8f7ed !important;
    color: #176b38 !important;
}

[data-testid="stAlert"][kind="warning"] {
    background: #fff4df !important;
    color: #885700 !important;
}

[data-testid="stAlert"][kind="error"] {
    background: #fdebed !important;
    color: #a32635 !important;
}

/* Expanders */
[data-testid="stExpander"] {
    background: #ffffff !important;
    border: 1px solid #dce5ef !important;
}

/* Dividers */
hr {
    border-color: #dce3ec !important;
}

/* Links */
a {
    color: #1769aa !important;
}

</style>
""", unsafe_allow_html=True)



# ---------------- SQLITE DATABASE ----------------

DB_PATH = Path(__file__).parent / "jobshield.db"


def create_database():
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS job_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_title TEXT,
                company TEXT,
                risk_score INTEGER,
                prediction INTEGER,
                analysis_date TEXT
            )
            """
        )


def save_analysis(title, company, score, prediction):
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            INSERT INTO job_history
            (job_title, company, risk_score, prediction, analysis_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                title,
                company,
                int(score),
                int(prediction),
                datetime.now().strftime("%d-%m-%Y %H:%M")
            )
        )


def get_history():
    with sqlite3.connect(DB_PATH) as connection:
        records = connection.execute(
            """
            SELECT id, job_title, company, risk_score,
                   prediction, analysis_date
            FROM job_history
            ORDER BY id DESC
            """
        ).fetchall()

    return records


create_database()


# ---------------- LOAD TRAINED MODEL ----------------

MODEL_PATH = Path(__file__).parent / "job_fraud_model.joblib"

if MODEL_PATH.exists():
    try:
        model = joblib.load(MODEL_PATH)
        model_load_error = None
    except Exception as error:
        model = None
        model_load_error = str(error)
else:
    model = None
    model_load_error = None


# ---------------- CUSTOM DESIGN ----------------

st.markdown(
    """
    <style>
    .stApp {
        background-color: #F4F7FB;
    }

    .main-title {
        font-size: 36px;
        font-weight: bold;
        color: #142B4A;
    }

    .subtitle {
        color: #64748B;
        font-size: 16px;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
    }
    </style>
    """,
    unsafe_allow_html=True
)


# ---------------- SIDEBAR NAVIGATION ----------------

st.sidebar.title("🛡️ JobShield India")
st.sidebar.caption("AI Job Fraud Detection")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Job Scanner",
        "Company Verification",
        "Analysis History",
        "About"
    ]
)

st.sidebar.divider()
st.sidebar.success("Your safety matters!")


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.title("🛡️ JobShield India")
    st.subheader("AI-Powered Job Fraud Detection")

    st.write(
        "Monitor job safety, analyse recruitment risks "
        "and track suspicious job postings."
    )

    # Get records using your existing database function
    records = get_history()

    # Convert database records into a DataFrame
    df = pd.DataFrame(
        records,
        columns=[
            "id",
            "job_title",
            "company",
            "risk_score",
            "prediction",
            "analysis_date"
        ]
    )

    # Convert risk scores into numbers
    if not df.empty:
        df["risk_score"] = pd.to_numeric(
            df["risk_score"], errors="coerce"
        ).fillna(0)

    # Calculate statistics
    total_jobs = len(df)

    high_risk = int((df["risk_score"] >= 70).sum())
    medium_risk = int(
        ((df["risk_score"] >= 40) &
         (df["risk_score"] < 70)).sum()
    )
    low_risk = int((df["risk_score"] < 40).sum())

    average_risk = (
        df["risk_score"].mean() if total_jobs > 0 else 0
    )

    # Dashboard metrics
    st.divider()
    st.subheader("📊 Dashboard Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Jobs Analysed", total_jobs)
    col2.metric("High Risk Jobs", high_risk)
    col3.metric("Medium Risk Jobs", medium_risk)
    col4.metric("Average Risk", f"{average_risk:.1f}/100")

    st.divider()

    # Risk distribution chart
    st.subheader("📈 Job Risk Distribution")

    if total_jobs > 0:

        chart_data = pd.DataFrame({
            "Risk Category": [
                "High Risk",
                "Medium Risk",
                "Low Risk"
            ],
            "Number of Jobs": [
                high_risk,
                medium_risk,
                low_risk
            ]
        })

        st.bar_chart(
            chart_data,
            x="Risk Category",
            y="Number of Jobs"
        )

        st.divider()

        # Recent job analyses
        st.subheader("🕒 Recent Job Analyses")

        recent_jobs = df[
            [
                "job_title",
                "company",
                "risk_score",
                "analysis_date"
            ]
        ].head(5)

        st.dataframe(
            recent_jobs,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No jobs analysed yet. Visit Job Scanner "
            "to analyse your first job posting."
        )

    st.divider()

    st.caption(
        "Risk scores are uncalibrated model indicators, "
        "not verified probabilities of fraud. "
        "Risk categories are illustrative."
    )

# ---------------- JOB SCANNER ----------------


elif page == "Job Scanner":

    st.title("🔍 Job Scanner")
    st.write("Analyze job offers for suspicious patterns.")

    scan_type = st.radio(
        "Choose scanning method:",
        ["Quick Scan - Paste Message", "Manual Scan - Enter Details"]
    )

    if scan_type == "Quick Scan - Paste Message":

        st.subheader("Quick Job Scan")
        st.info("Paste the complete job message received through WhatsApp, SMS, email or any other platform.")

        job_text = st.text_area(
            "Paste Job Message",
            height=250,
            placeholder="Paste the complete job offer here..."
        )

        if st.button("Analyze Job Message", use_container_width=True):

            if not job_text.strip():
                st.warning("Please paste a job message first.")

            else:
                try:
                    prediction = int(model.predict([job_text])[0])

                    probabilities = model.predict_proba([job_text])[0]
                    fraud_index = list(model.classes_).index(1)
                    risk_score = round(float(probabilities[fraud_index]) * 100)

                    st.divider()
                    st.subheader("Analysis Results")

                    st.metric("Model Risk Indicator", f"{risk_score}/100")

                    st.caption(
                        "This is an uncalibrated model score, not a verified "
                        "probability of fraud. It is not proof that a job "
                        "or company is fraudulent."
                    )

                    if prediction == 1:
                        st.error(
                            "The model detected suspicious patterns. "
                            "Verify the opportunity carefully."
                        )
                    else:
                        st.success(
                            "The model did not detect a fraudulent pattern. "
                            "This does not guarantee that the job is genuine."
                        )

                    # Explainable AI
                    st.subheader("Explainable AI")

                    vectorizer = model.named_steps["tfidf"]
                    classifier = model.named_steps["classifier"]

                    transformed_text = vectorizer.transform([job_text])
                    feature_names = vectorizer.get_feature_names_out()

                    contributions = (
                        transformed_text.multiply(classifier.coef_[0])
                    ).toarray()[0]

                    positive_indices = contributions.argsort()[::-1]
                    negative_indices = contributions.argsort()

                    st.write("Factors increasing the model's fraud score:")

                    positive_terms = [
                        feature_names[i]
                        for i in positive_indices
                        if contributions[i] > 0
                    ][:8]

                    if positive_terms:
                        for term in positive_terms:
                            st.write(f"- {term}")
                    else:
                        st.write("No strong positive terms identified.")

                    st.caption(
                        "These terms show statistical model influences, "
                        "not proof of fraud."
                    )

                    # Save analysis
                    save_analysis(
                        "Pasted Job Message",
                        "Not provided",
                        risk_score,
                        prediction
                    )

                    st.success("Analysis saved in your history.")

                except Exception as e:
                    st.error(f"An error occurred: {e}")

    else:

        st.subheader("Manual Job Scan")

        with st.form("manual_job_scan"):

            title = st.text_input("Job Title")
            company = st.text_input("Company Name")
            salary = st.text_input("Salary")
            recruiter_email = st.text_input("Recruiter Email")

            description = st.text_area(
                "Job Description",
                height=200
            )

            submitted = st.form_submit_button(
                "Analyze Job",
                use_container_width=True
            )

        if submitted:

            job_text = (
                title + " " +
                company + " " +
                salary + " " +
                recruiter_email + " " +
                description
            )

            if not title.strip() or not description.strip():
                st.warning("Please enter at least the job title and description.")

            else:
                try:
                    prediction = int(model.predict([job_text])[0])

                    probabilities = model.predict_proba([job_text])[0]
                    fraud_index = list(model.classes_).index(1)
                    risk_score = round(float(probabilities[fraud_index]) * 100)

                    st.divider()
                    st.subheader("Analysis Results")

                    st.metric("Model Risk Indicator", f"{risk_score}/100")

                    st.caption(
                        "This is an uncalibrated model score, not a verified "
                        "probability of fraud."
                    )

                    if prediction == 1:
                        st.error("The model detected suspicious patterns.")
                    else:
                        st.success(
                            "The model did not detect a fraudulent pattern. "
                            "This does not guarantee that the job is genuine."
                        )

                    save_analysis(
                        title,
                        company,
                        risk_score,
                        prediction
                    )

                    st.success("Analysis saved in your history.")

                except Exception as e:
                    st.error(f"An error occurred: {e}")

# ---------------- COMPANY VERIFICATION ----------------

elif page == "Company Verification":

    st.title("🏢 Company Verification")

    st.write(
        "Check basic consistency between a company's website "
        "and the recruiter's email address."
    )

    st.divider()

    company_name = st.text_input("Company Name")

    website = st.text_input(
        "Company Website",
        placeholder="https://example.com"
    )

    recruiter_email = st.text_input(
        "Recruiter Email",
        placeholder="recruiter@example.com"
    )

    if st.button("🔍 Check Company", type="primary"):

        if not company_name.strip() or not website.strip() or not recruiter_email.strip():
            st.warning("Please fill in all three fields.")

        else:
            website_value = website.strip()

            if "://" not in website_value:
                website_value = "https://" + website_value

            parsed_url = urlparse(website_value)
            website_domain = (parsed_url.hostname or "").lower()

            if website_domain.startswith("www."):
                website_domain = website_domain[4:]

            email_parts = recruiter_email.strip().lower().rsplit("@", 1)

            if len(email_parts) == 2:
                email_domain = email_parts[1]
                email_name = email_parts[0]
            else:
                email_domain = ""
                email_name = ""

            free_email_domains = [
                "gmail.com",
                "yahoo.com",
                "outlook.com",
                "hotmail.com",
                "rediffmail.com"
            ]

            st.divider()
            st.subheader("Company Check Results")

            website_valid = (
                bool(website_domain)
                and "." in website_domain
                and " " not in website_domain
                and "/" not in website_domain
            )

            email_valid = (
                bool(email_name)
                and bool(email_domain)
                and "." in email_domain
                and " " not in email_domain
            )

            if website_valid:
                st.success("Website address format looks valid.")
            else:
                st.error("The website address appears invalid.")

            if not email_valid:
                st.error("The recruiter email format appears invalid.")
            elif email_domain in free_email_domains:
                st.warning("The recruiter uses a public email provider.")
            elif website_valid and email_domain == website_domain:
                st.success(
                    "Recruiter email domain matches the website domain."
                )
            elif website_valid:
                st.warning(
                    "Recruiter email domain does not match the "
                    "company website domain."
                )

            st.subheader("Verification Summary")

            st.write("**Company:**", company_name)
            st.write(
                "**Website Domain:**",
                website_domain if website_domain else "Could not identify"
            )
            st.write(
                "**Recruiter Email Domain:**",
                email_domain if email_domain else "Invalid email format"
            )

            st.info(
                "These are basic consistency checks only. They do not "
                "confirm company registration, website ownership, recruiter "
                "identity or job authenticity. A legitimate company may "
                "also use a third-party recruitment email service."
            )


# ---------------- ANALYSIS HISTORY ----------------

elif page == "Analysis History":

    st.title("Analysis History")
    st.write("View all previously analysed job postings.")

    records = get_history()

    if records:
        st.subheader("Previous Analyses")

        for record in records:
            (
                record_id,
                title,
                company,
                score,
                prediction,
                analysis_date
            ) = record

            with st.expander(f"{title} - {company}"):
                st.write("**Company:**", company)
                st.write("**Analysis Date:**", analysis_date)
                st.write("**Model Risk Indicator:**", f"{score}/100")

                if prediction == 1:
                    st.warning(
                        "Potentially suspicious pattern detected by the model."
                    )
                else:
                    st.success(
                        "No fraudulent pattern detected by the model. "
                        "This does not guarantee the job is genuine."
                    )

    else:
        st.info(
            "No job analyses found yet. Scan a job to get started."
        )


# ---------------- ABOUT ----------------

elif page == "About":

    st.title("About JobShield India")

    st.write(
        """
        JobShield India is a project designed to help Indian job seekers
        identify potentially suspicious recruitment activities.

        Our goal is to make job seekers more aware of recruitment risks
        before they apply for a job.
        """
    )

    st.subheader("Main Features")

    st.write(
        """
        - Job posting analysis
        - Suspicious indicator detection
        - Basic company and recruiter-domain consistency checks
        - Persistent analysis history using SQLite
        - Model risk indicator display
        - Explainable AI feature contributions
        """
    )

    st.subheader("Technology Stack")

    st.write(
        """
        - Python
        - Streamlit
        - Scikit-learn
        - Natural Language Processing (TF-IDF)
        - Logistic Regression
        - SQLite
        """
    )

    st.caption(
        "JobShield is a decision-support prototype. Its model outputs "
        "and basic domain checks cannot prove whether a job is genuine "
        "or fraudulent."
    )
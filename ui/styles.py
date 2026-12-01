import streamlit as st


def apply_styles():
    st.markdown("""
    <style>
    .stApp {
        background: #F5F7F6;
    }

    .block-container {
        max-width: 1600px;
        padding: 2rem 2.5rem 2rem;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    [data-testid="stSidebar"] {
        background: #153D2C;
        min-width: 240px;
    }

    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {
        color: #EEF7F1;
    }

    [data-testid="stSidebar"] hr {
        border-color: #426B54;
    }

    [data-testid="stSidebar"] .stButton button {
        background: transparent;
        color: #EEF7F1;
        border: none;
        text-align: left;
        justify-content: flex-start;
        border-radius: 7px;
        min-height: 42px;
    }

    [data-testid="stSidebar"] .stButton button p {
        color: #EEF7F1;
        font-size: 14px;
    }

    [data-testid="stSidebar"] .stButton button:hover {
        background: #28563E;
    }

    [data-testid="stSidebar"] .stButton button[kind="primary"] {
        background: #326B4C;
    }

    [data-testid="stSidebar"] .stElementContainer {
        margin-bottom: 0;
    }

    .brand {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-bottom: 6px;
    }

    .brand-name {
        color: white;
        font-size: 30px;
        font-weight: 750;
    }

    .tagline {
        color: #B6D6C1;
        font-size: 10px;
        letter-spacing: 0.6px;
        margin-bottom: 25px;
    }

    .sidebar-label {
        color: #91B6A1;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 1px;
        margin: 12px 0;
    }

    .breadcrumb {
        color: #6D8276;
        font-size: 12px;
        letter-spacing: 1px;
        margin-bottom: 15px;
    }

    .dashboard-heading {
        color: #183D2C;
        font-size: 36px;
        font-weight: 750;
        line-height: 1.2;
        margin-bottom: 8px;
    }

    .dashboard-description {
        color: #61746A;
        font-size: 15px;
        margin-bottom: 24px;
    }

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #DCE5DE;
        border-radius: 10px;
        padding: 20px;
        min-height: 105px;
    }

    [data-testid="stMetricLabel"] p {
        color: #6B7E72;
        font-size: 14px;
    }

    [data-testid="stMetricValue"] {
        color: #245C43;
        font-weight: 700;
    }

    [data-testid="stFileUploaderDropzone"] {
        background: #E8F2EB;
        border: 2px dashed #A7C6B2;
        border-radius: 10px;
        padding: 25px;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: white;
        border-radius: 10px;
    }

    .feature-icon {
        background: #D6EADC;
        color: #245C43;
        width: 36px;
        height: 36px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        margin-bottom: 12px;
    }

    .feature-description {
        color: #718278;
        font-size: 13px;
        min-height: 42px;
    }

    .stButton button {
        border-radius: 7px;
        font-weight: 600;
        min-height: 40px;
    }

    .stDownloadButton button {
        border-radius: 7px;
    }

    [data-testid="stChatMessage"] {
        background: white;
        border: 1px solid #DCE5DE;
        border-radius: 10px;
        margin-bottom: 10px;
    }

    .footer {
        color: #819087;
        font-size: 12px;
        margin-top: 30px;
        padding-top: 15px;
        border-top: 1px solid #DCE5DE;
    }

    @media (max-width: 768px) {
        .block-container {
            padding: 1.5rem 1rem;
        }

        .dashboard-heading {
            font-size: 27px;
        }
    }
    </style>
    """, unsafe_allow_html=True)
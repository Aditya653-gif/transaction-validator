import streamlit as st
import pandas as pd
from datetime import datetime

# ---------------------------------
# Page Config
# ---------------------------------
st.set_page_config(
    page_title="Transaction Data Validation Platform",
    layout="wide"
)

st.title("🚀 Transaction Data Validation Platform")

# ---------------------------------
# File Upload
# ---------------------------------
uploaded_file = st.file_uploader(
    "Upload Transaction CSV File",
    type=["csv"]
)

if uploaded_file:

    # ---------------------------------
    # Read CSV
    # ---------------------------------
    df = pd.read_csv(uploaded_file)

    # Clean text columns
    df.columns = df.columns.str.strip()

    if "Country" in df.columns:
        df["Country"] = df["Country"].astype(str).str.strip()

    if "Payment_Mode" in df.columns:
        df["Payment_Mode"] = df["Payment_Mode"].astype(str).str.strip()

    # ---------------------------------
    # Validation Functions
    # ---------------------------------

    def validate_phone(phone, country):

        if pd.isna(phone):
            return False

        phone = str(phone).replace(".0", "").strip()
        country = str(country).strip()

        if country == "India":
            return phone.isdigit() and len(phone) == 10

        elif country == "Singapore":
            return phone.isdigit() and len(phone) == 8

        return False

    def validate_date(date_str):
        try:
            datetime.strptime(
                str(date_str).strip(),
                "%d-%m-%Y"
            )
            return True
        except:
            return False

    valid_payment_modes = [
        "UPI",
        "Card",
        "Cash",
        "NetBanking"
    ]

    # ---------------------------------
    # Apply Validations
    # ---------------------------------

    df["phone_valid"] = df.apply(
        lambda row: validate_phone(
            row["Phone"],
            row["Country"]
        ),
        axis=1
    )

    df["date_valid"] = df["Date"].apply(
        validate_date
    )

    df["payment_valid"] = df[
        "Payment_Mode"
    ].isin(valid_payment_modes)

    df["amount_valid"] = df["Amount"] > 0

    df["missing_values"] = df.isnull().any(
        axis=1
    )

    df["validation_status"] = (
        df["phone_valid"]
        & df["date_valid"]
        & df["payment_valid"]
        & df["amount_valid"]
        & (~df["missing_values"])
    )

    # ---------------------------------
    # Split Data
    # ---------------------------------

    valid_df = df[
        df["validation_status"]
    ]

    invalid_df = df[
        ~df["validation_status"]
    ]

    # ---------------------------------
    # Uploaded Data
    # ---------------------------------

    st.subheader("📄 Uploaded Data")
    st.dataframe(df)

    # ---------------------------------
    # Summary
    # ---------------------------------

    st.subheader("📊 Validation Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Records",
        len(df)
    )

    col2.metric(
        "Valid Records",
        len(valid_df)
    )

    col3.metric(
        "Invalid Records",
        len(invalid_df)
    )

    # ---------------------------------
    # Invalid Records
    # ---------------------------------

    st.subheader("❌ Invalid Records")

    if len(invalid_df) > 0:
        st.dataframe(invalid_df)
    else:
        st.success("No Invalid Records Found")

    # ---------------------------------
    # Cleaned Data
    # ---------------------------------

    st.subheader("✅ Cleaned Data")

    if len(valid_df) > 0:
        st.dataframe(valid_df)
    else:
        st.warning("No Valid Records Found")

    # ---------------------------------
    # Download Cleaned CSV
    # ---------------------------------

    cleaned_csv = valid_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="⬇ Download Cleaned CSV",
        data=cleaned_csv,
        file_name="cleaned_transactions.csv",
        mime="text/csv"
    )

    # ---------------------------------
    # CSV Chunk Generation
    # ---------------------------------

    st.subheader("📦 CSV Chunk Generation")

    chunk_size = st.slider(
        "Chunk Size",
        min_value=1,
        max_value=100,
        value=3
    )

    chunks = [
        valid_df.iloc[
            i:i + chunk_size
        ]
        for i in range(
            0,
            len(valid_df),
            chunk_size
        )
    ]

    st.write(
        f"Number of Chunks Generated: {len(chunks)}"
    )

    for idx, chunk in enumerate(chunks):

        chunk_csv = chunk.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label=f"Download Chunk {idx+1}",
            data=chunk_csv,
            file_name=f"chunk_{idx+1}.csv",
            mime="text/csv"
        )

    # ---------------------------------
    # Validation Report
    # ---------------------------------

    st.subheader("🔍 Validation Checks")

    report_df = pd.DataFrame({
        "Validation Type": [
            "Phone Validation",
            "Date Validation",
            "Payment Validation",
            "Amount Validation"
        ],
        "Passed Records": [
            int(df["phone_valid"].sum()),
            int(df["date_valid"].sum()),
            int(df["payment_valid"].sum()),
            int(df["amount_valid"].sum())
        ]
    })

    st.dataframe(report_df)

    # ---------------------------------
    # Debug Section
    # ---------------------------------

    with st.expander("Debug Information"):

        st.write("Column Types")
        st.write(df.dtypes)

        st.write("Phone Validation")
        st.dataframe(
            df[
                [
                    "Phone",
                    "Country",
                    "phone_valid"
                ]
            ]
        )
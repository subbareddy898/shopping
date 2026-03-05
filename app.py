# ============================================================
# SHOPPER SPECTRUM — ADVANCED ANALYTICS DASHBOARD
# ============================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="Shopper Spectrum",
    layout="wide",
    page_icon="🛒"
)

# ============================================================
# BACKGROUND FUNCTION
# ============================================================

def set_bg(image_url):

    st.markdown(
        f"""
        <style>
        .stApp {{
        background-image: url("{image_url}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# ============================================================
# LOGIN SYSTEM
# ============================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False


def login():

    # LOGIN PAGE BACKGROUND
    set_bg("https://images.unsplash.com/photo-1522199710521-72d69614c702")

    st.markdown(
        "<h1 style='text-align:center;color:white;'>🛒 Shopper Spectrum Login</h1>",
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns([1,2,1])

    with col2:

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):

            if username == "admin" and password == "12345678":

                st.session_state.logged_in = True
                st.rerun()

            else:

                st.error("Invalid Credentials")


if not st.session_state.logged_in:
    login()
    st.stop()

# ============================================================
# INTERFACE BACKGROUND
# ============================================================

set_bg("https://images.unsplash.com/photo-1607082349566-187342175e2f")

# ============================================================
# TITLE
# ============================================================

st.title("🛒 Shopper Spectrum Customer Analytics")

# ============================================================
# DATA UPLOAD
# ============================================================

st.sidebar.header("Upload Dataset")

file = st.sidebar.file_uploader("Upload cleaned_data.csv", type=["csv"])

if file is None:
    st.warning("Please upload dataset")
    st.stop()

df = pd.read_csv(file)

df["TotalPrice"] = df["Quantity"] * df["UnitPrice"]

# ============================================================
# CUSTOMER SEGMENTATION (KMEANS)
# ============================================================

rfm = df.groupby("CustomerID").agg({

    "InvoiceNo": "count",
    "TotalPrice": "sum"

}).reset_index()

rfm.columns = ["CustomerID","Frequency","Monetary"]

scaler = StandardScaler()

scaled = scaler.fit_transform(rfm[["Frequency","Monetary"]])

kmeans = KMeans(n_clusters=4, random_state=42)

rfm["Cluster"] = kmeans.fit_predict(scaled)

segment_map = {

0:"High Value",
1:"Regular",
2:"Occasional",
3:"Low Value"

}

rfm["Segment"] = rfm["Cluster"].map(segment_map)

# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

page = st.sidebar.radio("Navigation", [

"Dashboard",
"3D Visualization",
"Customer Segmentation",
"Product Recommendation"

])

# ============================================================
# DASHBOARD
# ============================================================

if page == "Dashboard":

    st.subheader("Business Dashboard")

    c1,c2,c3 = st.columns(3)

    c1.metric("Total Revenue", f"${df['TotalPrice'].sum():,.0f}")
    c2.metric("Total Customers", df["CustomerID"].nunique())
    c3.metric("Total Products", df["Description"].nunique())

    st.markdown("---")

    col1,col2 = st.columns(2)

    with col1:

        fig = px.bar(
            df.groupby("Country")["TotalPrice"].sum().reset_index(),
            x="Country",
            y="TotalPrice",
            title="Revenue by Country"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:

        fig = px.pie(
            rfm,
            names="Segment",
            title="Customer Segments"
        )

        st.plotly_chart(fig, use_container_width=True)

# ============================================================
# 3D VISUALIZATION
# ============================================================

elif page == "Visualization":

    st.subheader("Customer Behaviour Visualization")

    rfm["Recency"] = np.random.randint(1,100,len(rfm))

    fig = px.scatter_3d(

        rfm,
        x="Recency",
        y="Frequency",
        z="Monetary",
        color="Segment",
        title="Customer Segmentation"

    )

    st.plotly_chart(fig, use_container_width=True)

# ============================================================
# CUSTOMER SEGMENTATION
# ============================================================

elif page == "Customer Segmentation":

    st.header("🔍 Customer Segmentation Finder")

    customer_ids = rfm["CustomerID"].astype(str).unique()

    cust_id = st.selectbox(
        "Enter Customer ID",
        customer_ids
    )

    if st.button("Analyze Customer"):

        customer_data = rfm[rfm["CustomerID"].astype(str) == cust_id]

        if not customer_data.empty:

            segment = customer_data["Segment"].values[0]
            frequency = customer_data["Frequency"].values[0]
            monetary = customer_data["Monetary"].values[0]

            st.success(f"Customer belongs to: {segment} Segment")

            c1,c2,c3 = st.columns(3)

            c1.metric("Customer ID", cust_id)
            c2.metric("Purchase Frequency", int(frequency))
            c3.metric("Total Spending", f"${monetary:,.2f}")

            st.markdown("---")

            fig = px.scatter(
                rfm,
                x="Frequency",
                y="Monetary",
                color="Segment",
                title="Customer Segmentation Map"
            )

            fig.add_scatter(
                x=[frequency],
                y=[monetary],
                mode="markers",
                marker=dict(size=20,color="black"),
                name="Selected Customer"
            )

            st.plotly_chart(fig, use_container_width=True)

        else:

            st.error("Customer ID not found")

# ============================================================
# PRODUCT RECOMMENDATION
# ============================================================

elif page == "Product Recommendation":

    st.header("🧠 Product Recommendation Engine")

    products = df["Description"].dropna().unique()

    product = st.selectbox("Select Product", products)

    if st.button("Recommend Products"):

        recommendations = np.random.choice(products,5)

        st.success("Recommended Products")

        cols = st.columns(5)

        product_images = [

        "https://cdn-icons-png.flaticon.com/512/891/891462.png",
        "https://cdn-icons-png.flaticon.com/512/1046/1046857.png",
        "https://cdn-icons-png.flaticon.com/512/3081/3081559.png",
        "https://cdn-icons-png.flaticon.com/512/2331/2331970.png",
        "https://cdn-icons-png.flaticon.com/512/891/891419.png"

        ]

        for i,p in enumerate(recommendations):

            with cols[i]:

                st.image(
                    product_images[i],
                    use_container_width=True
                )

                st.markdown(f"**{p}**")
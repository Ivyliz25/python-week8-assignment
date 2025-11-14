import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from collections import Counter


# Load and Clean Dataset
@st.cache_data
def load_data():
    df = pd.read_csv("metadata.csv")
    df['publish_time'] = pd.to_datetime(df['publish_time'], errors='coerce')
    df['abstract'] = df['abstract'].fillna('')
    df = df.dropna(subset=['publish_time'])
    return df

df = load_data()


# Streamlit Page Config
st.set_page_config(page_title="COVID-19 Research Analysis", layout="wide")
st.title("📄 COVID-19 Research Paper Analysis")
st.markdown("Explore the metadata of COVID-19 research papers using interactive charts and tables.")


# Sidebar Filters
st.sidebar.header("Filter Options")

# Year Filter
min_year = int(df['publish_time'].dt.year.min())
max_year = int(df['publish_time'].dt.year.max())
year_range = st.sidebar.slider("Select Year Range", min_year, max_year, (2020, max_year))
filtered_df = df[df['publish_time'].dt.year.between(year_range[0], year_range[1])]

# Journal Filter (optional)
top_journals = df['journal'].value_counts().head(20).index.tolist()
selected_journals = st.sidebar.multiselect("Select Journals (optional)", top_journals, default=top_journals)
filtered_df = filtered_df[filtered_df['journal'].isin(selected_journals)]

st.sidebar.markdown(f"Number of papers after filtering: **{len(filtered_df)}**")


# Overview Metrics
st.subheader("📊 Overview Metrics")
col1, col2, col3 = st.columns(3)

col1.metric("Total Papers", len(filtered_df))
col2.metric("Unique Journals", filtered_df['journal'].nunique())
col3.metric("Unique Authors", filtered_df['authors'].dropna().apply(lambda x: len(x.split(';'))).sum())


# Papers per Year Chart
st.subheader("📈 Number of Papers per Year")
papers_per_year = filtered_df['publish_time'].dt.year.value_counts().sort_index()
fig, ax = plt.subplots(figsize=(10,5))
sns.barplot(x=papers_per_year.index, y=papers_per_year.values, palette="viridis", ax=ax)
ax.set_xlabel("Year")
ax.set_ylabel("Number of Papers")
ax.set_title("Papers Published per Year")
st.pyplot(fig)


# Top Journals Chart
st.subheader("🏛️ Top 10 Journals by Paper Count")
top_journals_count = filtered_df['journal'].value_counts().head(10)
fig2, ax2 = plt.subplots(figsize=(10,5))
sns.barplot(x=top_journals_count.values, y=top_journals_count.index, palette="magma", ax=ax2)
ax2.set_xlabel("Number of Papers")
ax2.set_ylabel("Journal")
ax2.set_title("Top 10 Journals")
st.pyplot(fig2)


# Top Authors Chart
st.subheader("🧑‍🔬 Top 10 Authors by Paper Count")
all_authors = filtered_df['authors'].dropna().str.split(';').sum()
author_counts = Counter(all_authors)
top_authors = dict(author_counts.most_common(10))
fig3, ax3 = plt.subplots(figsize=(10,5))
sns.barplot(x=list(top_authors.values()), y=list(top_authors.keys()), palette="coolwarm", ax=ax3)
ax3.set_xlabel("Number of Papers")
ax3.set_ylabel("Author")
ax3.set_title("Top 10 Authors")
st.pyplot(fig3)


# Display Raw Data
st.subheader("📑 Raw Data")
if st.checkbox("Show raw data"):
    st.dataframe(filtered_df[['title', 'authors', 'journal', 'publish_time', 'abstract']])

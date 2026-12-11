# Retail Demand & Sales Intelligence Platform

A data-driven retail analytics project that combines SQL database management, Python-based data analysis, exploratory data analysis (EDA), and demand-related analysis to turn retail data into actionable business insights.

**DEPI Final Project — Team R5**

---

## Table of Contents

- [Project Overview](#project-overview)
- [Business Problem](#business-problem)
- [Project Objectives](#project-objectives)
- [Dataset Overview](#dataset-overview)
- [Technology Stack](#technology-stack)
- [Project Workflow](#project-workflow)
- [Repository Structure](#repository-structure)
- [Getting Started](#getting-started)
- [Database Setup](#database-setup)
- [Running the Analysis](#running-the-analysis)
- [Data Quality Considerations](#data-quality-considerations)
- [Project Scope and Limitations](#project-scope-and-limitations)
- [Team Members](#team-members)
- [Future Improvements](#future-improvements)

---

## Project Overview

The **Retail Demand & Sales Intelligence Platform** is an end-to-end data analytics project designed to explore retail sales and inventory-related data, organize it for querying, and extract meaningful insights that can support business decision-making.

The project brings together SQL and Python to support data preparation, database operations, exploratory analysis, and demand-related investigation.

It focuses on understanding retail performance across different business dimensions, including products, categories, stores, regions, and time.

The project is developed as part of the Digital Egypt Pioneers Initiative (DEPI).

## Business Problem

Retail businesses generate large amounts of sales and inventory data, but raw data alone does not provide a clear understanding of business performance.

Without proper analysis, decision-makers may struggle to:

- Identify top-performing and underperforming products.
- Compare sales performance across stores and regions.
- Understand historical sales trends.
- Investigate inventory and demand patterns.
- Evaluate demand-related estimates before using them in planning decisions.

This project aims to establish a structured analytical workflow that transforms retail data into organized information and measurable business insights.

## Project Objectives

The main objectives are:

1. **Database Management:** Organize retail data using relational database structures and SQL scripts.
2. **Data Preparation:** Inspect data types, missing values, duplicates, and potential data-quality issues.
3. **Exploratory Data Analysis:** Understand distributions, relationships, trends, and patterns in the dataset.
4. **Business Analysis:** Examine performance across products, categories, stores, regions, and dates.
5. **Demand Analysis:** Investigate demand-related variables and forecasting information where supported by the data.
6. **Business Intelligence:** Prepare analytical outputs that can support reporting and future dashboard development.
7. **Reproducibility:** Maintain documented scripts, notebooks, and setup instructions.

## Dataset Overview

The project uses a retail store inventory dataset.

The initial dataset profile documented for the project contains:

| Attribute | Description |
|---|---|
| Records | 73,100 |
| Columns | 15 |
| Date range | 2022-01-01 to 2024-01-01 |
| Initial missing values | 0 |
| Initial exact duplicate rows | 0 |

### Dataset Features

The dataset includes the following fields:

| Column | Description |
|---|---|
| Date | Record date |
| Store ID | Store identifier |
| Product ID | Product identifier |
| Category | Product category |
| Region | Geographic region |
| Inventory Level | Recorded inventory level |
| Units Sold | Number of units sold |
| Units Ordered | Number of units ordered |
| Demand Forecast | Supplied demand forecast value |
| Price | Product price |
| Discount | Discount information |
| Weather Condition | Weather condition |
| Holiday/Promotion | Holiday or promotion indicator |
| Competitor Pricing | Competitor price |
| Seasonality | Season label |

**Note:** The dataset profile represents the initial documented inspection. Data definitions, business meaning, and quality assumptions should be validated before drawing final business conclusions.

The original raw CSV dataset is not included in the current repository snapshot. Database-related SQL assets and scripts are provided separately.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data preparation and analysis |
| Jupyter Notebook | Interactive analytical workflow |
| Pandas | Data manipulation and analysis |
| NumPy | Numerical operations |
| Matplotlib / Seaborn | Data visualization |
| SQL | Database creation and querying |
| SQLite | Local database workflow |
| PostgreSQL / Neon | Optional cloud database preparation |
| Git & GitHub | Version control and project collaboration |

The exact Python dependencies are listed in `requirements.txt`.

## Project Workflow

The project follows a structured analytical workflow:

### 1. Data Understanding

- Inspect the dataset structure.
- Understand available columns and data types.
- Review date coverage and data distributions.
- Identify potential data-quality issues.

### 2. Database Preparation

- Define the database structure.
- Organize SQL statements.
- Prepare scripts for building a local database.
- Provide optional support for preparing the database for Neon PostgreSQL.

### 3. Data Analysis

- Load and inspect the data using Python.
- Perform exploratory data analysis.
- Investigate relationships between retail variables.
- Analyze sales, inventory, and demand-related information.

### 4. Business Intelligence

- Examine performance across available business dimensions.
- Identify patterns that may support business decisions.
- Prepare analytical outputs for reporting and visualization.

### 5. Documentation and Reproducibility

- Maintain SQL scripts and Python utilities.
- Provide notebook and HTML versions of the analysis.
- Document setup instructions and project limitations.

## Repository Structure

```text
Retail-Demand-Sales-Intelligence-Platform/
│
├── README.md
├── Retail_Demand_Sales_Intelligence_Initial_Documentation.pdf
│
├── Retail_Sales_Intelligence.ipynb
├── Retail_Sales_Intelligence.html
│
├── retail_demand.sql
├── readonly_role.sql
│
├── build_db.py
├── make_nb.py
├── prepare_for_neon.py
│
├── requirements.txt
│
├── .env.example
└── .gitignore
```

### File Descriptions

| File | Description |
|---|---|
| `README.md` | Project overview and setup guide |
| `Retail_Demand_Sales_Intelligence_Initial_Documentation.pdf` | Initial project documentation |
| `Retail_Sales_Intelligence.ipynb` | Main analytical notebook |
| `Retail_Sales_Intelligence.html` | HTML export of the notebook |
| `retail_demand.sql` | SQL source used for database preparation |
| `readonly_role.sql` | SQL script for read-only role configuration |
| `build_db.py` | Builds the local database |
| `make_nb.py` | Notebook generation utility |
| `prepare_for_neon.py` | Prepares database assets for Neon |
| `requirements.txt` | Python dependencies |
| `.env.example` | Example environment configuration |
| `.gitignore` | Excludes local and sensitive files from Git tracking |

## Getting Started

### Prerequisites

Make sure you have installed:

- Python 3.10 or later.
- Git.
- Jupyter Notebook or JupyterLab.
- A code editor such as Visual Studio Code (recommended).

### 1. Clone the Repository

```bash
git clone https://github.com/OmarMoGamal13/R5_DEPI_Final_Project-Retail-Demand-Sales-Intelligence-Platform-.git
```

Navigate to the project directory:

```bash
cd R5_DEPI_Final_Project-Retail-Demand-Sales-Intelligence-Platform-
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

On macOS / Linux:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

## Database Setup

### Local Database

The repository includes SQL and Python assets for building a local SQLite database.

Run:

```bash
python build_db.py
```

The script uses the project's SQL source to prepare the local database.

### Optional: Neon PostgreSQL

The repository also includes `prepare_for_neon.py` for preparing database assets for Neon PostgreSQL.

To configure a local environment:

1. Copy `.env.example` to a new file named `.env`.
2. Add your own database connection settings.
3. Follow the configuration expected by the preparation script.
4. Run the preparation script when the required connection details are available.

```bash
python prepare_for_neon.py
```

**Important:** Never upload your actual `.env` file, database passwords, API keys, or private connection strings to GitHub.

## Running the Analysis

Open the main notebook:

```bash
jupyter notebook Retail_Sales_Intelligence.ipynb
```

Alternatively, open the notebook directly using JupyterLab or Visual Studio Code.

Run the notebook cells in order and make sure the required database and data resources are configured.

An HTML version is also available:

`Retail_Sales_Intelligence.html`

This allows the notebook's exported content to be viewed without running the notebook.

## Data Quality Considerations

The initial project documentation identified several issues that require attention during analysis:

- The dataset contains 673 negative values in the supplied `Demand Forecast` field.
- The 2024 portion of the dataset contains only 100 records, compared with 36,500 records for each of 2022 and 2023.
- A `Store ID` may be associated with multiple regions.
- A `Product ID` may be associated with multiple categories.

These observations should be investigated before defining database relationships, calculating final KPIs, or building forecasting models.

Data-quality decisions should be documented rather than silently modifying the original data.

## Project Scope and Limitations

This repository represents the current analytical and database project assets.

The project is intended as an educational and analytical prototype, not a production-grade retail management system.

Important considerations:

- Forecasting outputs should not be treated as guaranteed future demand.
- Model performance should be evaluated using an appropriate validation strategy and a clearly defined baseline.
- Business conclusions must be supported by actual analytical results.
- Dashboard and deployment capabilities should only be considered complete when their corresponding implementation and evidence are included in the repository.
- Dataset limitations may affect the reliability of some comparisons and time-based conclusions.

## Team Members

**DEPI — Team R5**

| Member | Role |
|---|---|
| Omar Mohamed | Team Leader — Coordination, GitHub integration, and project review |
| Ahmed | Project proposal and planning |
| Sosana | Stakeholder analysis and use cases |
| Mariam | Functional and non-functional requirements |
| Marolika | Risk assessment, KPIs, and research coordination |

All team members contribute to reviewing the project, validating results, and preparing the final deliverables.

## Future Improvements

Potential extensions include:

- Expanding SQL analytical queries.
- Improving data-quality validation and documentation.
- Developing additional business-focused KPIs.
- Comparing suitable regression models against a baseline.
- Improving time-aware demand forecasting evaluation.
- Developing an interactive business intelligence dashboard.
- Adding automated validation tests.
- Improving deployment and reproducibility.

---

## Acknowledgements

Developed as part of the **Digital Egypt Pioneers Initiative (DEPI)**.

**Project:** Retail Demand & Sales Intelligence Platform  
**Team:** R5  
**Repository Owner:** Omar Mohamed


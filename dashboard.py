"""
📊 Books Database - Interactive Dashboard
Dashboard interattiva per analisi e visualizzazione dati libri

Features:
- Overview con KPI principali
- Grafici interattivi (Plotly)
- Search & Filter avanzato
- Export data con un click
- Category analysis dettagliata
- CLI Terminal integrato

Usage:
    streamlit run dashboard.py
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
from datetime import datetime
import logging
import subprocess
import sys

from db_manager import DatabaseManager
from analytics import BooksAnalytics
from exporters import DataExporter

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== PAGE CONFIG ====================

st.set_page_config(
    page_title="Books Database Dashboard",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== CUSTOM CSS ====================

st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1.5rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .stMetric {
        background-color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.12);
    }
    .terminal-output {
        background-color: #1e1e1e;
        color: #00ff00;
        padding: 1rem;
        border-radius: 0.5rem;
        font-family: 'Courier New', monospace;
        white-space: pre-wrap;
        max-height: 600px;
        overflow-y: auto;
    }
    .cli-command {
        background-color: #2d2d2d;
        color: #ffffff;
        padding: 0.5rem;
        border-radius: 0.3rem;
        font-family: 'Courier New', monospace;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# ==================== DATABASE CONNECTION ====================

@st.cache_resource
def get_database():
    """Inizializza e cachea connessione database"""
    try:
        db = DatabaseManager()
        logger.info("Database connesso con successo")
        return db
    except Exception as e:
        logger.error(f"Errore connessione database: {e}")
        st.error(f"⚠️ Errore connessione database: {e}")
        return None

@st.cache_resource
def get_analytics(_db):
    """Inizializza analytics engine"""
    return BooksAnalytics(_db)

@st.cache_resource
def get_exporter(_db):
    """Inizializza data exporter"""
    return DataExporter(_db)

# ==================== DATA LOADING ====================

@st.cache_data(ttl=300)
def load_all_books(_db):
    """Carica tutti i libri (cached per 5 minuti)"""
    books = _db.get_all_books()
    return list(books) if books else []

@st.cache_data(ttl=300)
def load_summary(_analytics):
    """Carica summary statistiche"""
    return _analytics.get_database_summary()

@st.cache_data(ttl=300)
def load_price_stats(_analytics):
    """Carica statistiche prezzi"""
    return _analytics.get_price_statistics()

@st.cache_data(ttl=300)
def load_rating_stats(_analytics):
    """Carica statistiche rating"""
    return _analytics.get_rating_statistics()

@st.cache_data(ttl=300)
def load_category_stats(_analytics):
    """Carica statistiche categorie"""
    return _analytics.get_category_statistics()

# ==================== HELPER FUNCTIONS ====================

def create_books_dataframe(books):
    """Converte lista libri in DataFrame"""
    if not books:
        return pd.DataFrame()

    data = []
    for book in books:
        data.append({
            'ID': book.id,
            'Title': book.title,
            'Price': float(book.price) if book.price else 0,
            'Rating': book.rating,
            'Category': book.category,
            'Availability': book.availability,
            'UPC': book.upc,
            'URL': book.url
        })

    return pd.DataFrame(data)

def format_price(price):
    """Formatta prezzo in £"""
    return f"£{price:.2f}"

def format_percentage(value):
    """Formatta percentuale"""
    return f"{value:.1f}%"

def run_cli_command(command_parts):
    """Esegue comando CLI e ritorna output"""
    try:
        # Esegui comando
        result = subprocess.run(
            [sys.executable, 'cli.py'] + command_parts,
            capture_output=True,
            text=True,
            timeout=30
        )

        # Combina stdout e stderr
        output = result.stdout
        if result.stderr:
            output += "\n" + result.stderr

        return output, result.returncode

    except subprocess.TimeoutExpired:
        return "❌ Command timeout (>30s)", 1
    except Exception as e:
        return f"❌ Error executing command: {e}", 1

# ==================== MAIN APP ====================

def main():
    """Main dashboard application"""

    # Header
    st.markdown('<h1 class="main-header">📚 Books Database Dashboard</h1>', unsafe_allow_html=True)

    # Initialize
    db = get_database()
    if not db:
        st.stop()

    analytics = get_analytics(db)
    exporter = get_exporter(db)

    # Sidebar
    with st.sidebar:
        st.markdown("### 📚 Books Database")
        st.markdown("---")

        # Navigation
        page = st.radio(
            "📑 Navigation",
            [
                "🏠 Overview", 
                "📊 Analytics", 
                "🔍 Search & Filter", 
                "📁 Export Data", 
                "📂 Categories",
                "💻 CLI Terminal"
            ]
        )

        st.markdown("---")

        # Refresh button
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

        st.markdown("---")
        st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # ==================== PAGE ROUTING ====================

    if page == "🏠 Overview":
        show_overview_page(db, analytics)

    elif page == "📊 Analytics":
        show_analytics_page(db, analytics)

    elif page == "🔍 Search & Filter":
        show_search_page(db)

    elif page == "📁 Export Data":
        show_export_page(db, exporter)

    elif page == "📂 Categories":
        show_categories_page(db, analytics)

    elif page == "💻 CLI Terminal":
        show_cli_page(db, analytics, exporter)


# ==================== CLI TERMINAL PAGE ====================

def show_cli_page(db, analytics, exporter):
    """Pagina CLI Terminal integrato"""

    st.header("💻 CLI Terminal")
    st.markdown("---")

    st.info("🎯 Esegui comandi CLI direttamente dalla dashboard!")

    # Quick Commands
    st.subheader("⚡ Quick Commands")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        if st.button("📊 Show Stats", use_container_width=True):
            st.session_state.cli_command = "stats"
            st.session_state.run_command = True

    with col2:
        if st.button("📋 List Categories", use_container_width=True):
            st.session_state.cli_command = "list categories"
            st.session_state.run_command = True

    with col3:
        if st.button("💎 Top Expensive", use_container_width=True):
            st.session_state.cli_command = "list top --sort price --limit 10"
            st.session_state.run_command = True

    with col4:
        if st.button("ℹ️ Database Info", use_container_width=True):
            st.session_state.cli_command = "info"
            st.session_state.run_command = True

    st.markdown("---")

    # Command Builder
    st.subheader("🔧 Command Builder")

    command_type = st.selectbox(
        "Select Command",
        ["stats", "search", "export", "list", "category", "info"]
    )

    command_parts = [command_type]

    # Command-specific options
    if command_type == "search":
        col1, col2 = st.columns(2)
        with col1:
            query = st.text_input("Search Query", "fiction")
            command_parts.append(f'"{query}"')

        with col2:
            rating = st.selectbox("Filter by Rating", ["None", "1", "2", "3", "4", "5"])
            if rating != "None":
                command_parts.extend(["--rating", rating])

        col1, col2, col3 = st.columns(3)
        with col1:
            min_price = st.number_input("Min Price", min_value=0.0, value=0.0, step=1.0)
            if min_price > 0:
                command_parts.extend(["--min-price", str(min_price)])

        with col2:
            max_price = st.number_input("Max Price", min_value=0.0, value=100.0, step=1.0)
            if max_price > 0:
                command_parts.extend(["--max-price", str(max_price)])

        with col3:
            limit = st.number_input("Limit Results", min_value=1, value=20, step=1)
            command_parts.extend(["--limit", str(limit)])

    elif command_type == "export":
        col1, col2 = st.columns(2)
        with col1:
            export_format = st.selectbox("Format", ["csv", "json", "md", "stats", "all"])
            command_parts.extend(["--format", export_format])

        with col2:
            category = st.text_input("Category (optional)", "")
            if category:
                command_parts.extend(["--category", category])

    elif command_type == "list":
        col1, col2 = st.columns(2)
        with col1:
            list_type = st.selectbox("List Type", ["categories", "top"])
            command_parts.append(list_type)

        with col2:
            if list_type == "top":
                sort_order = st.selectbox("Sort", ["price", "cheapest"])
                command_parts.extend(["--sort", sort_order])

                limit = st.number_input("Limit", min_value=1, value=10, step=1)
                command_parts.extend(["--limit", str(limit)])

    elif command_type == "category":
        col1, col2 = st.columns(2)
        with col1:
            cat_stats = load_category_stats(analytics)
            categories = sorted(cat_stats.keys())
            selected_cat = st.selectbox("Category", categories)
            command_parts.append(selected_cat)

        with col2:
            show_books = st.checkbox("Show Books", value=True)
            if show_books:
                command_parts.append("--show-books")

                limit = st.number_input("Books Limit", min_value=1, value=20, step=1)
                command_parts.extend(["--limit", str(limit)])

    # Display command
    command_str = "python cli.py " + " ".join(command_parts)
    st.markdown(f'<div class="cli-command">$ {command_str}</div>', unsafe_allow_html=True)

    # Execute button
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("▶️ Execute", type="primary", use_container_width=True):
            st.session_state.cli_command = " ".join(command_parts)
            st.session_state.run_command = True

    with col2:
        if st.button("🗑️ Clear Output", use_container_width=True):
            if 'cli_output' in st.session_state:
                del st.session_state.cli_output
            if 'cli_command' in st.session_state:
                del st.session_state.cli_command

    st.markdown("---")

    # Execute command
    if st.session_state.get('run_command', False):
        command = st.session_state.get('cli_command', '')

        if command:
            with st.spinner(f"Executing: {command}..."):
                output, return_code = run_cli_command(command.split())

                st.session_state.cli_output = output
                st.session_state.cli_return_code = return_code

        st.session_state.run_command = False

    # Display output
    if 'cli_output' in st.session_state:
        st.subheader("📟 Terminal Output")

        if st.session_state.get('cli_return_code', 0) == 0:
            st.success("✅ Command executed successfully")
        else:
            st.error("❌ Command failed")

        st.markdown(
            f'<div class="terminal-output">{st.session_state.cli_output}</div>',
            unsafe_allow_html=True
        )

    # Help Section
    st.markdown("---")

    with st.expander("📖 CLI Commands Help"):
        st.markdown("""
        ### Available Commands

        **📊 STATS**
        ```bash
        python cli.py stats
        ```
        Show complete database statistics

        **🔍 SEARCH**
        ```bash
        python cli.py search "query" [--rating 5] [--min-price 20] [--max-price 40]
        ```
        Search books with filters

        **📥 EXPORT**
        ```bash
        python cli.py export --format csv [--category Fiction]
        ```
        Export data (formats: csv, json, md, stats, all)

        **📋 LIST**
        ```bash
        python cli.py list categories
        python cli.py list top --sort price --limit 10
        ```
        List categories or top books

        **📂 CATEGORY**
        ```bash
        python cli.py category Fiction --show-books --limit 20
        ```
        Show category details

        **ℹ️ INFO**
        ```bash
        python cli.py info
        ```
        Show database information
        """)


# ==================== OVERVIEW PAGE ====================

def show_overview_page(db, analytics):
    """Dashboard overview con KPI principali"""

    st.header("🏠 Dashboard Overview")
    st.markdown("---")

    # Load data
    summary = load_summary(analytics)
    price_stats = load_price_stats(analytics)
    rating_stats = load_rating_stats(analytics)

    # KPI Metrics
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="📚 Total Books",
            value=f"{summary['overview']['total_books']:,}",
            delta=None
        )

    with col2:
        st.metric(
            label="📂 Categories",
            value=summary['overview']['total_categories'],
            delta=None
        )

    with col3:
        st.metric(
            label="💰 Avg Price",
            value=format_price(price_stats['mean']),
            delta=None
        )

    with col4:
        st.metric(
            label="⭐ Avg Rating",
            value=f"{rating_stats['mean']:.2f}/5",
            delta=None
        )

    st.markdown("---")

    # Charts Row 1
    col1, col2 = st.columns(2)

    with col1:
        # Price Distribution
        st.subheader("💰 Price Distribution")
        price_class = analytics.classify_books_by_price()

        labels = ['Budget (<£20)', 'Mid-range (£20-40)', 'Premium (>£40)']
        values = [price_class['budget'], price_class['mid_range'], price_class['premium']]

        fig = go.Figure(data=[
            go.Bar(
                x=labels,
                y=values,
                marker_color=['#2ecc71', '#3498db', '#e74c3c'],
                text=values,
                textposition='auto'
            )
        ])
        fig.update_layout(
            height=400,
            yaxis_title="Number of Books",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Rating Distribution
        st.subheader("⭐ Rating Distribution")
        rating_dist = analytics.get_rating_distribution()

        stars = [f"{i}★" for i in range(1, 6)]
        counts = [rating_dist.get(i, 0) for i in range(1, 6)]

        fig = go.Figure(data=[
            go.Bar(
                x=stars,
                y=counts,
                marker_color='#f39c12',
                text=counts,
                textposition='auto'
            )
        ])
        fig.update_layout(
            height=400,
            yaxis_title="Number of Books",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Charts Row 2
    col1, col2 = st.columns(2)

    with col1:
        # Top 10 Categories
        st.subheader("📊 Top 10 Categories")
        top_cats = analytics.get_most_popular_categories(10)

        categories = [cat for cat, _ in top_cats]
        counts = [count for _, count in top_cats]

        fig = go.Figure(data=[
            go.Bar(
                y=categories[::-1],
                x=counts[::-1],
                orientation='h',
                marker_color='#9b59b6',
                text=counts[::-1],
                textposition='auto'
            )
        ])
        fig.update_layout(
            height=400,
            xaxis_title="Number of Books",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        # Availability Status
        st.subheader("📦 Availability Status")
        avail = analytics.get_availability_summary()

        fig = go.Figure(data=[
            go.Pie(
                labels=['In Stock', 'Out of Stock'],
                values=[avail['in_stock'], avail['out_of_stock']],
                marker_colors=['#2ecc71', '#e74c3c'],
                hole=0.4
            )
        ])
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)


# ==================== ANALYTICS PAGE ====================

def show_analytics_page(db, analytics):
    """Pagina analytics avanzata"""

    st.header("📊 Advanced Analytics")
    st.markdown("---")

    # Price Statistics
    st.subheader("💰 Price Analysis")

    price_stats = load_price_stats(analytics)

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Mean", format_price(price_stats['mean']))
    with col2:
        st.metric("Median", format_price(price_stats['median']))
    with col3:
        st.metric("Min", format_price(price_stats['min']))
    with col4:
        st.metric("Max", format_price(price_stats['max']))
    with col5:
        st.metric("Std Dev", format_price(price_stats['stdev']))

    st.markdown("---")

    # Most Expensive & Cheapest Books
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("💎 Top 10 Most Expensive")
        expensive = analytics.get_most_expensive_books(10)

        df_expensive = pd.DataFrame([
            {
                'Title': book.title[:40] + '...' if len(book.title) > 40 else book.title,
                'Price': format_price(book.price),
                'Rating': '⭐' * book.rating
            }
            for book in expensive
        ])
        st.dataframe(df_expensive, use_container_width=True, hide_index=True)

    with col2:
        st.subheader("💵 Top 10 Cheapest")
        cheapest = analytics.get_cheapest_books(10)

        df_cheapest = pd.DataFrame([
            {
                'Title': book.title[:40] + '...' if len(book.title) > 40 else book.title,
                'Price': format_price(book.price),
                'Rating': '⭐' * book.rating
            }
            for book in cheapest
        ])
        st.dataframe(df_cheapest, use_container_width=True, hide_index=True)

    st.markdown("---")

    # Category Statistics
    st.subheader("📂 Category Statistics")

    cat_stats = load_category_stats(analytics)

    # Converti in DataFrame
    cat_df = pd.DataFrame([
        {
            'Category': cat,
            'Books': data['count'],
            'Avg Price': format_price(data['avg_price']),
            'Min Price': format_price(data['min_price']),
            'Max Price': format_price(data['max_price']),
            'Avg Rating': f"{data['avg_rating']:.2f}"
        }
        for cat, data in sorted(cat_stats.items(), key=lambda x: x[1]['count'], reverse=True)
    ])

    st.dataframe(cat_df, use_container_width=True, hide_index=True, height=400)


# ==================== SEARCH PAGE ====================

def show_search_page(db):
    """Pagina search & filter"""

    st.header("🔍 Search & Filter Books")
    st.markdown("---")

    # Load all books
    books = load_all_books(db)
    df = create_books_dataframe(books)

    if df.empty:
        st.warning("⚠️ No books found in database")
        return

    # Filters
    col1, col2, col3 = st.columns(3)

    with col1:
        # Search by title
        search_term = st.text_input("🔍 Search by Title", placeholder="Enter book title...")

    with col2:
        # Filter by category
        categories = ['All'] + sorted(df['Category'].unique().tolist())
        selected_category = st.selectbox("📂 Category", categories)

    with col3:
        # Filter by rating
        ratings = ['All'] + list(range(1, 6))
        selected_rating = st.selectbox("⭐ Rating", ratings)

    # Price range slider
    min_price = float(df['Price'].min())
    max_price = float(df['Price'].max())

    price_range = st.slider(
        "💰 Price Range",
        min_value=min_price,
        max_value=max_price,
        value=(min_price, max_price),
        format="£%.2f"
    )

    # Apply filters
    filtered_df = df.copy()

    if search_term:
        filtered_df = filtered_df[filtered_df['Title'].str.contains(search_term, case=False, na=False)]

    if selected_category != 'All':
        filtered_df = filtered_df[filtered_df['Category'] == selected_category]

    if selected_rating != 'All':
        filtered_df = filtered_df[filtered_df['Rating'] == selected_rating]

    filtered_df = filtered_df[
        (filtered_df['Price'] >= price_range[0]) & 
        (filtered_df['Price'] <= price_range[1])
    ]

    st.markdown("---")

    # Results
    st.subheader(f"📚 Results: {len(filtered_df)} books")

    # Display dataframe
    st.dataframe(
        filtered_df.style.format({'Price': '£{:.2f}'}),
        use_container_width=True,
        hide_index=True,
        height=500
    )

    # Download button
    if not filtered_df.empty:
        csv = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Results (CSV)",
            data=csv,
            file_name=f"filtered_books_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )


# ==================== EXPORT PAGE ====================

def show_export_page(db, exporter):
    """Pagina export data"""

    st.header("📁 Export Data")
    st.markdown("---")

    st.subheader("🎯 Quick Export")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("📄 Export All Books (CSV)", use_container_width=True):
            with st.spinner("Exporting..."):
                filepath = exporter.export_all_books_to_csv()
                if filepath:
                    st.success(f"✅ Exported to: {filepath}")
                else:
                    st.error("❌ Export failed")

    with col2:
        if st.button("📋 Export Statistics (JSON)", use_container_width=True):
            with st.spinner("Exporting..."):
                filepath = exporter.export_statistics_to_json()
                if filepath:
                    st.success(f"✅ Exported to: {filepath}")
                else:
                    st.error("❌ Export failed")

    with col3:
        if st.button("📝 Generate Report (MD)", use_container_width=True):
            with st.spinner("Generating..."):
                filepath = exporter.generate_markdown_report()
                if filepath:
                    st.success(f"✅ Generated: {filepath}")
                else:
                    st.error("❌ Generation failed")

    st.markdown("---")

    # Export All Formats
    st.subheader("📦 Export All Formats")

    base_name = st.text_input(
        "File Base Name",
        value=f"export_{datetime.now().strftime('%Y%m%d')}",
        help="Base name for exported files"
    )

    if st.button("🚀 Export All Formats", use_container_width=True, type="primary"):
        with st.spinner("Exporting all formats..."):
            results = exporter.export_all_formats(base_name)

            if results:
                st.success("✅ All formats exported successfully!")

                for format_type, filepath in results.items():
                    if filepath:
                        st.text(f"  • {format_type}: {filepath}")
            else:
                st.error("❌ Export failed")

    st.markdown("---")

    # Export Summary
    st.subheader("📊 Export Directory")

    summary = exporter.get_export_summary()

    if summary.get('total_files', 0) > 0:
        st.info(f"📁 **Directory**: {summary['export_directory']}")
        st.metric("Total Files", summary['total_files'])

        # Files table
        files_df = pd.DataFrame(summary['files'])
        files_df['size_kb'] = files_df['size_kb'].apply(lambda x: f"{x:.2f} KB")
        files_df['modified'] = pd.to_datetime(files_df['modified']).dt.strftime('%Y-%m-%d %H:%M:%S')

        st.dataframe(
            files_df.rename(columns={
                'name': 'File Name',
                'size_kb': 'Size',
                'modified': 'Last Modified'
            }),
            use_container_width=True,
            hide_index=True,
            height=400
        )
    else:
        st.warning("⚠️ No exported files found")


# ==================== CATEGORIES PAGE ====================

def show_categories_page(db, analytics):
    """Pagina analisi categorie"""

    st.header("📂 Category Analysis")
    st.markdown("---")

    # Load category stats
    cat_stats = load_category_stats(analytics)

    # Category selector
    categories = sorted(cat_stats.keys())
    selected_cat = st.selectbox("Select Category", categories, index=0)

    if selected_cat:
        st.markdown("---")

        # Category metrics
        stats = cat_stats[selected_cat]

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("📚 Total Books", stats['count'])

        with col2:
            st.metric("💰 Avg Price", format_price(stats['avg_price']))

        with col3:
            st.metric("⭐ Avg Rating", f"{stats['avg_rating']:.2f}")

        with col4:
            price_range = f"£{stats['price_range'][0]:.2f} - £{stats['price_range'][1]:.2f}"
            st.metric("📊 Price Range", price_range)

        st.markdown("---")

        # Category books
        st.subheader(f"📖 Books in {selected_cat}")

        books = db.get_books_by_category(selected_cat)
        books_list = list(books) if books else []

        if books_list:
            df = create_books_dataframe(books_list)

            st.dataframe(
                df[['Title', 'Price', 'Rating', 'Availability']].style.format({'Price': '£{:.2f}'}),
                use_container_width=True,
                hide_index=True,
                height=400
            )

            # Export category
            col1, col2 = st.columns(2)

            with col1:
                if st.button("📄 Export Category (CSV)", use_container_width=True):
                    exporter = get_exporter(db)
                    filepath = exporter.export_category_to_csv(selected_cat)
                    if filepath:
                        st.success(f"✅ Exported: {filepath}")

            with col2:
                if st.button("📋 Export Category (JSON)", use_container_width=True):
                    exporter = get_exporter(db)
                    filepath = exporter.export_category_to_json(selected_cat)
                    if filepath:
                        st.success(f"✅ Exported: {filepath}")
        else:
            st.warning("⚠️ No books in this category")


# ==================== RUN APP ====================

if __name__ == "__main__":
    main()

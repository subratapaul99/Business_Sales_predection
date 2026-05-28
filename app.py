import streamlit as st
import pandas as pd
import numpy as np
import json, joblib, os, io
from datetime import datetime, date
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ─── Page Config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Business Sales Prediction Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Blue Corporate CSS ───────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    /* ── Base ── */
    html, body, .stApp { font-family: 'Inter', sans-serif !important; background-color: #f0f4fa; }

    /* ── Animations ── */
    @keyframes fadeSlideDown {
        from { opacity: 0; transform: translateY(-12px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(8px); }
        to   { opacity: 1; transform: translateY(0); }
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a2540 0%, #0d3566 100%);
        border-right: 1px solid #1a56db33;
    }
    section[data-testid="stSidebar"] * { color: #e8f0fe !important; }
    section[data-testid="stSidebar"] .stSelectbox label,
    section[data-testid="stSidebar"] .stMultiSelect label { color: #a8c4f0 !important; font-size:0.8rem !important; }
    section[data-testid="stSidebar"] hr { border-color: #1a56db55 !important; }

    /* ── Header ── */
    .corp-header {
        background: linear-gradient(135deg, #0a2540 0%, #1a56db 100%);
        padding: 28px 36px; border-radius: 16px; margin-bottom: 24px;
        box-shadow: 0 4px 24px rgba(26,86,219,0.25);
        animation: fadeSlideDown 0.5s ease;
    }
    .corp-header h1 { color: white; margin: 0; font-size: 2rem; font-weight: 800; letter-spacing: -0.5px; }
    .corp-header p  { color: #a8c4f0; margin: 0; font-size: 0.9rem; margin-top: 6px; }

    /* ── KPI Cards ── */
    .kpi-card {
        background: white; border-radius: 14px; padding: 22px 24px;
        border-top: 4px solid #1a56db;
        box-shadow: 0 2px 12px rgba(0,0,0,0.07);
        text-align: center; margin-bottom: 4px;
        transition: all 0.25s ease;
        animation: fadeIn 0.4s ease;
    }
    .kpi-card:hover { transform: translateY(-3px); box-shadow: 0 8px 24px rgba(26,86,219,0.15); }
    .kpi-card .val  { font-size: 1.9rem; font-weight: 800; color: #000000; }
    .kpi-card .lbl  { font-size: 0.78rem; color: #6b7280; margin-top: 4px; text-transform: uppercase; letter-spacing: 0.05em; }
    .kpi-card .dlta { font-size: 0.82rem; color: #1a56db; font-weight: 600; margin-top: 2px; }

    /* ── Section titles ── */
    .section-title {
        font-size: 1.15rem; font-weight: 700; color: #000000;
        border-left: 4px solid #1a56db; padding-left: 12px;
        margin: 18px 0 14px 0;
    }

    /* ── Predict result ── */
    .predict-result {
        background: linear-gradient(135deg, #0a2540, #1a56db);
        border-radius: 16px; padding: 32px; text-align: center;
        box-shadow: 0 6px 28px rgba(26,86,219,0.3); margin: 16px 0;
        animation: fadeIn 0.5s ease;
    }
    .predict-result .amount { font-size: 3.2rem; font-weight: 800; color: white; }
    .predict-result .label  { color: #a8c4f0; font-size: 0.9rem; margin-bottom: 8px; }
    .predict-result .range  { color: #dbeafe; font-size: 0.85rem; margin-top: 8px; }

    /* ── Chat bubbles ── */
    .chat-user {
        background: linear-gradient(135deg, #1a56db, #2563eb);
        color: white; padding: 12px 18px;
        border-radius: 18px 18px 4px 18px;
        margin: 8px 0 8px 60px; font-size: 0.92rem;
        box-shadow: 0 2px 8px rgba(26,86,219,0.25);
        animation: fadeIn 0.3s ease;
    }
    .chat-ai {
        background: white; color: #000000;
        padding: 14px 18px; border-radius: 18px 18px 18px 4px;
        margin: 8px 60px 8px 0; font-size: 0.92rem;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        border-left: 3px solid #1a56db;
        animation: fadeIn 0.3s ease;
    }
    .chat-ai strong { color: #1a56db; }

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        background: white; border-radius: 12px; padding: 5px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.07); gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        font-weight: 600; font-size: 0.9rem; color: #6b7280;
        border-radius: 8px; padding: 8px 16px;
        transition: all 0.2s ease;
    }
    .stTabs [data-baseweb="tab"]:hover { background: #f0f4fa !important; color: #0a2540 !important; }
    .stTabs [aria-selected="true"] { background: #1a56db !important; color: white !important; }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, #1a56db, #0a2540) !important;
        color: white !important; border: none !important; border-radius: 10px !important;
        font-weight: 600 !important; font-size: 0.92rem !important;
        box-shadow: 0 3px 12px rgba(26,86,219,0.3) !important;
        transition: all 0.25s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(26,86,219,0.45) !important;
    }
    .stButton > button:active { transform: translateY(0px) !important; }

    /* ── Download buttons ── */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #059669, #047857) !important;
        color: white !important; border: none !important;
        border-radius: 10px !important; font-weight: 600 !important;
        box-shadow: 0 3px 12px rgba(5,150,105,0.3) !important;
        transition: all 0.25s ease !important;
    }
    .stDownloadButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(5,150,105,0.45) !important;
    }

    /* ── Metric containers ── */
    div[data-testid="metric-container"] {
        background: white; border-radius: 12px; padding: 16px;
        border-top: 3px solid #1a56db;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        transition: all 0.25s ease;
    }
    div[data-testid="metric-container"]:hover { transform: translateY(-2px); box-shadow: 0 6px 18px rgba(26,86,219,0.12); }
    div[data-testid="metric-container"] label { color: #6b7280 !important; font-size: 0.8rem !important; }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] { color: #000000 !important; font-weight: 700 !important; }

    /* ── All text black in main ── */
    .main label { color: #000000 !important; font-weight: 500; }
    .main p, .main li { color: #000000 !important; }
    .main h1, .main h2, .main h3 { color: #000000 !important; }
    div[data-testid="stMarkdownContainer"] p  { color: #000000 !important; }
    div[data-testid="stMarkdownContainer"] li { color: #000000 !important; }
    div[data-testid="stMarkdownContainer"] h3 { color: #000000 !important; }

    /* ── Input fields ── */
    .stSelectbox > div > div {
        background: white !important; border-radius: 8px !important;
        border: 1.5px solid #e5e7eb !important;
        transition: all 0.2s ease !important;
    }
    .stSelectbox > div > div:focus-within { border-color: #1a56db !important; box-shadow: 0 0 0 3px rgba(26,86,219,0.1) !important; }
    .stSelectbox > div > div > div { color: #000000 !important; }
    [data-baseweb="select"] span, [data-baseweb="select"] div { color: #000000 !important; }
    [data-baseweb="select"] input { color: #000000 !important; }
    input, textarea { color: #000000 !important; }
    div[data-testid="stSlider"] label { color: #000000 !important; }
    div[data-testid="stSelectbox"] label { color: #000000 !important; }

    /* ── Dataframe ── */
    .stDataFrame { border-radius: 12px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.06); }

    /* ── Alert boxes ── */
    div[data-testid="stAlert"] { border-radius: 10px !important; }
    div[data-testid="stAlert"] p { color: #000000 !important; }

    /* ── Spinner color ── */
    .stSpinner > div { border-top-color: #1a56db !important; }

    /* ── Custom scrollbar ── */
    ::-webkit-scrollbar { width: 6px; height: 6px; }
    ::-webkit-scrollbar-track { background: #f0f4fa; }
    ::-webkit-scrollbar-thumb { background: #1a56db; border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: #0a2540; }
</style>
""", unsafe_allow_html=True)


# ─── Chart theme ──────────────────────────────────────────────────────────────
CORP_COLORS = ['#1a56db','#0a2540','#3b82f6','#60a5fa','#93c5fd','#1e40af','#2563eb']
CHART_LAYOUT = dict(
    plot_bgcolor='white', paper_bgcolor='white',
    font=dict(color='#374151', family='Inter, sans-serif'),
    margin=dict(t=40, b=20, l=10, r=10)
)

# ─── Load Data & Model ────────────────────────────────────────────────────────
BASE = os.path.dirname(os.path.abspath(__file__))

@st.cache_data
def load_data():
    df = pd.read_csv(os.path.join(BASE, 'data', 'sales.csv'))
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_').str.replace('-', '_')
    df['order_date'] = pd.to_datetime(df['order_date'], dayfirst=True)
    df['ship_date']  = pd.to_datetime(df['ship_date'],  dayfirst=True)
    df['year']        = df['order_date'].dt.year
    df['month']       = df['order_date'].dt.month
    df['day']         = df['order_date'].dt.day
    df['day_of_week'] = df['order_date'].dt.dayofweek
    df['quarter']     = df['order_date'].dt.quarter
    df['is_weekend']  = df['day_of_week'].isin([5,6]).astype(int)
    df['ship_days']   = (df['ship_date'] - df['order_date']).dt.days
    return df

@st.cache_resource
def load_model():
    model = joblib.load(os.path.join(BASE, 'models', 'sales_model.pkl'))
    with open(os.path.join(BASE, 'models', 'feature_columns.json')) as f:
        cols = json.load(f)
    with open(os.path.join(BASE, 'models', 'metadata.json')) as f:
        meta = json.load(f)
    return model, cols, meta

df       = load_data()
model, feature_columns, metadata = load_model()

# ─── Chatbot helper ───────────────────────────────────────────────────────────
def get_data_context(df_filtered):
    top_cat    = df_filtered.groupby('category')['sales'].sum().idxmax()
    top_region = df_filtered.groupby('region')['sales'].sum().idxmax()
    top_sub    = df_filtered.groupby('sub_category')['sales'].sum().idxmax()
    monthly    = df_filtered.groupby('month')['sales'].sum()
    best_month = monthly.idxmax()
    month_names = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',
                   7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}
    return f"""
You are a professional business sales analyst AI assistant. Answer questions based ONLY on this sales data summary:

DATASET OVERVIEW:
- Total Orders: {len(df_filtered):,}
- Total Revenue: ${df_filtered['sales'].sum():,.2f}
- Average Order Value: ${df_filtered['sales'].mean():,.2f}
- Date Range: {df_filtered['order_date'].min().strftime('%Y-%m-%d')} to {df_filtered['order_date'].max().strftime('%Y-%m-%d')}

SALES BY CATEGORY:
{df_filtered.groupby('category')['sales'].sum().to_string()}

SALES BY REGION:
{df_filtered.groupby('region')['sales'].sum().to_string()}

SALES BY SEGMENT:
{df_filtered.groupby('segment')['sales'].sum().to_string()}

TOP 5 SUB-CATEGORIES:
{df_filtered.groupby('sub_category')['sales'].sum().sort_values(ascending=False).head(5).to_string()}

MONTHLY SALES:
{monthly.to_string()}

KEY INSIGHTS:
- Top Category: {top_cat}
- Top Region: {top_region}
- Best Sub-Category: {top_sub}
- Best Month: {month_names.get(best_month, best_month)}
- Model R² Score: {metadata['model_metrics']['R2']}

Answer concisely and professionally. Use bullet points when listing items. Format numbers with $ and commas.
"""

def chat_with_ai(messages, df_filtered):
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=st.session_state.get('api_key', ''))
        system_prompt = get_data_context(df_filtered)
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=600,
            system=system_prompt,
            messages=messages
        )
        return response.content[0].text
    except Exception as e:
        return f"⚠️ Error: {str(e)}\n\nPlease check your API key in the sidebar."

# ─── Report generators ────────────────────────────────────────────────────────
def generate_excel_report(df_filtered):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        workbook  = writer.book

        # Formats
        header_fmt = workbook.add_format({'bold':True,'bg_color':'#0a2540','font_color':'white','border':1,'align':'center'})
        money_fmt  = workbook.add_format({'num_format':'$#,##0.00','border':1})
        title_fmt  = workbook.add_format({'bold':True,'font_size':14,'font_color':'#0a2540'})
        pct_fmt    = workbook.add_format({'num_format':'0.0%','border':1})
        normal_fmt = workbook.add_format({'border':1})

        # ── Sheet 1: Summary ──
        ws = workbook.add_worksheet('Executive Summary')
        ws.set_column('A:A', 30); ws.set_column('B:B', 20)
        ws.write('A1', 'Sales Intelligence Report', title_fmt)
        ws.write('A2', f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}')
        ws.write('A4', 'KPI', header_fmt); ws.write('B4', 'Value', header_fmt)
        kpis = [
            ('Total Revenue', f"${df_filtered['sales'].sum():,.2f}"),
            ('Total Orders',  f"{len(df_filtered):,}"),
            ('Avg Order Value', f"${df_filtered['sales'].mean():,.2f}"),
            ('Max Single Order', f"${df_filtered['sales'].max():,.2f}"),
            ('Top Category', df_filtered.groupby('category')['sales'].sum().idxmax()),
            ('Top Region',   df_filtered.groupby('region')['sales'].sum().idxmax()),
        ]
        for i,(k,v) in enumerate(kpis):
            ws.write(4+i, 0, k, normal_fmt)
            ws.write(4+i, 1, v, normal_fmt)

        # ── Sheet 2: Raw Data ──
        cols = ['order_date','category','sub_category','region','segment','product_name','sales','ship_days']
        df_filtered[cols].to_excel(writer, sheet_name='Raw Data', index=False)
        ws2 = writer.sheets['Raw Data']
        for col_num, col_name in enumerate(cols):
            ws2.write(0, col_num, col_name, header_fmt)
        ws2.set_column('A:A', 14); ws2.set_column('B:H', 16)

        # ── Sheet 3: Category Summary ──
        cat_df = df_filtered.groupby('category').agg(
            Total_Sales=('sales','sum'), Orders=('sales','count'), Avg_Sale=('sales','mean')
        ).reset_index()
        cat_df.to_excel(writer, sheet_name='By Category', index=False)
        ws3 = writer.sheets['By Category']
        for col_num, val in enumerate(cat_df.columns):
            ws3.write(0, col_num, val, header_fmt)

        # ── Sheet 4: Monthly Trend ──
        monthly_df = df_filtered.groupby(['year','month'])['sales'].sum().reset_index()
        monthly_df.columns = ['Year','Month','Total Sales']
        monthly_df.to_excel(writer, sheet_name='Monthly Trend', index=False)
        ws4 = writer.sheets['Monthly Trend']
        for col_num, val in enumerate(monthly_df.columns):
            ws4.write(0, col_num, val, header_fmt)

        # ── Sheet 5: Region Analysis ──
        reg_df = df_filtered.groupby('region').agg(
            Total_Sales=('sales','sum'), Orders=('sales','count'), Avg_Sale=('sales','mean')
        ).reset_index()
        reg_df.to_excel(writer, sheet_name='By Region', index=False)
        ws5 = writer.sheets['By Region']
        for col_num, val in enumerate(reg_df.columns):
            ws5.write(0, col_num, val, header_fmt)

    return output.getvalue()


def generate_pdf_report(df_filtered):
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch, cm
        from reportlab.lib import colors
        from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                        Table, TableStyle, HRFlowable)
        from reportlab.lib.enums import TA_CENTER, TA_LEFT

        buffer = io.BytesIO()
        doc    = SimpleDocTemplate(buffer, pagesize=A4,
                                   topMargin=1.5*cm, bottomMargin=1.5*cm,
                                   leftMargin=2*cm, rightMargin=2*cm)

        BLUE  = colors.HexColor('#0a2540')
        LBLUE = colors.HexColor('#1a56db')
        LLBLUE= colors.HexColor('#dbeafe')
        GRAY  = colors.HexColor('#6b7280')
        WHITE = colors.white

        styles = getSampleStyleSheet()
        title_style   = ParagraphStyle('Title',  fontSize=22, textColor=WHITE,  alignment=TA_CENTER, fontName='Helvetica-Bold', spaceAfter=4)
        sub_style     = ParagraphStyle('Sub',    fontSize=10, textColor=LLBLUE, alignment=TA_CENTER, fontName='Helvetica', spaceAfter=2)
        heading_style = ParagraphStyle('Heading',fontSize=13, textColor=BLUE,   fontName='Helvetica-Bold', spaceBefore=14, spaceAfter=6)
        normal_style  = ParagraphStyle('Normal', fontSize=9,  textColor=GRAY,   fontName='Helvetica', spaceAfter=4)

        story = []

        # Title block
        title_table = Table([[
            Paragraph("📊 Sales Intelligence Report", title_style),
            Paragraph(f"Generated: {datetime.now().strftime('%d %b %Y, %H:%M')}", sub_style)
        ]], colWidths=[13*cm, 4*cm])
        title_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), BLUE),
            ('ROWPADDING', (0,0), (-1,-1), 14),
            ('ROUNDEDCORNERS', [8]),
        ]))
        story.append(title_table)
        story.append(Spacer(1, 0.4*cm))

        # KPI table
        story.append(Paragraph("Executive Summary", heading_style))
        story.append(HRFlowable(width="100%", thickness=1, color=LBLUE, spaceAfter=8))

        kpi_data = [['Metric', 'Value', 'Metric', 'Value'],
            ['Total Revenue',    f"${df_filtered['sales'].sum():,.0f}",
             'Total Orders',     f"{len(df_filtered):,}"],
            ['Avg Order Value',  f"${df_filtered['sales'].mean():,.2f}",
             'Max Order',        f"${df_filtered['sales'].max():,.2f}"],
            ['Top Category',     df_filtered.groupby('category')['sales'].sum().idxmax(),
             'Top Region',       df_filtered.groupby('region')['sales'].sum().idxmax()],
            ['Model R²',         str(metadata['model_metrics']['R2']),
             'Model MAE',        f"${metadata['model_metrics']['MAE']:,.0f}"],
        ]
        kpi_table = Table(kpi_data, colWidths=[4.5*cm, 4*cm, 4.5*cm, 4*cm])
        kpi_table.setStyle(TableStyle([
            ('BACKGROUND',  (0,0), (-1,0), BLUE),
            ('TEXTCOLOR',   (0,0), (-1,0), WHITE),
            ('FONTNAME',    (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE',    (0,0), (-1,-1), 9),
            ('BACKGROUND',  (0,1), (0,-1), LLBLUE),
            ('BACKGROUND',  (2,1), (2,-1), LLBLUE),
            ('FONTNAME',    (0,1), (0,-1), 'Helvetica-Bold'),
            ('FONTNAME',    (2,1), (2,-1), 'Helvetica-Bold'),
            ('ALIGN',       (0,0), (-1,-1), 'CENTER'),
            ('VALIGN',      (0,0), (-1,-1), 'MIDDLE'),
            ('GRID',        (0,0), (-1,-1), 0.5, colors.HexColor('#e5e7eb')),
            ('ROWPADDING',  (0,0), (-1,-1), 7),
        ]))
        story.append(kpi_table)

        # Category breakdown
        story.append(Paragraph("Sales by Category", heading_style))
        story.append(HRFlowable(width="100%", thickness=1, color=LBLUE, spaceAfter=8))
        cat_data = [['Category', 'Total Sales', 'Orders', 'Avg Sale', 'Share %']]
        total    = df_filtered['sales'].sum()
        for cat, grp in df_filtered.groupby('category'):
            cat_data.append([cat,
                f"${grp['sales'].sum():,.0f}",
                f"{len(grp):,}",
                f"${grp['sales'].mean():,.2f}",
                f"{grp['sales'].sum()/total*100:.1f}%"])
        cat_table = Table(cat_data, colWidths=[4.5*cm, 3.5*cm, 2.5*cm, 3.5*cm, 3*cm])
        cat_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), BLUE),
            ('TEXTCOLOR',  (0,0), (-1,0), WHITE),
            ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE',   (0,0), (-1,-1), 9),
            ('ALIGN',      (1,0), (-1,-1), 'CENTER'),
            ('GRID',       (0,0), (-1,-1), 0.5, colors.HexColor('#e5e7eb')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LLBLUE]),
            ('ROWPADDING', (0,0), (-1,-1), 7),
        ]))
        story.append(cat_table)

        # Region breakdown
        story.append(Paragraph("Sales by Region", heading_style))
        story.append(HRFlowable(width="100%", thickness=1, color=LBLUE, spaceAfter=8))
        reg_data = [['Region', 'Total Sales', 'Orders', 'Avg Sale']]
        for reg, grp in df_filtered.groupby('region'):
            reg_data.append([reg,
                f"${grp['sales'].sum():,.0f}",
                f"{len(grp):,}",
                f"${grp['sales'].mean():,.2f}"])
        reg_table = Table(reg_data, colWidths=[4.5*cm, 4*cm, 3.5*cm, 5*cm])
        reg_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), BLUE),
            ('TEXTCOLOR',  (0,0), (-1,0), WHITE),
            ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE',   (0,0), (-1,-1), 9),
            ('ALIGN',      (1,0), (-1,-1), 'CENTER'),
            ('GRID',       (0,0), (-1,-1), 0.5, colors.HexColor('#e5e7eb')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LLBLUE]),
            ('ROWPADDING', (0,0), (-1,-1), 7),
        ]))
        story.append(reg_table)

        # Top sub-categories
        story.append(Paragraph("Top 10 Sub-Categories", heading_style))
        story.append(HRFlowable(width="100%", thickness=1, color=LBLUE, spaceAfter=8))
        top10 = df_filtered.groupby('sub_category')['sales'].sum().sort_values(ascending=False).head(10)
        sub_data = [['Rank', 'Sub-Category', 'Total Sales']]
        for i,(sc,sv) in enumerate(top10.items(), 1):
            sub_data.append([str(i), sc, f"${sv:,.0f}"])
        sub_table = Table(sub_data, colWidths=[2*cm, 9*cm, 6*cm])
        sub_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), BLUE),
            ('TEXTCOLOR',  (0,0), (-1,0), WHITE),
            ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTSIZE',   (0,0), (-1,-1), 9),
            ('ALIGN',      (0,0), (0,-1), 'CENTER'),
            ('ALIGN',      (2,0), (2,-1), 'CENTER'),
            ('GRID',       (0,0), (-1,-1), 0.5, colors.HexColor('#e5e7eb')),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LLBLUE]),
            ('ROWPADDING', (0,0), (-1,-1), 7),
        ]))
        story.append(sub_table)

        story.append(Spacer(1, 0.5*cm))
        story.append(Paragraph(
            "This report was auto-generated by Business Sales Prediction Dashboard · Powered by XGBoost AI",
            ParagraphStyle('Footer', fontSize=8, textColor=GRAY, alignment=TA_CENTER)
        ))

        doc.build(story)
        return buffer.getvalue()

    except ImportError:
        return None


# ─── Sidebar ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 Sales Intelligence")
    st.caption("Blue Corporate Edition")
    st.divider()

    st.markdown("### 🔍 Filters")
    sel_years   = st.multiselect("Year",     sorted(df['year'].unique()),     default=sorted(df['year'].unique()))
    sel_regions = st.multiselect("Region",   sorted(df['region'].unique()),   default=sorted(df['region'].unique()))
    sel_cats    = st.multiselect("Category", sorted(df['category'].unique()), default=sorted(df['category'].unique()))

    st.divider()
    st.markdown("### 🤖 AI Chatbot Key")
    api_key = st.text_input("Anthropic API Key", type="password",
                             placeholder="sk-ant-...",
                             help="Get your key at console.anthropic.com")
    if api_key:
        st.session_state['api_key'] = api_key
        st.success("✅ Key saved")

    st.divider()
    st.markdown("### 📈 Model Performance")
    m = metadata['model_metrics']
    st.metric("R² Score", m['R2'])
    st.metric("MAE",  f"${m['MAE']:,.0f}")
    st.metric("RMSE", f"${m['RMSE']:,.0f}")

# ─── Filter ──────────────────────────────────────────────────────────────────
filtered = df[
    df['year'].isin(sel_years) &
    df['region'].isin(sel_regions) &
    df['category'].isin(sel_cats)
]

# ─── Header ──────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="corp-header">
    <div>
        <h1>📊 Business Sales Prediction Dashboard</h1>
        <p>Analysing <strong>{len(filtered):,}</strong> orders &nbsp;·&nbsp;
           XGBoost ML Model &nbsp;·&nbsp;
           {filtered['order_date'].min().strftime('%b %Y')} – {filtered['order_date'].max().strftime('%b %Y')}
        </p>
    </div>
</div>
""", unsafe_allow_html=True)

# ─── KPI Row ─────────────────────────────────────────────────────────────────
k1,k2,k3,k4,k5 = st.columns(5)
total_rev  = filtered['sales'].sum()
avg_order  = filtered['sales'].mean()
top_cat    = filtered.groupby('category')['sales'].sum().idxmax()
top_region = filtered.groupby('region')['sales'].sum().idxmax()
best_month_num = filtered.groupby('month')['sales'].sum().idxmax()
month_names    = {1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'May',6:'Jun',7:'Jul',8:'Aug',9:'Sep',10:'Oct',11:'Nov',12:'Dec'}

for col, val, lbl, dlta in [
    (k1, f"${total_rev/1e6:.2f}M", "Total Revenue",    f"{len(filtered):,} orders"),
    (k2, f"${avg_order:,.0f}",     "Avg Order Value",  "per transaction"),
    (k3, top_cat,                  "Top Category",     "by revenue"),
    (k4, top_region,               "Top Region",       "by revenue"),
    (k5, month_names[best_month_num], "Best Month",    "highest sales"),
]:
    col.markdown(f"""
    <div class="kpi-card">
        <div class="val">{val}</div>
        <div class="lbl">{lbl}</div>
        <div class="dlta">{dlta}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─── Tabs ────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Analytics", "🔮 Predict", "🤖 AI Chatbot", "📥 Reports", "📋 Data"
])

# ══════════ TAB 1: ANALYTICS ════════════════════════════════════════════════
with tab1:
    st.markdown('<div class="section-title">Revenue Trends</div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)

    with c1:
        monthly = filtered.groupby(['year','month'])['sales'].sum().reset_index()
        monthly['period'] = monthly['year'].astype(str)+'-'+monthly['month'].astype(str).str.zfill(2)
        fig = px.area(monthly, x='period', y='sales', title='Monthly Revenue Trend',
                      color_discrete_sequence=['#1a56db'])
        fig.update_traces(fill='tozeroy', fillcolor='rgba(26,86,219,0.1)')
        fig.update_layout(**CHART_LAYOUT, xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        yearly = filtered.groupby('year')['sales'].sum().reset_index()
        fig = px.bar(yearly, x='year', y='sales', title='Yearly Revenue',
                     color='sales', color_continuous_scale=['#93c5fd','#0a2540'])
        fig.update_layout(**CHART_LAYOUT, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-title">Category & Region Breakdown</div>', unsafe_allow_html=True)
    c3, c4 = st.columns(2)

    with c3:
        cat_s = filtered.groupby('category')['sales'].sum().reset_index()
        fig   = px.pie(cat_s, values='sales', names='category', title='Revenue by Category',
                       color_discrete_sequence=CORP_COLORS, hole=0.4)
        fig.update_layout(**CHART_LAYOUT)
        st.plotly_chart(fig, use_container_width=True)

    with c4:
        reg_s = filtered.groupby('region')['sales'].sum().sort_values().reset_index()
        fig   = px.bar(reg_s, x='sales', y='region', orientation='h',
                       title='Revenue by Region', color='sales',
                       color_continuous_scale=['#93c5fd','#0a2540'])
        fig.update_layout(**CHART_LAYOUT, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="section-title">Deep Dive</div>', unsafe_allow_html=True)
    c5, c6 = st.columns(2)

    with c5:
        top10 = filtered.groupby('sub_category')['sales'].sum().sort_values(ascending=False).head(10).reset_index()
        fig   = px.bar(top10, x='sub_category', y='sales', title='Top 10 Sub-Categories',
                       color='sales', color_continuous_scale=['#93c5fd','#0a2540'])
        fig.update_layout(**CHART_LAYOUT, xaxis_tickangle=-40, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with c6:
        seg_cat = filtered.groupby(['segment','category'])['sales'].sum().reset_index()
        fig     = px.bar(seg_cat, x='category', y='sales', color='segment',
                         barmode='group', title='Segment × Category',
                         color_discrete_sequence=CORP_COLORS)
        fig.update_layout(**CHART_LAYOUT)
        st.plotly_chart(fig, use_container_width=True)

    # Heatmap
    pivot = filtered.pivot_table(values='sales', index='region', columns='category', aggfunc='sum')
    fig   = px.imshow(pivot, text_auto=',.0f', title='Sales Heatmap: Region × Category',
                      color_continuous_scale=['#dbeafe','#0a2540'], aspect='auto')
    fig.update_layout(**CHART_LAYOUT)
    st.plotly_chart(fig, use_container_width=True)

# ══════════ TAB 2: PREDICT ═══════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="section-title">🔮 AI Sales Predictor</div>', unsafe_allow_html=True)
    st.info("Fill in the order details and click **Predict** to get an AI-powered estimate.")

    p1, p2 = st.columns(2)

    with p1:
        st.markdown("**📅 Date & Logistics**")
        pred_year     = st.slider("Year", 2020, 2027, 2024)
        pred_month    = st.selectbox("Month", list(range(1,13)),
                          format_func=lambda x:['Jan','Feb','Mar','Apr','May','Jun',
                                                'Jul','Aug','Sep','Oct','Nov','Dec'][x-1])
        pred_day      = st.slider("Day", 1, 28, 15)
        pred_dow      = st.selectbox("Day of Week", ['Mon','Tue','Wed','Thu','Fri','Sat','Sun'])
        pred_shipdays = st.slider("Expected Ship Days", 0, 7, 3)
        dow_map       = {'Mon':0,'Tue':1,'Wed':2,'Thu':3,'Fri':4,'Sat':5,'Sun':6}
        pred_quarter  = (pred_month-1)//3+1
        pred_weekend  = 1 if dow_map[pred_dow] >= 5 else 0

    with p2:
        st.markdown("**🛒 Product & Location**")
        pred_cat  = st.selectbox("Category",     metadata['categories'])
        pred_sub  = st.selectbox("Sub-Category", metadata['sub_categories'])
        pred_reg  = st.selectbox("Region",        metadata['regions'])
        pred_seg  = st.selectbox("Segment",       metadata['segments'])

        st.markdown("**📊 Benchmark**")
        cat_avg = df[df['category']==pred_cat]['sales'].mean()
        reg_avg = df[df['region']==pred_reg]['sales'].mean()
        b1,b2 = st.columns(2)
        b1.metric(f"{pred_cat} Avg",  f"${cat_avg:,.0f}")
        b2.metric(f"{pred_reg} Avg",  f"${reg_avg:,.0f}")

    if st.button("🚀 Predict Sales Now", type="primary", use_container_width=True):
        input_data = {
            'year':pred_year,'month':pred_month,'day':pred_day,
            'day_of_week':dow_map[pred_dow],'quarter':pred_quarter,
            'is_weekend':pred_weekend,'ship_days':pred_shipdays,
            'category':pred_cat,'sub_category':pred_sub,
            'region':pred_reg,'segment':pred_seg
        }
        input_df  = pd.DataFrame([input_data])
        input_enc = pd.get_dummies(input_df, columns=['category','sub_category','region','segment'])
        input_enc = input_enc.reindex(columns=feature_columns, fill_value=0)
        prediction = float(np.expm1(model.predict(input_enc)[0]))
        low, high  = prediction*0.85, prediction*1.15
        diff_pct   = (prediction - cat_avg)/cat_avg*100

        st.markdown(f"""
        <div class="predict-result">
            <div class="label">AI Predicted Sales</div>
            <div class="amount">${prediction:,.2f}</div>
            <div class="range">
                📉 Low: ${low:,.2f} &nbsp;·&nbsp; 📈 High: ${high:,.2f}<br>
                {'📈' if diff_pct>0 else '📉'} {abs(diff_pct):.1f}% {'above' if diff_pct>0 else 'below'} {pred_cat} average
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Gauge
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=prediction,
            delta={'reference':cat_avg,'valueformat':',.0f'},
            title={'text':f"vs {pred_cat} Avg (${cat_avg:,.0f})"},
            gauge={
                'axis':{'range':[0, max(prediction*1.5, cat_avg*2)]},
                'bar':{'color':'#1a56db'},
                'steps':[
                    {'range':[0, cat_avg*0.75],   'color':'#f0f4fa'},
                    {'range':[cat_avg*0.75, cat_avg*1.25], 'color':'#dbeafe'}
                ],
                'threshold':{'line':{'color':'#0a2540','width':3},'thickness':0.75,'value':cat_avg}
            }
        ))
        fig.update_layout(paper_bgcolor='white', font_color='#374151', height=280)
        st.plotly_chart(fig, use_container_width=True)

# ══════════ TAB 3: AI CHATBOT ════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="section-title">🤖 Ask AI About Your Sales Data</div>', unsafe_allow_html=True)

    if not st.session_state.get('api_key'):
        st.warning("⚠️ Please enter your **Anthropic API Key** in the sidebar to use the AI Chatbot.")
        st.markdown("""
        **How to get your API key:**
        1. Go to [console.anthropic.com](https://console.anthropic.com)
        2. Sign up / Log in
        3. Go to **API Keys** → **Create Key**
        4. Paste it in the sidebar
        """)
    else:
        # Init chat history
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []

        # Suggested questions
        st.markdown("**💡 Try asking:**")
        suggestions = [
            "What is the best performing category?",
            "Which region has the lowest sales?",
            "What are the top 3 sub-categories?",
            "How does Q4 compare to Q1?"
        ]
        s_cols = st.columns(4)
        for i, (col, suggestion) in enumerate(zip(s_cols, suggestions)):
            if col.button(suggestion, key=f"sug_{i}"):
                st.session_state.chat_history.append({"role":"user","content":suggestion})
                with st.spinner("Thinking..."):
                    reply = chat_with_ai(st.session_state.chat_history, filtered)
                st.session_state.chat_history.append({"role":"assistant","content":reply})

        st.divider()

        # Chat display
        chat_container = st.container()
        with chat_container:
            if not st.session_state.chat_history:
                st.markdown("""
                <div class="chat-ai">
                    👋 <strong>Hello!</strong> I'm your Sales AI Analyst.<br>
                    I can answer questions about your sales data — trends, top performers,
                    regional comparisons, and more. What would you like to know?
                </div>""", unsafe_allow_html=True)
            else:
                for msg in st.session_state.chat_history:
                    if msg['role'] == 'user':
                        st.markdown(f'<div class="chat-user">🧑 {msg["content"]}</div>',
                                    unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="chat-ai">🤖 {msg["content"]}</div>',
                                    unsafe_allow_html=True)

        # Input
        st.divider()
        user_input = st.chat_input("Ask about your sales data...")
        if user_input:
            st.session_state.chat_history.append({"role":"user","content":user_input})
            with st.spinner("Analysing data..."):
                reply = chat_with_ai(st.session_state.chat_history, filtered)
            st.session_state.chat_history.append({"role":"assistant","content":reply})
            st.rerun()

        if st.session_state.get('chat_history'):
            if st.button("🗑️ Clear Chat"):
                st.session_state.chat_history = []
                st.rerun()

# ══════════ TAB 4: REPORTS ═══════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="section-title">📥 Download Reports</div>', unsafe_allow_html=True)
    st.info(f"Reports will be based on your current filters — **{len(filtered):,} orders**, "
            f"Total Revenue: **${filtered['sales'].sum():,.0f}**")

    r1, r2 = st.columns(2)

    with r1:
        st.markdown("""
        <div class="kpi-card">
            <div class="val">📊</div>
            <div class="lbl">Excel Report</div>
            <div class="dlta">5 sheets · Full breakdown</div>
        </div>""", unsafe_allow_html=True)
        st.markdown("""
        **Includes:**
        - Executive Summary KPIs
        - Raw filtered data
        - Sales by Category
        - Monthly Trend
        - Sales by Region
        """)
        if st.button("⬇️ Download Excel Report", use_container_width=True):
            with st.spinner("Generating Excel report..."):
                excel_data = generate_excel_report(filtered)
            st.download_button(
                label="📊 Click to Save Excel",
                data=excel_data,
                file_name=f"sales_report_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

    with r2:
        st.markdown("""
        <div class="kpi-card">
            <div class="val">📄</div>
            <div class="lbl">PDF Report</div>
            <div class="dlta">Professional · Print-ready</div>
        </div>""", unsafe_allow_html=True)
        st.markdown("""
        **Includes:**
        - Executive Summary
        - KPI Dashboard
        - Category Analysis
        - Regional Breakdown
        - Top Sub-Categories
        """)
        if st.button("⬇️ Download PDF Report", use_container_width=True):
            with st.spinner("Generating PDF report..."):
                pdf_data = generate_pdf_report(filtered)
            if pdf_data:
                st.download_button(
                    label="📄 Click to Save PDF",
                    data=pdf_data,
                    file_name=f"sales_report_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            else:
                st.error("PDF generation failed. Run: pip install reportlab")

    st.divider()
    st.markdown("### 📋 Quick CSV Export")
    cols_show = ['order_date','category','sub_category','region','segment','product_name','sales']
    csv = filtered[cols_show].to_csv(index=False).encode()
    st.download_button("⬇️ Download Filtered CSV",
                       csv, f"sales_filtered_{datetime.now().strftime('%Y%m%d')}.csv",
                       "text/csv", use_container_width=True)

# ══════════ TAB 5: DATA ══════════════════════════════════════════════════════
with tab5:
    st.markdown('<div class="section-title">📋 Data Explorer</div>', unsafe_allow_html=True)

    dc1, dc2, dc3 = st.columns([3,1,1])
    with dc1:
        search = st.text_input("🔍 Search product name", "")
    with dc2:
        sort_col = st.selectbox("Sort by", ['sales','order_date','category','region'])
    with dc3:
        sort_asc = st.selectbox("Order", ['Descending','Ascending']) == 'Ascending'

    display_df = filtered.copy()
    if search:
        display_df = display_df[display_df['product_name'].str.contains(search, case=False, na=False)]
    display_df = display_df.sort_values(sort_col, ascending=sort_asc)

    cols_show = ['order_date','category','sub_category','region','segment','product_name','sales','ship_days']
    st.dataframe(display_df[cols_show].head(500).reset_index(drop=True),
                 use_container_width=True, height=460)
    st.caption(f"Showing top 500 of {len(display_df):,} rows matching filters")

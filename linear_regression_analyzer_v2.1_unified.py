"""
Advanced Regression and Data Exclusion Analysis Application
============================================================
A comprehensive tool for mechanical alignment analysis and statistical evaluation

Author: Thanapong Phimsen
Position: Accelerator Physicist
Section: Accelerator Development Section
Division: SPS-II Technology Development Division
Organization: Synchrotron Light Research Institute (SLRI), Thailand

Date: December 2025
Version: 2.1 (Unified Single-Page Interface)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from scipy import stats
import io

# Page configuration
st.set_page_config(
    page_title="Advanced Regression Analyzer V2.1",
    page_icon="📊",
    layout="wide"
)

# Custom CSS for better formatting
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #555;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stat-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .equation {
        font-size: 1.3rem;
        font-weight: 600;
        color: #2c3e50;
        text-align: center;
        padding: 1rem;
        background-color: #e8f4f8;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .highlight-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 0.3rem;
    }
    .section-divider {
        border-top: 3px solid #3498db;
        margin: 2rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# --- Initialize Session State ---
if 'data_points_full' not in st.session_state:
    np.random.seed(42)
    x_vals = np.sort(np.random.uniform(0, 100, 5))
    y_vals = 2.5 * x_vals + 10 + np.random.normal(0, 5, 5)
    st.session_state.data_points_full = pd.DataFrame({
        'Longitudinal Position (X)': x_vals.round(2),
        'Value (Y)': y_vals.round(2),
        'Include in Fit': [True] * 5
    })

if 'regression_results' not in st.session_state:
    st.session_state.regression_results = None

if 'prediction_results' not in st.session_state:
    st.session_state.prediction_results = pd.DataFrame()

if 'last_editor_hash' not in st.session_state:
    st.session_state.last_editor_hash = None

# Application Header
st.markdown('<p class="main-header">📊 Advanced Linear Regression Analyzer V2.1</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Unified Interface: Edit Data, Exclude Outliers & Analyze - All in One Place</p>', unsafe_allow_html=True)

st.markdown("---")

# Sidebar for customization
with st.sidebar:
    st.header("⚙️ Configuration")
    
    position_unit = st.text_input(
        "Longitudinal Position Unit",
        value="mm",
        help="Define the unit for the X-axis (e.g., mm, m, µm)"
    )
    
    value_name = st.text_input(
        "Value Name (Y-axis)",
        value="Measured Value",
        help="Define the name/description for the Y-axis measurement"
    )
    
    st.markdown("---")
    st.markdown("### 📋 Application Info")
    st.info("""
    **V2.1 Unified Interface:**
    - All features on one page
    - Edit data → See results side-by-side
    - No tab switching required
    - Click "Calculate Regression" to update results
    """)
    
    st.markdown("---")
    st.markdown("### 💡 Quick Guide")
    st.markdown("""
    **Workflow:**
    1. Uncheck 'Include' to exclude
    2. Click "💾 Save Changes"
    3. Click "🔬 Calculate"
    4. Check R² on right →
    
    **Tip:** Make all edits before saving!
    """)
    
    st.markdown("---")
    st.markdown("### 👨‍🔬 Developer")
    st.markdown("""
    **Thanapong Phimsen**  
    Accelerator Physicist
    
    Accelerator Development Section  
    SPS-II Technology Development Division  
    **SLRI**, Thailand
    """)

# ============================================================================
# MAIN UNIFIED INTERFACE
# ============================================================================

st.header("📥 Step 1: Load or Generate Data")

# Data Input Methods - Collapsible sections
with st.expander("📋 **Option A: Paste Data from Excel or Text**", expanded=False):
    st.markdown("""
    **Instructions:** Paste X, Y data below. Supported delimiters: comma, tab, or space.
    
    **Example format:**
    ```
    10.5, 25.3
    20.8, 52.1
    30.2, 75.8
    ```
    """)
    
    text_data = st.text_area(
        "Paste data here:",
        height=150,
        placeholder="10.5, 25.3\n20.8, 52.1\n30.2, 75.8\n...",
        help="Paste data with X and Y values separated by comma, tab, or space"
    )
    
    if st.button("📤 Load Data from Text", type="primary"):
        try:
            lines = text_data.strip().split('\n')
            data_list = []
            parse_errors = []
            
            for line_num, line in enumerate(lines, 1):
                line = line.strip()
                if not line:
                    continue
                
                try:
                    if ',' in line:
                        parts = [p.strip() for p in line.split(',') if p.strip()]
                    elif '\t' in line:
                        parts = [p.strip() for p in line.split('\t') if p.strip()]
                    else:
                        parts = line.split()
                    
                    if len(parts) >= 2:
                        x_val = float(parts[0])
                        y_val = float(parts[1])
                        data_list.append([x_val, y_val, True])
                    else:
                        parse_errors.append(f"Line {line_num}: Insufficient values")
                        
                except ValueError:
                    parse_errors.append(f"Line {line_num}: Invalid numeric format")
                except Exception as e:
                    parse_errors.append(f"Line {line_num}: {str(e)}")
            
            if data_list:
                new_df = pd.DataFrame(
                    data_list,
                    columns=['Longitudinal Position (X)', 'Value (Y)', 'Include in Fit']
                )
                st.session_state.data_points_full = new_df
                st.session_state.regression_results = None
                
                success_msg = f"✅ Successfully loaded {len(data_list)} data points!"
                if parse_errors:
                    success_msg += f" (Skipped {len(parse_errors)} problematic lines)"
                st.success(success_msg)
                
                if parse_errors:
                    with st.expander(f"⚠️ View {len(parse_errors)} parsing warnings"):
                        for error in parse_errors[:10]:
                            st.warning(error)
                        if len(parse_errors) > 10:
                            st.info(f"... and {len(parse_errors) - 10} more warnings")
                st.rerun()
            else:
                st.error("❌ No valid data found. Please check your format.")
                
        except Exception as e:
            st.error(f"❌ Unexpected error parsing data: {str(e)}")

with st.expander("📁 **Option B: Upload File (CSV, TXT, or Excel)**", expanded=False):
    st.markdown("""
    **Instructions:** Upload a file with X in column 1, Y in column 2.
    
    **Supported formats:** CSV, TXT, Excel (.xlsx, .xls)
    """)
    
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['csv', 'txt', 'xlsx', 'xls'],
        help="Upload CSV, TXT, or Excel file with two columns"
    )
    
    if uploaded_file is not None:
        try:
            file_extension = uploaded_file.name.split('.')[-1].lower()
            
            # Handle Excel files (.xlsx, .xls)
            if file_extension in ['xlsx', 'xls']:
                try:
                    # Try reading with pandas (uses openpyxl for .xlsx, xlrd for .xls)
                    df_upload = pd.read_excel(
                        uploaded_file,
                        header=None,
                        names=['Longitudinal Position (X)', 'Value (Y)']
                    )
                    
                    # Clean data
                    df_upload = df_upload.apply(pd.to_numeric, errors='coerce').dropna()
                    df_upload['Include in Fit'] = True
                    
                    if len(df_upload) > 0:
                        st.success(f"✅ Excel file uploaded successfully! Found {len(df_upload)} data points.")
                        st.info("📍 Reading from first sheet, first two columns")
                        st.dataframe(df_upload[['Longitudinal Position (X)', 'Value (Y)']].head(5), use_container_width=True)
                        
                        if st.button("📤 Load Data from Excel", type="primary"):
                            st.session_state.data_points_full = df_upload.copy()
                            st.session_state.regression_results = None
                            st.success("✅ Data loaded!")
                            st.rerun()
                    else:
                        st.error("❌ No valid numeric data found in Excel file.")
                        
                except ImportError as ie:
                    st.error("❌ Excel support not installed. Please install: pip install openpyxl xlrd --break-system-packages")
                    st.info("💡 Alternative: Save your Excel file as CSV and upload it.")
                except Exception as e:
                    st.error(f"❌ Error reading Excel file: {str(e)}")
                    st.info("💡 Tips: Ensure data is in first sheet, first two columns, with no merged cells.")
            
            # Handle CSV/TXT files
            else:
                content = uploaded_file.getvalue().decode('utf-8')
                lines = content.strip().split('\n')
                
                # Delimiter detection
                sample_lines = lines[:min(5, len(lines))]
                delimiter_scores = {',': 0, '\t': 0, 'whitespace': 0}
                
                for sample_line in sample_lines:
                    if sample_line.strip():
                        if ',' in sample_line:
                            delimiter_scores[','] += sample_line.count(',')
                        if '\t' in sample_line:
                            delimiter_scores['\t'] += sample_line.count('\t')
                        if '  ' in sample_line or (not ',' in sample_line and not '\t' in sample_line):
                            delimiter_scores['whitespace'] += 1
                
                if delimiter_scores[','] > 0:
                    delimiter = ','
                    delimiter_name = "comma"
                elif delimiter_scores['\t'] > 0:
                    delimiter = '\t'
                    delimiter_name = "tab"
                else:
                    delimiter = r'\s+'
                    delimiter_name = "whitespace"
                
                st.info(f"📍 Detected delimiter: **{delimiter_name}**")
                
                df_upload = pd.read_csv(
                    io.StringIO(content),
                    delimiter=delimiter,
                    header=None,
                    names=['Longitudinal Position (X)', 'Value (Y)'],
                    engine='python'
                )
                
                df_upload = df_upload.apply(pd.to_numeric, errors='coerce').dropna()
                df_upload['Include in Fit'] = True
                
                if len(df_upload) > 0:
                    st.success(f"✅ File uploaded successfully! Found {len(df_upload)} data points.")
                    st.dataframe(df_upload[['Longitudinal Position (X)', 'Value (Y)']].head(5), use_container_width=True)
                    
                    if st.button("📤 Load Data from File", type="primary"):
                        st.session_state.data_points_full = df_upload.copy()
                        st.session_state.regression_results = None
                        st.success("✅ Data loaded!")
                        st.rerun()
                else:
                    st.error("❌ No valid numeric data found in file.")
                    
        except UnicodeDecodeError:
            st.error("❌ Error: File encoding not supported. Please use UTF-8 encoded files.")
        except Exception as e:
            st.error(f"❌ Error reading file: {str(e)}")
            st.info("💡 Tip: Ensure your file has two columns (X and Y).")

with st.expander("🎲 **Option C: Generate Random Sample Data**", expanded=False):
    col_gen1, col_gen2 = st.columns([2, 1])
    with col_gen1:
        st.markdown("Generate random data for testing the application.")
    with col_gen2:
        if st.button("🎲 Generate Random Data", use_container_width=True):
            np.random.seed(None)
            x_vals = np.sort(np.random.uniform(0, 100, 5))
            y_vals = 2.5 * x_vals + 10 + np.random.normal(0, 5, 5)
            st.session_state.data_points_full = pd.DataFrame({
                'Longitudinal Position (X)': x_vals.round(2),
                'Value (Y)': y_vals.round(2),
                'Include in Fit': [True] * 5
            })
            st.session_state.regression_results = None
            st.session_state.prediction_results = pd.DataFrame()
            st.rerun()

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# ============================================================================
# MAIN WORKING AREA - Data Editor and Analysis Side by Side
# ============================================================================

st.header("📊 Step 2: Review Data & Toggle Point Inclusion")

# Get current dataset
df_current = st.session_state.data_points_full

if len(df_current) == 0:
    st.warning("⚠️ **No Data Loaded.** Please use one of the options above to load data.")
    st.stop()

# Status metrics - Shows SAVED state from session state
included_count = df_current['Include in Fit'].sum()
excluded_count = len(df_current) - included_count

col_status1, col_status2, col_status3, col_status4 = st.columns(4)
with col_status1:
    st.metric("📊 Total Points (Saved)", len(df_current))
with col_status2:
    st.metric("✅ Included (Saved)", included_count)
with col_status3:
    st.metric("❌ Excluded (Saved)", excluded_count)
with col_status4:
    if included_count >= 2:
        st.metric("Status", "Ready", delta="✓", delta_color="normal")
    else:
        st.metric("Status", "Need ≥2", delta="✗", delta_color="inverse")

st.markdown("---")

# Two-column layout: Data Editor | Graph & Results
col_editor, col_graph = st.columns([1, 1])

# ============================================================================
# LEFT COLUMN: Data Editor with Save & Calculate
# ============================================================================
with col_editor:
    st.markdown("### ✏️ Data Editor & Controls")
    
    # Column configuration
    column_config = {
        "Include in Fit": st.column_config.CheckboxColumn(
            "Include",
            default=True,
            help="Uncheck to exclude this point from regression",
            width="small"
        ),
        'Longitudinal Position (X)': st.column_config.NumberColumn(
            f"Position ({position_unit})",
            format="%.4f",
            width="medium"
        ),
        'Value (Y)': st.column_config.NumberColumn(
            f"{value_name}",
            format="%.4f",
            width="medium"
        )
    }
    
    # Data editor
    edited_df = st.data_editor(
        st.session_state.data_points_full,
        num_rows="dynamic",
        use_container_width=True,
        column_config=column_config,
        hide_index=True,
        key="unified_data_editor"
    )
    
    # Save and Calculate section with better layout
    st.markdown("---")
    
    # Show current saved state at top
    try:
        saved_df = st.session_state.data_points_full
        saved_included = saved_df['Include in Fit'].sum()
        st.info(f"📊 **Saved state:** {len(saved_df)} points, {saved_included} included")
    except:
        st.info(f"📊 **Saved state:** No data saved yet")
    
    # Save and Calculate buttons side-by-side
    col_save_btn, col_calc_btn = st.columns(2)
    
    with col_save_btn:
        if st.button("💾 Save Changes", type="secondary", use_container_width=True):
            try:
                # Validate and clean data
                edited_df_clean = edited_df.copy()
                
                for col in ['Longitudinal Position (X)', 'Value (Y)']:
                    edited_df_clean[col] = pd.to_numeric(edited_df_clean[col], errors='coerce')
                
                edited_df_clean['Include in Fit'] = edited_df_clean['Include in Fit'].fillna(True).astype(bool)
                edited_df_clean = edited_df_clean.dropna(subset=['Longitudinal Position (X)', 'Value (Y)'])
                
                if len(edited_df_clean) > 0:
                    # Save to session state
                    st.session_state.data_points_full = edited_df_clean
                    included_count = edited_df_clean['Include in Fit'].sum()
                    st.success(f"✅ Saved! {len(edited_df_clean)} points ({included_count} included)")
                    st.rerun()
                else:
                    st.error("❌ No valid data to save")
                    
            except Exception as e:
                st.error(f"❌ Error saving: {str(e)}")
    
    with col_calc_btn:
        # Calculate Regression button
        if included_count < 2:
            st.button("🔬 Calculate Regression", type="primary", use_container_width=True, disabled=True)
            st.caption("⚠️ Need ≥2 included points")
        else:
            if st.button("🔬 Calculate Regression", type="primary", use_container_width=True):
                # Get the current data from session state
                df_current_calc = st.session_state.data_points_full
                df_included_calc = df_current_calc[df_current_calc['Include in Fit']].copy()
                
                if len(df_included_calc) < 2:
                    st.error(f"❌ Only {len(df_included_calc)} point(s) included. Need at least 2.")
                    st.stop()
                
                X = df_included_calc['Longitudinal Position (X)'].values
                Y = df_included_calc['Value (Y)'].values
                
                # Validate X variance
                x_variance = np.var(X)
                if x_variance == 0 or np.allclose(X, X[0]):
                    st.error("❌ All included X values are identical. Need variation in positions.")
                else:
                    # Perform regression
                    slope, intercept, r_value, p_value, std_err_slope = stats.linregress(X, Y)
                    
                    r_squared = r_value ** 2
                    tilt_angle_deg = np.degrees(np.arctan(slope))
                    Y_pred = slope * X + intercept
                    deviations = Y - Y_pred
                    n = len(X)
                    residuals_squared = deviations ** 2
                    std_err_estimate = np.sqrt(np.sum(residuals_squared) / (n - 2)) if n > 2 else 0
                    
                    st.session_state.regression_results = {
                        'slope': slope,
                        'intercept': intercept,
                        'r_squared': r_squared,
                        'std_err_slope': std_err_slope,
                        'std_err_estimate': std_err_estimate,
                        'tilt_angle': tilt_angle_deg,
                        'X': X,
                        'Y': Y,
                        'Y_pred': Y_pred,
                        'deviations': deviations,
                        'n_points': n
                    }
                    
                    st.success(f"✅ Regression calculated using {n} included points!")
                    st.rerun()
    
    # Data tools
    st.markdown("---")
    st.markdown("**Data Tools**")
    col_tool1, col_tool2 = st.columns(2)
    with col_tool1:
        if st.button("🗑️ Clear All", use_container_width=True):
            st.session_state.data_points_full = pd.DataFrame(
                columns=['Longitudinal Position (X)', 'Value (Y)', 'Include in Fit']
            )
            st.session_state.regression_results = None
            st.rerun()
    with col_tool2:
        if st.button("✅ Include All", use_container_width=True):
            st.session_state.data_points_full['Include in Fit'] = True
            st.rerun()

# ============================================================================
# RIGHT COLUMN: Graph & Key Results
# ============================================================================
with col_graph:
    st.markdown("### 📊 Regression Plot & Results")
    
    # Display results if available
    if st.session_state.regression_results is not None:
        results = st.session_state.regression_results
        
        # Key result: Equation and R²
        eq_sign = '+' if results['intercept'] >= 0 else ''
        st.markdown(f"""
        <div style='background-color: #e8f4f8; padding: 1rem; border-radius: 0.5rem; text-align: center; margin-bottom: 1rem;'>
        <div style='font-size: 1.1rem; font-weight: 600; color: #2c3e50; margin-bottom: 0.5rem;'>
        Y = {results['slope']:.6f} × X {eq_sign} {results['intercept']:.6f}
        </div>
        <div style='font-size: 1.5rem; font-weight: 700; color: #2c3e50;'>
        R² = {results['r_squared']:.4f}
        </div>
        <div style='font-size: 0.9rem; color: #555; margin-top: 0.3rem;'>
        Fit Quality • n = {results['n_points']} points
        </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Compact graph in right column
        df_plot = df_current.copy()
        df_plot['Predicted Y'] = results['slope'] * df_plot['Longitudinal Position (X)'] + results['intercept']
        df_plot['Deviation'] = df_plot['Value (Y)'] - df_plot['Predicted Y']
        
        # Create figure
        fig_compact = go.Figure()
        
        # Excluded points
        df_excluded_plot = df_plot[~df_plot['Include in Fit']]
        if not df_excluded_plot.empty:
            fig_compact.add_trace(go.Scatter(
                x=df_excluded_plot['Longitudinal Position (X)'],
                y=df_excluded_plot['Value (Y)'],
                mode='markers',
                name=f'Excluded ({len(df_excluded_plot)})',
                marker=dict(size=8, color='#95a5a6', symbol='x', line=dict(width=2, color='#7f8c8d')),
                hovertemplate=f'<b>Excluded</b><br>X: %{{x:.2f}}<br>Y: %{{y:.2f}}<extra></extra>'
            ))
        
        # Included points
        df_included_plot = df_plot[df_plot['Include in Fit']]
        fig_compact.add_trace(go.Scatter(
            x=df_included_plot['Longitudinal Position (X)'],
            y=df_included_plot['Value (Y)'],
            mode='markers',
            name=f'Included ({len(df_included_plot)})',
            marker=dict(size=8, color='#e74c3c', symbol='circle', line=dict(width=1, color='darkred')),
            hovertemplate=f'<b>Included</b><br>X: %{{x:.2f}}<br>Y: %{{y:.2f}}<extra></extra>'
        ))
        
        # Trendline
        X_line = np.linspace(df_plot['Longitudinal Position (X)'].min(), df_plot['Longitudinal Position (X)'].max(), 100)
        Y_line = results['slope'] * X_line + results['intercept']
        
        fig_compact.add_trace(go.Scatter(
            x=X_line, y=Y_line,
            mode='lines',
            name='Linear Fit',
            line=dict(color='#3498db', width=2),
            hovertemplate=f'Predicted: %{{y:.2f}}<extra></extra>'
        ))
        
        fig_compact.update_layout(
            xaxis_title=f'Position ({position_unit})',
            yaxis_title=f'{value_name}',
            height=400,
            template='plotly_white',
            hovermode='closest',
            showlegend=True,
            legend=dict(orientation="h", yanchor="top", y=-0.15, xanchor="center", x=0.5),
            margin=dict(l=50, r=20, t=20, b=80)
        )
        
        st.plotly_chart(fig_compact, use_container_width=True)
        
        # Detailed statistics in expander
        with st.expander("📈 View Detailed Statistics"):
            col_s1, col_s2 = st.columns(2)
            with col_s1:
                st.metric("Slope (m)", f"{results['slope']:.6f}")
                st.metric("Intercept (c)", f"{results['intercept']:.6f}")
                st.metric("Tilt Angle (θ)", f"{results['tilt_angle']:.4f}°")
            with col_s2:
                st.metric("SE (Slope)", f"{results['std_err_slope']:.6f}")
                st.metric("SE (Estimate)", f"{results['std_err_estimate']:.6f}")
                st.metric("Degrees of Freedom", results['n_points'] - 2)
    
    else:
        # No results yet
        st.info("""
        **No regression calculated yet.**
        
        Steps:
        1. ← Edit data in left panel
        2. ← Click "💾 Save Changes"
        3. ← Click "🔬 Calculate Regression"
        4. Results will appear here!
        """)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# ============================================================================
# OPTIONAL FULL-WIDTH VISUALIZATION
# ============================================================================

if st.session_state.regression_results is not None:
    results = st.session_state.regression_results
    
    # Option to show full-width detailed view
    show_fullwidth = st.checkbox("📊 Show Full-Width Detailed View", value=False)
    
    if show_fullwidth:
        st.header("📉 Full-Width Detailed Visualization")
        
        results = st.session_state.regression_results
        
        # Prepare plot data
        df_plot = df_current.copy()
        df_plot['Predicted Y'] = results['slope'] * df_plot['Longitudinal Position (X)'] + results['intercept']
        df_plot['Deviation'] = df_plot['Value (Y)'] - df_plot['Predicted Y']
        
        # Create figure
        fig = go.Figure()
        
        # Excluded points
        df_excluded_plot = df_plot[~df_plot['Include in Fit']]
        if not df_excluded_plot.empty:
            fig.add_trace(go.Scatter(
                x=df_excluded_plot['Longitudinal Position (X)'],
                y=df_excluded_plot['Value (Y)'],
                mode='markers',
                name=f'Excluded (n={len(df_excluded_plot)})',
                marker=dict(size=10, color='#95a5a6', symbol='x', line=dict(width=2, color='#7f8c8d')),
                hovertemplate=f'<b>Excluded</b><br>X: %{{x:.2f}} {position_unit}<br>Y: %{{y:.2f}}<br>Dev: %{{customdata[0]:.4f}}<extra></extra>',
                customdata=np.stack((df_excluded_plot['Deviation'],), axis=-1)
            ))
        
        # Included points
        df_included_plot = df_plot[df_plot['Include in Fit']]
        fig.add_trace(go.Scatter(
            x=df_included_plot['Longitudinal Position (X)'],
            y=df_included_plot['Value (Y)'],
            mode='markers',
            name=f'Included (n={len(df_included_plot)})',
            marker=dict(size=10, color='#e74c3c', symbol='circle', line=dict(width=1, color='darkred')),
            hovertemplate=f'<b>Included</b><br>X: %{{x:.2f}} {position_unit}<br>Y: %{{y:.2f}}<br>Dev: %{{customdata[0]:.4f}}<extra></extra>',
            customdata=np.stack((df_included_plot['Deviation'],), axis=-1)
        ))
        
        # Trendline
        X_line = np.linspace(df_plot['Longitudinal Position (X)'].min(), df_plot['Longitudinal Position (X)'].max(), 100)
        Y_line = results['slope'] * X_line + results['intercept']
        
        fig.add_trace(go.Scatter(
            x=X_line, y=Y_line,
            mode='lines',
            name=f'Linear Fit (R²={results["r_squared"]:.4f})',
            line=dict(color='#3498db', width=3),
            hovertemplate=f'Predicted: %{{y:.2f}}<extra></extra>'
        ))
        
        fig.update_layout(
            title=f'{value_name} vs Longitudinal Position',
            xaxis_title=f'Longitudinal Position ({position_unit})',
            yaxis_title=f'{value_name}',
            height=600,
            template='plotly_white',
            hovermode='closest'
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Deviation table
        st.markdown("### 📊 Deviation Analysis Table")
        
        deviation_df = df_plot.rename(columns={
            'Longitudinal Position (X)': f'Position ({position_unit})',
            'Value (Y)': f'{value_name} (Measured)',
            'Predicted Y': f'{value_name} (Predicted)',
            'Include in Fit': 'Used in Fit'
        })[[
            'Used in Fit',
            f'Position ({position_unit})',
            f'{value_name} (Measured)',
            f'{value_name} (Predicted)',
            'Deviation'
        ]]
        
        st.dataframe(
            deviation_df.style.format({
                f'Position ({position_unit})': '{:.4f}',
                f'{value_name} (Measured)': '{:.4f}',
                f'{value_name} (Predicted)': '{:.4f}',
                'Deviation': '{:.4f}'
            }),
            use_container_width=True
        )
        
        csv_deviation = deviation_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Deviation Table (CSV)",
            data=csv_deviation,
            file_name="deviation_analysis.csv",
            mime="text/csv"
        )
        
        st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)
    
    # ============================================================================
    # PREDICTION SECTION
    # ============================================================================
    
    st.header("🎯 Step 4: Make Predictions (Optional)")
    
    col_pred1, col_pred2 = st.columns([3, 2])
    
    with col_pred1:
        st.markdown("**📋 Bulk Prediction**")
        prediction_text = st.text_area(
            "Enter positions (one per line):",
            height=120,
            placeholder="10.0\n25.5\n50.0\n...",
            help="One position per line"
        )
        
        if st.button("🔮 Calculate Predictions", type="primary"):
            try:
                lines = prediction_text.strip().split('\n')
                x_new_values = []
                parse_errors_pred = []
                
                for line_num, line in enumerate(lines, 1):
                    line = line.strip()
                    if not line: continue
                    try:
                        x_new_values.append(float(line))
                    except ValueError:
                        parse_errors_pred.append(f"Line {line_num}: '{line}' invalid")
                
                if x_new_values:
                    x_new_array = np.array(x_new_values)
                    y_predicted_array = results['slope'] * x_new_array + results['intercept']
                    
                    st.session_state.prediction_results = pd.DataFrame({
                        f'Position ({position_unit})': x_new_array,
                        f'Predicted {value_name}': y_predicted_array
                    })
                    
                    st.success(f"✅ {len(x_new_values)} predictions calculated!")
                    if parse_errors_pred:
                        st.warning(f"Skipped {len(parse_errors_pred)} invalid lines")
                else:
                    st.error("❌ No valid positions found")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    with col_pred2:
        st.markdown("**⚡ Quick Single**")
        x_single = st.number_input(
            f"Position ({position_unit}):",
            value=float(results['X'].mean()),
            format="%.4f"
        )
        
        if st.button("Calculate", use_container_width=True):
            y_single = results['slope'] * x_single + results['intercept']
            st.session_state.prediction_results = pd.DataFrame({
                f'Position ({position_unit})': [x_single],
                f'Predicted {value_name}': [y_single]
            })
            st.success("✅ Calculated!")
    
    # Display predictions
    if not st.session_state.prediction_results.empty:
        st.markdown("---")
        pred_df = st.session_state.prediction_results
        
        col_table, col_stats = st.columns([2, 1])
        
        with col_table:
            st.dataframe(
                pred_df.style.format({
                    f'Position ({position_unit})': '{:.4f}',
                    f'Predicted {value_name}': '{:.6f}'
                }),
                use_container_width=True,
                height=200
            )
        
        with col_stats:
            if len(pred_df) > 0:
                st.metric("Predictions", len(pred_df))
                st.metric("Min Value", f"{pred_df[f'Predicted {value_name}'].min():.4f}")
                st.metric("Max Value", f"{pred_df[f'Predicted {value_name}'].max():.4f}")
        
        csv_pred = pred_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Predictions (CSV)",
            data=csv_pred,
            file_name="predictions.csv",
            mime="text/csv"
        )

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #7f8c8d; padding: 1rem;'>
    <p><strong>Advanced Linear Regression Analyzer</strong> | Version 2.1 (Unified Interface)</p>
    <p>Developed by: <strong>Thanapong Phimsen</strong>, Accelerator Physicist @ SLRI, Thailand</p>
</div>
""", unsafe_allow_html=True)

# Import libraries
import pandas as pd
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pprint
from datetime import datetime

# ------------------------------
# Configs
# ------------------------------
render_path = "renders/"
data_path = "data/"
temp_path = "temp/"
start_date = "2014-01-01"   # Starting date to sample the BLS data
rate_level = 'L'             # Rate (R) or level (L)
show_figures = False

# Matplotlib params
plt.rcParams.update({
    'font.size': 16,          # Base font size
    'axes.titlesize': 20,     # Title font
    'axes.labelsize': 18,     # X/Y label font
    'xtick.labelsize': 13,    # X-tick font
    'ytick.labelsize': 13,    # Y-tick font
    'legend.fontsize': 14
})

# Declare data sets
bls_datasets = {
    'states': data_path + '/jt.state',
    'series': data_path + '/jt.series',
    'job_openings': data_path + '/jt.data.3.JobOpenings',
    'hires': data_path + '/jt.data.3.Hires',
    'separations': data_path + '/jt.data.4.TotalSeparations',
}

# ------------------------------
# Helper Functions
# ------------------------------

# BLS Series file loader
# Clean up column names and row values.
def load_bls_file(file, data_path=data_path, delimiter='\t'):
    df = pd.read_csv(data_path+file, sep=delimiter)    
    return df

def clean_jt_data(df):
    df.columns = df.columns.str.strip() # Trim columns headings
    df = df.apply( lambda x: x.str.strip() if x.dtype == "object" else x ) # Clean the 'series_id' data
        # Same as doing the below:
        # hires['series_id'] = hires['series_id'].str.strip()
        # hires['period'] = hires['period'].str.strip()
        # hires['value'] = hires['value'].str.strip()
        # hires['footnotes_codes'] = hires['footnotes_codes'].str.strip()
    df = df[df['period'] != 'M13'].copy()  # Remove the yearly totals from levels
    return df

# Explode all series_id for seasonal code, industry, state_code, and rate/level. 
def parse_series_id(df):    
    df['seasonal_code'] = df['series_id'].str[2]  # Seasonal
    df['industry_code'] = df['series_id'].str[3:9]     # Industry
    df['state_code'] = df['series_id'].str[9:11]  # State Code
    df['area_code'] = df['series_id'].str[11:16]  # Area Code
    df['size_class_code'] = df['series_id'].str[16:18]  # Size Class
    df['data_element_code'] = df['series_id'].str[18:20]  # Data Element
    df['rate_level_code'] = df['series_id'].str[-1]     # Rate / Level
    df['datetime'] = pd.to_datetime( df['year'].astype(str) + df['period'].str[-2:], format="%Y%m" )
    return df

def filter_series_df(
    df,
    state_code,
    rate_level_code,
    start_date,
    seasonal_code='S',
    industry_code='000000'
):
    
    return df[
        (df['state_code'] == state_code) &
        (df['seasonal_code'] == seasonal_code) &
        (df['industry_code'] == industry_code) &
        (df['rate_level_code'] == rate_level_code) &
        (df['datetime'] >= pd.Timestamp(start_date) )       
    ]

# ------------------------------
# Main Processing
# ------------------------------

# Load imported BLS data files.
states = load_bls_file( 'jt.state' )
job_openings = parse_series_id( clean_jt_data( load_bls_file( 'jt.data.2.JobOpenings' ) ) )
hires = parse_series_id( clean_jt_data( load_bls_file( 'jt.data.3.Hires' ) ) )
separations = parse_series_id( clean_jt_data( load_bls_file( 'jt.data.4.TotalSeparations' ) ) )
quits = parse_series_id( clean_jt_data( load_bls_file( 'jt.data.5.Quits' ) ) )
layoffs = parse_series_id( clean_jt_data( load_bls_file( 'jt.data.6.LayoffsDischarges' ) ) )
other_separations = parse_series_id( clean_jt_data(  load_bls_file( 'jt.data.7.OtherSeparations' ) ) )

# Plot the hiring data for each state + DC + regions
for index, row in states.iterrows():
    job_openings_df      = filter_series_df(job_openings, row['state_code'], rate_level, pd.Timestamp(start_date) )
    hires_df             = filter_series_df(hires, row['state_code'], rate_level, pd.Timestamp(start_date) )
    separations_df       = filter_series_df(separations, row['state_code'], rate_level, pd.Timestamp(start_date) )
    quits_df             = filter_series_df(quits, row['state_code'], rate_level, pd.Timestamp(start_date) )
    layoffs_df           = filter_series_df(layoffs, row['state_code'], rate_level, pd.Timestamp(start_date) )
    other_separations_df = filter_series_df(other_separations, row['state_code'], rate_level, pd.Timestamp(start_date) )

    # with open(temp_path+'us_total_rate.txt', 'a') as f:
    #     f.write(hires_df.to_string(header=True, index=True))
    
    # Set graph colors
    colors = {
        "job_openings": "tab:green",
        "hires": "tab:blue",
        "separations": "tab:red",
        "quits": "tab:orange",
        "layoffs": "tab:purple",
        "other_separations": "tab:brown"
    }

    # Plot the graphs
    plt.figure(figsize=(20, 12))
    plt.xticks(rotation=45)
    plt.plot(
        job_openings_df['datetime'], 
        job_openings_df['value'], 
        label="Job Openings", 
        color=colors.get('job_openings'))
    plt.plot(
        hires_df['datetime'],
        hires_df['value'],
        label="Hires",
        color=colors.get('hires'),
        linewidth=2.5)
    plt.plot(
        separations_df['datetime'],
        separations_df['value'],
        label="Separations",
        color=colors.get('separations'),
        linewidth=2.5)
    plt.plot(
        quits_df['datetime'],
        quits_df['value'],
        label="Quits",
        color=colors.get('quits'))
    plt.plot(
        layoffs_df['datetime'],
        layoffs_df['value'],
        label="Layoffs & Dishcarges",
        color=colors.get('layoffs'))
    plt.plot(
        other_separations_df['datetime'],
        other_separations_df['value'],
        label="Other Separations",
        color=colors.get('other_separations'))
    plt.title(f"{row['state_text']} {"Rates (%)" if rate_level == "R" else "Levels"}, {datetime.strptime(start_date, "%Y-%m-%d").year} - Present")
    plt.xlabel( "Date" )
    plt.ylabel( f"{"Rate (%)" if rate_level == "R" else "Level (Thousands)"}" )
    plt.legend()
    # plt.tight_layout()
    plt.grid(True)
    plt.gca().xaxis.set_major_locator(mdates.YearLocator())
    plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%Y'))

    if show_figures == True:
        plt.show()
    else:
        plt.savefig( render_path + f"{row['state_text'].lower()}_hires_separations_{"rate" if rate_level == "R" else "level"}.png")

    print(f"Rendering complete for '{row['state_text']}'.")

    # don't render all states yet.
    # if row['state_code'] == '05': # break on CA
    #     break

print('All Done.')
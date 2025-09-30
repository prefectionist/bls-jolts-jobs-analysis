# Import libraries
import pandas as pd
import matplotlib
matplotlib.use('TkAgg')   
import matplotlib.pyplot as plt
import pprint

# Configs
render_path = "renders/"
data_path = "data/"
temp_path = "temp/"

# Declare data sets
bls_datasets = {
    'states': data_path + '/jt.state',
    'series': data_path + '/jt.series',
    'hires': data_path + '/jt.data.3.Hires',
    'separations': data_path + '/jt.data.4.TotalSeparations',
}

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
# Add 'datetime' column'
def parse_series_id(df):    
    df['seasonal_code'] = df['series_id'].str[2]  # Seasonal
    df['industry_code'] = df['series_id'].str[3:9]     # Industry
    df['state_code'] = df['series_id'].str[9:11]  # State Code
    df['area_code'] = df['series_id'].str[11:16]  # Area Code
    df['size_class_code'] = df['series_id'].str[16:18]  # Size Class
    df['data_element_code'] = df['series_id'].str[18:20]  # Data Element
    # There's a possibility to just import a single 'All Series' file instead of multiple imports. Faster?
    df['rate_level_code'] = df['series_id'].str[-1]     # Rate / Level
    df['datetime'] = pd.to_datetime( df['year'].astype(str) + df['period'].str[-2:], format="%Y%m" )
    return df

# Pull imported BLS data files.
# series = load_bls_file(  'jt.series' )
states = load_bls_file( 'jt.state' )
job_openings = parse_series_id( clean_jt_data( load_bls_file( 'jt.data.2.JobOpenings' ) ) )
hires = parse_series_id( clean_jt_data( load_bls_file( 'jt.data.3.Hires' ) ) )
separations = parse_series_id( clean_jt_data( load_bls_file( 'jt.data.4.TotalSeparations' ) ) )
quits = parse_series_id( clean_jt_data( load_bls_file( 'jt.data.5.Quits' ) ) )
layoffs = parse_series_id( clean_jt_data( load_bls_file( 'jt.data.6.LayoffsDischarges' ) ) )
other_separations = parse_series_id( clean_jt_data(  load_bls_file( 'jt.data.7.OtherSeparations' ) ) )

# print( hires )
# print( hires.describe() )
# print( hires['series_id'].str.len().value_counts() )

# hires = parse_series_id(hires)
# separations = parse_series_id(separations)

# print(  hires[hires['state_code'] == '36'] )  # ny hires
# print(  separations[separations['state_code'] == '36'] )  # ny hires

# print ( f"{len(ny_hires)} of {len(hires)} Series ID selected"  )

# Plot the hiring data for each state + DC + regions
for index, row in states.iterrows():
    # print( type(row) )
    # print( row )

    job_openings_mask = (
        (job_openings['state_code'] == row['state_code']) &
        (job_openings['seasonal_code'] == 'S') &
        (job_openings['industry_code'] == '000000') &
        (job_openings['rate_level_code'] == 'R') &
        (job_openings['datetime'] >= pd.Timestamp('2014-01-01') )
    )
    job_openings_df = job_openings[ job_openings_mask ]

    hires_mask = (
        (hires['state_code'] == row['state_code']) &
        (hires['seasonal_code'] == 'S') &
        (hires['industry_code'] == '000000') &
        (hires['rate_level_code'] == 'R') &
        (hires['datetime'] >= pd.Timestamp('2014-01-01') )
    )
    hires_df = hires[ hires_mask ]

    separations_mask = (
        (separations['state_code'] == row['state_code']) &
        (separations['seasonal_code'] == 'S') &
        (separations['industry_code'] == '000000') &
        (separations['rate_level_code'] == 'R') &
        (separations['datetime'] >= pd.Timestamp('2014-01-01') )
    )
    separations_df = separations[ separations_mask ]
    
    quits_mask = (
        (quits['state_code'] == row['state_code']) &
        (quits['seasonal_code'] == 'S') &
        (quits['industry_code'] == '000000') &
        (quits['rate_level_code'] == 'R') &
        (quits['datetime'] >= pd.Timestamp('2014-01-01') )
    )
    quits_df = quits[ quits_mask ]
    
    layoffs_mask = (
        (layoffs['state_code'] == row['state_code']) &
        (layoffs['seasonal_code'] == 'S') &
        (layoffs['industry_code'] == '000000') &
        (layoffs['rate_level_code'] == 'R') &
        (layoffs['datetime'] >= pd.Timestamp('2014-01-01') )
    )
    layoffs_df = layoffs[ layoffs_mask ]
    
    other_separations_mask = (
        (other_separations['state_code'] == row['state_code']) &
        (other_separations['seasonal_code'] == 'S') &
        (other_separations['industry_code'] == '000000') &
        (other_separations['rate_level_code'] == 'R') &
        (other_separations['datetime'] >= pd.Timestamp('2014-01-01') )
    )
    other_separations_df = other_separations[ other_separations_mask ]

    with open(temp_path+'us_total_rate.txt', 'a') as f:
        f.write(hires_df.to_string(header=True, index=True))
    # print( hires_df )
    # print( separations_df )
    # exit()

    colors = {
        "job_openings": "tab:green",
        "hires": "tab:blue",
        "separations": "tab:red",
        "quits": "tab:orange",
        "layoffs": "tab:purple",
        "other_separations": "tab:brown"
    }

    plt.figure(figsize=(10, 6))
    plt.plot(job_openings_df['datetime'], job_openings_df['value'], label="Hires", color=colors.get('job_openings'))
    plt.plot(hires_df['datetime'], hires_df['value'], label="Hires", color=colors.get('hires'))
    plt.plot(separations_df['datetime'], separations_df['value'], label="Separations", color=colors.get('separations'))
    plt.plot(quits_df['datetime'], quits_df['value'], label="Quits", color=colors.get('quits'))
    plt.plot(layoffs_df['datetime'], layoffs_df['value'], label="Layoffs & Dishcarges", color=colors.get('layoffs'))
    plt.plot(other_separations_df['datetime'], other_separations_df['value'], label="Other Separations", color=colors.get('other_separations'))
    plt.title(f"{row['state_text']} Rates (%) 2014 - Present")
    plt.xlabel("Date")
    plt.ylabel("Rate (%)")
    plt.legend()
    # plt.tight_layout()
    plt.grid(True)
    # plt.show()
    plt.savefig( render_path + f"{row['state_text'].lower()}_hirings_separations_rate.png")

    # don't render all states yet.
    if row['state_code'] == '00':
        break;

print('All Done.')
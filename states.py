# Import libraries
import pandas as pd
import matplotlib
matplotlib.use('TkAgg')   
import matplotlib.pyplot as plt
import pprint

# Configs
render_path = "renders/"
data_path = "data/"

bls_datasets = {
    'states': data_path + '/jt.state',
    'series': data_path + '/jt.series',
    'hires': data_path + '/jt.data.3.Hires',
    'separations': data_path + '/jt.data.4.TotalSeparations',
}

# BLS Series file loader
def load_bls_file(path, delimiter='\t'):
    df = pd.read_csv('data/jt.state', sep=delimiter)
    df = df.apply( lambda x: x.str.strip() if x.dtype == "object" else x)
    return df

# pull imported BLS data files. Clean up column names.
states = pd.read_csv(data_path + 'jt.state', sep='\t')
series = pd.read_csv(data_path + 'jt.series', sep='\t')
hires = pd.read_csv(data_path + 'jt.data.3.Hires', sep='\t')
hires.columns = hires.columns.str.strip()

# fires = pd.read_csv(data_path + 'jt.data.4.TotalSeparations', sep='\t')

# print( states )
# print(series)
# print(hires)
# print(fires)

# print( hires.describe() )
# print( hires['series_id'].str.len().value_counts() )


# Clean the 'series_id' data
hires = hires.apply( lambda x: x.str.strip() if x.dtype == "object" else x)
    # Same as doing the below:
    # hires['series_id'] = hires['series_id'].str.strip()
    # hires['period'] = hires['period'].str.strip()
    # hires['value'] = hires['value'].str.strip()
    # hires['footnotes_codes'] = hires['footnotes_codes'].str.strip()
hires = hires[hires['period'] != 'M13'].copy()

# Explode all series_id for seasonal code, industry, state_code, and rate/level. 
# Add 'datetime' column
hires['seasonal_code'] = hires['series_id'].str[2]  # Seasonal  
hires['industry'] = hires['series_id'].str[3:9]     # Industry
hires['state_code'] = hires['series_id'].str[9:11]  # State Code
hires['rate_level'] = hires['series_id'].str[-1]     # Rate / Level
hires['datetime'] = pd.to_datetime( hires['year'].astype(str) + hires['period'].str[-2:], format="%Y%m" )

# print(  hires[hires['state_code'] == '36'] )  # ny hires

# print ( f"{len(ny_hires)} of {len(hires)} Series ID selected"  )

# Plot the hiring data for each state + DC + regions
for index, row in states.iterrows():
    # print( type(row) )
    # print( row )
    mask = (
        (hires['state_code'] == row['state_code']) &
        (hires['seasonal_code'] == 'S') &
        (hires['rate_level'] == 'R') &
        (hires['datetime'] >= pd.Timestamp('2014-01-01') )
    )
    state_df = hires[ mask ] 
    # print(state_df)
    # exit()
    plt.figure(figsize=(10, 6))
    plt.plot(state_df['datetime'], state_df['value'], label=row['state_text'])
    plt.title(f"{row['state_text']} Hiring % 2014 - Present")
    plt.xlabel("Date")
    plt.ylabel("Hires (%)")
    plt.legend()
    # plt.tight_layout()
    plt.grid(True)
    # plt.show()
    plt.savefig( render_path + f"{row['state_text'].lower()}_hiring_percentage.png")

print('All Done.')
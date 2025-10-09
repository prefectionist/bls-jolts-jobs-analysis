# Analysis of Job Openings, Hires, and Separations by State - 2014 through Present

# Purpose
This analysis project is foremost a learning project and second to create visualizations highlighting trends in job openings, hires, and separations across all US states + DC and major regions.

# Methodology
Pulling 'jt' flat files for hiring and separations as referenced in the [information file](https://download.bls.gov/pub/time.series/jt/jt.txt) from the BLS download page. 

For decoding, parsing, and filtering the series data, I used the [format description provided by BLS](https://www.bls.gov/help/hlpforma.htm#jt). For the scope of this project, we're most interested in the ID positions 10-11 for the State code.

# Data cleaning and wrangling
The bulks of the data cleaning parsing is handled by 

# Key Findings



# Data Used
Data used was retreived from the BLS public database (LABSTAT). In particular, the Job Openings and Labor Turnover Survey (NAISC)
Hirings: https://download.bls.gov/pub/time.series/jt/jt.data.3.Hires
Separations: https://download.bls.gov/pub/time.series/jt/jt.data.4.TotalSeparations
For filtering:
    - Series Codes: https://download.bls.gov/pub/time.series/jt/jt.series
    - State Codes: https://download.bls.gov/pub/time.series/jt/jt.state
General Information: https://download.bls.gov/pub/time.series/jt/jt.txt


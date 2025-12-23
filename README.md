# Wave Statistics App
Version: v0.1.0

## Requirements
- Gather data from wave buoy
- Create plots
  - Wave rose
  - Spectral plot
  - PDF/CDF
  - Extreme value analysis
  - Probability distribution
- Filter data based on range or limit (greater than/less than)
- Terminal user interface

## Usage

1. Clone the project
2. Open a terminal and navigate the the project directory
3. Build the python virtual environment
   1. Execute: `python3 -m venv ./.venv/`
   2. Execute: `./.venv/Scripts/Activate.ps1`
   3. Execute: `pip install -r requirements.txt`
4. Execute: `python3 wave_statics_app -i [station_id]` where `station_id` is the NDBC ID for the buoy you want to download data for.

**Note:** By default, this application will download data from 1988 through 2025. This is currently hardcoded into the application and will require modifying the source files to change.
Future releases will have more options for adjusting the time range.
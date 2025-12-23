# Global Imports
import argparse
from pathlib import Path
import logging
import sys
from datetime import datetime, timezone
import threading
import traceback

# Local package imports

# Local module imports
from lib.location import Location
from lib.ndbc_api.api import NDBC_STDMET_API, NDBC_SWDEN_API
from lib.station import Station

__version__ = "0.1.0"
__app_name__ = "Wave Statistics"

def get_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(f"{__app_name__} v{__version__}", add_help=False)

    station_group = parser.add_argument_group("Station Information")
    station_group.add_argument("-n", "--name", type=str, help="station descriptive name")
    station_group.add_argument("-i", "--station_id", type=int, help="NOAA station ID", required=True)
    station_group.add_argument("--lat", type=float, help="station latitude in Degree Decimal format (e.g. 72.346)")
    station_group.add_argument("--lon", type=float, help="station longitude in Degree Decimal format (e.g. -82.985)")
    station_group.add_argument("--loc_desc", type=str, help="contextual description for the station location")
    station_group.add_argument("-s", "--start_year", type=int, help="starting year of the data to inspect")
    station_group.add_argument("-e", "--end_year", type=int, help="ending year of the data to inspect")

    database_group = parser.add_argument_group("Database Arguments")
    database_group.add_argument("-d", "--database_dir", type=Path, default=Path("./database"), help="application database directory")

    output_group = parser.add_argument_group("Output Arguments")
    output_group.add_argument("-o", "--output_dir", type=Path, default=Path("./output"), help="application output directory")

    optional_group = parser.add_argument_group("Optional Arguments")
    optional_group.add_argument("-a", "--log_dir", type=Path, default=Path("./logs"), metavar='', help="system log directory (empty string disables logging)")
    optional_group.add_argument("-v", "--verbose", action="store_true", help="set log level to DEBUG")
    optional_group.add_argument("-h", "--help", action="help", help='show this help message and exit')

    return parser.parse_args()


def setup_logger(verbose: bool=False, log_dir: Path | None = None) -> None:
    _log_level = logging.INFO if not verbose else logging.DEBUG

    _log_handler = [logging.StreamHandler(sys.stdout)]
    if log_dir:
        _log_file_name = f"{__app_name__.lower().replace(' ', '_')}-{datetime.now(tz=timezone.utc).strftime('%Y%m%dT%H%M%S')}.log"
        _log_handler.append(logging.FileHandler(log_dir.joinpath(Path(_log_file_name))))

    _log_config = {
        "format": '[%(asctime)s.%(msecs)03d] [%(name)s] [%(levelname)s] %(message)s',
        "datefmt": '%Y-%m-%d %H:%M:%S',
        "level": _log_level,
        "handlers": _log_handler,
        "force": True
    }

    logging.basicConfig(**_log_config)


def load_stations():
    pass


def main():
    setup_logger()
    main_logger = logging.getLogger("main")

    args = get_args()

    if (args.log_dir is not None):
        try:
            args.log_dir.mkdir(parents=True, exist_ok=True)
        except Exception as ex:
            traceback.print_exc(ex)

    setup_logger(verbose=args.verbose, log_dir=args.log_dir)

    main_logger.info(f"Starting {__app_name__} v{__version__}")
    from pprint import pformat
    main_logger.debug(f"CLI Arguments: \n {pformat(vars(args))}")

    # TODO: Check if passed station ID exists in database index, if so, pull it up. Otherwise, prompt user for input
    # TODO: Build station object based on data pulled from database index
    s = Station( # Temproary test setup - replace with constructor from YAML index
        name="Port Canaveral", # args.name
        id=args.station_id,
        location=Location(
            latitude=1.0, # args.lat
            longitude=1.0, # args.lon
            description="" # args.loc_desc
        ),
        start_year=1988, # args.start_year
        end_year=2025, # args.end_year
        directory=Path(f"{args.database_dir}/{args.station_id}/"),
        apis=[NDBC_STDMET_API(args.station_id), NDBC_SWDEN_API(args.station_id)]
    )
    s.update_db()

if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print(traceback.print_exc())


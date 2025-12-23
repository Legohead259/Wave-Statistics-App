# Global imports
from dataclasses import dataclass, asdict
import requests
import logging
from datetime import datetime

# Local package imports

# Local module imports
from lib.util import type_check


@dataclass
class APIParams:
    filename: str
    dir: str

    def __post_init__(self):
        type_check(self)

    @staticmethod
    def build_stdmet_filename(station_id: int, year: int) -> str:
        return f"{station_id}h{year}.txt.gz" # TODO: Make file extension a variable
    
    @staticmethod
    def build_swden_filename(station_id: int, year: int) -> str:
        return f"{station_id}w{year}.txt.gz" # TODO: Make file extension a variable


@dataclass(frozen=True)
class APITypes:
    STANDARD_MET: str = "stdmet"
    RAW_WAVE_SPECTRA: str = "swden"


@dataclass(frozen=True)
class MonthShortNames:
    JAN: str = "Jan"
    FEB: str = "Feb"
    MAR: str = "Mar"
    APR: str = "Apr"
    MAY: str = "May"
    JUN: str = "Jun"
    JUL: str = "Jul"
    AUG: str = "Aug"
    SEP: str = "Sep"
    OCT: str = "Oct"
    NOV: str = "Nov"
    DEC: str = "Dec"


@dataclass(frozen=True)
class MonthEnum:
    JAN: int = 1
    FEB: int = 2
    MAR: int = 3
    APR: int = 4
    MAY: int = 5
    JUN: int = 6
    JUL: int = 7
    AUG: int = 8
    SEP: int = 9
    OCT: int = 10
    NOV: int = 11
    DEC: int = 12


@dataclass(frozen=True)
class APIDirectories:
    CURRENT: str
    HISTORICAL: str
    JANUARY: str
    FEBRUARY: str
    MARCH: str
    APRIL: str
    MAY : str
    JUNE: str
    JULY: str
    AUGUST: str
    SEPTEMBER: str
    OCTOBER: str
    NOVEMBER: str
    DECEMBER: str

@dataclass(frozen=True)
class STDMETDirectories(APIDirectories):
    CURRENT: str = "data/stdmet"
    HISTORICAL: str = "data/historical/stdmet/"
    JANUARY: str = f"{CURRENT}/{MonthShortNames.JAN}/"
    FEBRUARY: str = f"{CURRENT}/{MonthShortNames.FEB}/"
    MARCH: str = f"{CURRENT}/{MonthShortNames.MAR}/"
    APRIL: str = f"{CURRENT}/{MonthShortNames.APR}/"
    MAY : str = f"{CURRENT}/{MonthShortNames.MAY}/"
    JUNE: str = f"{CURRENT}/{MonthShortNames.JUN}/"
    JULY: str = f"{CURRENT}/{MonthShortNames.JUL}/"
    AUGUST: str = f"{CURRENT}/{MonthShortNames.AUG}/"
    SEPTEMBER: str = f"{CURRENT}/{MonthShortNames.SEP}/"
    OCTOBER: str = f"{CURRENT}/{MonthShortNames.OCT}/"
    NOVEMBER: str = f"{CURRENT}/{MonthShortNames.NOV}/"
    DECEMBER: str = f"{CURRENT}/{MonthShortNames.DEC}/"


@dataclass(frozen=True)
class SWDENDirectories(APIDirectories):
    CURRENT: str = "data/swden"
    HISTORICAL: str = "data/historical/swden/"
    JANUARY: str = f"{CURRENT}/{MonthShortNames.JAN}/"
    FEBRUARY: str = f"{CURRENT}/{MonthShortNames.FEB}/"
    MARCH: str = f"{CURRENT}/{MonthShortNames.MAR}/"
    APRIL: str = f"{CURRENT}/{MonthShortNames.APR}/"
    MAY: str = f"{CURRENT}/{MonthShortNames.MAY}/"
    JUNE: str = f"{CURRENT}/{MonthShortNames.JUN}/"
    JULY: str = f"{CURRENT}/{MonthShortNames.JUL}/"
    AUGUST: str = f"{CURRENT}/{MonthShortNames.AUG}/"
    SEPTEMBER: str = f"{CURRENT}/{MonthShortNames.SEP}/"
    OCTOBER: str = f"{CURRENT}/{MonthShortNames.OCT}/"
    NOVEMBER: str = f"{CURRENT}/{MonthShortNames.NOV}/"
    DECEMBER: str = f"{CURRENT}/{MonthShortNames.DEC}/"


class NDBC_API:
    BASE_URL = "https://www.ndbc.noaa.gov/"
    VIEW_TEXT_FILE_ENDPOINT = f"{BASE_URL}/view_text_file.php"

    station_id: int
    api_type: str # API description (STDMET, SWDEN, etc.)
    logger: logging.Logger

    def __init__(self, id: int):
        self.station_id = id
        self.api_type = "base"
        self.logger = logging.getLogger("NDBC API")

    def get_current(self) -> str:
        pass

    @staticmethod
    def trim_header_row_from_str(data: str) -> str:
        _index = data.find('\n')
        return data[_index+1:] # Cut off the first header row from the new data file

    @staticmethod
    def get_current_from_url(station_id: int, directory: APIDirectories, logger: logging.Logger) -> str:
        _year = datetime.now().year
        _month = datetime.now().month
        _temp_data = ""
        _params = APIParams(filename='', dir='')

        # For each month leading to current month, get data file
        # If month is not first month, tim off the first row (headers)
        # and append to first month
        for month in range(1, _month):
            if month < 10: # NDBC naming schema changes for October and November
                _filename = f"{station_id}{month}{_year}.txt.gz"
                _params.filename = _filename

            match month:
                case MonthEnum.JAN:
                    _params.dir = directory.JANUARY
                    _temp_data += NDBC_API.get_from_url(_params, logger)
                    continue # Skip _temp_data appending below since we have already grabbed the data
                case MonthEnum.FEB:
                    _params.dir = directory.FEBRUARY
                    # _temp_data += NDBC_API.trim_header_row_from_str(NDBC_API.get_from_url(_params, logger))
                case MonthEnum.MAR:
                    _params.dir = directory.MARCH
                case MonthEnum.APR:
                    _params.dir = directory.APRIL
                case MonthEnum.MAY:
                    _params.dir = directory.MAY
                case MonthEnum.JUN:
                    _params.dir = directory.JUNE
                case MonthEnum.JUL:
                    _params.dir = directory.JULY
                case MonthEnum.AUG:
                    _params.dir = directory.AUGUST
                case MonthEnum.SEP:
                    _params.dir = directory.SEPTEMBER
                case MonthEnum.OCT:
                    _params.filename = f"{station_id}a{_year}.txt.gz"
                    _params.dir = directory.OCTOBER
                case MonthEnum.NOV:
                    _params.filename = f"{station_id}.txt"
                    _params.dir = directory.NOVEMBER

            _temp_data += NDBC_API.trim_header_row_from_str(NDBC_API.get_from_url(_params, logger))
        
        return _temp_data

    @staticmethod
    def get_from_url(params: APIParams, logger: logging.Logger=None) -> str:
        """
        Returns the raw data file in UTF-8 text from the NDBC API endpoint
        
        :param link: The url to the NDBC API endpoint
        :type link: str
        :return: The data from the NDBC database in UTF-8
        :rtype: str
        """
        resp = requests.get(NDBC_API.VIEW_TEXT_FILE_ENDPOINT, params=asdict(params))
        match resp.status_code:
            case 200:
                return resp.content.decode("utf-8")
            case 404:
                if logger is not None: logger.warning(f"Http Error 404! File: {params.filename} not found in directory {params.dir}. Check filename and directory. Most likely, this file does not exist on NDBC server.")
            case _:
                if logger is not None: logger.fatal(f"Http error encountered and not handled. See traceback!", exc_info=True)


class NDBC_STDMET_API(NDBC_API):
    def __init__(self, id):
        super().__init__(id)

        self.api_type = APITypes.STANDARD_MET
        self.logger = logging.getLogger("NDBC STDMET API")

    def get_historical(self, year: int) -> str:
        _params = APIParams(
            filename = APIParams.build_stdmet_filename(self.station_id, year),
            dir = STDMETDirectories.HISTORICAL
        )
        return NDBC_API.get_from_url(_params, self.logger)
    
    def get_current(self):
        return NDBC_API.get_current_from_url(self.station_id, STDMETDirectories, self.logger)
    
class NDBC_SWDEN_API(NDBC_API):
    def __init__(self, id):
        super().__init__(id)

        self.api_type = APITypes.RAW_WAVE_SPECTRA
        self.logger = logging.getLogger("NDBC SWDEN API")

    def get_historical(self, year: int) -> str:
        _params = APIParams(
            filename = APIParams.build_swden_filename(self.station_id, year),
            dir = SWDENDirectories.HISTORICAL
        )
        return NDBC_API.get_from_url(_params, self.logger)
    
    def get_current(self) -> str:
        return NDBC_API.get_current_from_url(self.station_id, SWDENDirectories, self.logger)
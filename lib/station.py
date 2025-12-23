# Global imports
from dataclasses import dataclass, asdict
from pathlib import Path
from datetime import datetime
from typing import List
import logging
import urllib.error

# Local package imports
import yaml

# Local module imports
from .util import type_check
from .location import Location
from .ndbc_api import NDBC_API, NDBC_STDMET_API

@dataclass
class Station:
    name: str
    id: int
    location: Location
    start_year: int
    end_year: int
    directory: Path
    apis: List[NDBC_API | NDBC_STDMET_API]

    @property
    def exists(self):
        return self.directory.exists()

    def __post_init__(self):
        type_check(self)

        # Check start and end years correctly formatted
        self._N_YEARS = self.end_year - self.start_year
        if self._N_YEARS == 0: raise Exception("`start_year` cannot be the same as `end_year`!")
        if self._N_YEARS < 0: raise Exception("`start_year` cannot be after `end_year`!")
        self.current_year = datetime.now().year
        self.is_end_current_year = self.end_year == self.current_year

        # Check if database directory exists
        for api in self.apis:
            self.directory.joinpath(Path(f"{api.api_type}")).mkdir(parents=True, exist_ok=True)

        # Create logger instance
        self.logger = logging.getLogger("Station Factory")

    def to_yaml(self) -> str:
        return yaml.dump(asdict(self))
    
    def update_db(self):
        self.logger.info(f"Updating database for station {self.id}")
        for api in self.apis:
            _dirpath = self.directory.joinpath(Path(f"{api.api_type}"))
            self.logger.info(f"Checking database directory {_dirpath}...")

            for year in range(self.start_year, self.end_year+1):
                _fn = f"{self.id}_{year}.txt"
                _filepath = _dirpath.joinpath(Path(_fn))
                self.logger.debug(f"Trying to create a new file: {_filepath}")
                if _filepath.exists(): # Check if current file exists, do not update if it does
                    self.logger.debug(f"Skipping {_filepath}. It already exists!")
                    continue

                if year == self.current_year: # Check if we need to pull the current year data 
                    self.logger.info(f"Populating database file {_fn} with this year's data from NDBC servers...")
                    with open(_filepath, 'w', encoding="utf-8") as writer:
                        writer.write(api.get_current())
                    self.logger.debug(f"Successfully wrote data to {_fn}!")
                else: # Pull historical year data that is not the current year
                    self.logger.info(f"Populating database file {_fn} with historical data from NDBC servers...")
                    try:
                        with open(_filepath, "w", encoding="utf-8") as writer:
                            writer.write(api.get_historical(year))
                        self.logger.debug(f"Successfully wrote data to {_fn}!")
                    except TypeError as typeEx: # Most likely triggered because api.get failed. TODO: Determine how to handle better
                        continue

from dataclasses import dataclass
import re

from .util import type_check

@dataclass
class Location:
    latitude: float     # Geodetic latitude. Positive is North, Negative is South
    longitude: float    # Geodetic longitude. Positive is East, Negative is West
    description: str    # Contextual description of the location. e.g. "20 NMi NE of Port Canaveral, FL"

    def __post_init__(self):
        type_check(self)

    @property
    def latitude_dds(self) -> str:
        return Location.lat_dd2dds(self.latitude)
    
    @latitude_dds.setter
    def latitude_dds(self, dds: str) -> None:
        self.latitude = Location.dds2dd(dds)

    @property
    def longitude_dds(self) -> str:
        return Location.lon_dd2dds(self.longitude)
    
    @longitude_dds.setter
    def longitude_dds(self, dds: str) -> None:
        self.longitude = Location.dds2dd(dds)

    @property
    def latitude_dms(self) -> str:
        return Location.lat_dd2dms(self.latitude)
    
    @latitude_dms.setter
    def latitude_dms(self, dms:str) -> None:
        self.latitude = Location.dms2dd(dms)
    
    @property
    def longitude_dms(self) -> str:
        return Location.dd2dms(self.longitude)
    
    @longitude_dms.setter
    def longitude_dms(self, dms: str) -> None:
        self.longitude = Location.dms2dd(dms)
    
    @staticmethod
    def lat_dd2dds(dd: float) -> str:
        return Location.dd2dds(dd, "lat")
    
    @staticmethod
    def lon_dd2dds(dd: float) -> str:
        return Location.dd2dds(dd, "lon")

    @staticmethod
    def dd2dds(dd: float, mode: str) -> str:
        _dir = ""
        match mode.lower():
            case "lat" | "latitude":
                _dir = "N" if dd > 0 else "S"
            case "lon" | "longitude":
                _dir = "E" if dd > 0 else "S"
            case _:
                raise Exception("Invalid mode entered for DD conversion")
        _deg, _mnt = divmod(_mnt, 60)
        return f"{_deg}° {_mnt}' {_dir}"
    
    @staticmethod
    def dds2dd(dds: str) -> float:
        _deg, _min, _dir =  re.split('[°\']', dds)
        if ['n', 'e'] in dir.lower():
            _dir = 1
        elif ['s', 'w'] in dir.lower():
            _dir = -1
        else:
            raise Exception("Directionality not specified with coordinate. Please provide the relevant cardinal direction!")
        return (float(_deg) + float(_min)/60) * _dir

    @staticmethod
    def lat_dd2dms(dd: float) -> str:
        return Location.dd2dms(float, "lat")
    
    @staticmethod
    def lon_dd2dms(dd: float) -> str:
        return Location.dd2dms(float, "lon")

    @staticmethod
    def dd2dms(dd: float, mode: str) -> str:
        _dir = ""
        match mode.lower():
            case "lat" | "latitude":
                _dir = "N" if dd > 0 else "S"
            case "lon" | "longitude":
                _dir = "E" if dd > 0 else "S"
            case _:
                raise Exception("Invalid mode entered for DD conversion")
            
        _mnt, _sec = divmod(abs(dd)*3600, 60)
        _deg, _mnt = divmod(_mnt, 60)
        return f"{_deg}° {_mnt}' {_sec}\" {_dir}"
    
    @staticmethod
    def dms2dd(dms: str) -> float:
        _deg, _min, _sec, _dir =  re.split('[°\'"]', dms)
        if ['n', 'e'] in dir.lower():
            _dir = 1
        elif ['s', 'w'] in dir.lower():
            _dir = -1
        else:
            raise Exception("Directionality not specified with coordinate. Please provide the relevant cardinal direction!")
        return (float(_deg) + float(_min)/60 + float(_sec)/(60*60)) * _dir

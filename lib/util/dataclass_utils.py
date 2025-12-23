from dataclasses import fields
from typing import get_args

def type_check(datacls) -> None:
    """Verifies dataclass attribute(s) match the attribute type(s).

    Supports both single type reference (e.g. str) and Union type referencing (e.g. Union[str, None]).

    Args: 
        datacls: Dataclass to verify.

    Raises:
        TypeError: A dataclass attribute does not match the required type(s).
    """

    # TODO: Edit to handle Dict[type, type]. Currently throws a hissy fit when checking this... NATHAN!!! halp

    for field in fields(datacls):

        # Extracts type attribute(s) if field type is a Union or List or Dict.
        _required_type = get_args(field.type) if not isinstance(field.type, type) else field.type
        _attr = getattr(datacls, field.name)

        if isinstance(_attr, list):
            for attr in _attr:
                if not isinstance(attr, _required_type):
                    raise TypeError(f"Field '{field.name}' of value '{_attr}' is of type '{type(_attr)}'. Expected type: {_required_type}")
                
        elif isinstance(_attr, dict):
            for attr_key, attr_value in _attr.items():
                if not isinstance(attr_key, _required_type):
                    raise TypeError(f"Field '{field.name}' of value '{_attr}' is of type '{type(_attr)}'. Expected type: {_required_type}")
                
                if not isinstance(attr_value, _required_type):
                    raise TypeError(f"Field '{field.name}' of value '{_attr}' is of type '{type(_attr)}'. Expected type: {_required_type}")
        
        elif not isinstance(_attr, _required_type):
            raise TypeError(f"Field '{field.name}' of value '{_attr}' is of type '{type(_attr)}'. Expected type: {_required_type}")

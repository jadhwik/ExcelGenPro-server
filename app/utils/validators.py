from typing import Any, Dict, List, Optional
from datetime import datetime
import re
from app.utils.logger import logger


def validate_number(value: Any, rules: Optional[Dict[str, Any]] = None) -> tuple[bool, Optional[str]]:
    """Validate a number value"""
    if value is None:
        return (False, "Value cannot be None")
    
    try:
        num_value = float(value)
        
        if rules:
            if "min" in rules and num_value < rules["min"]:
                return (False, f"Value must be >= {rules['min']}")
            if "max" in rules and num_value > rules["max"]:
                return (False, f"Value must be <= {rules['max']}")
        
        return (True, None)
    except (ValueError, TypeError):
        return (False, "Value must be a number")


def validate_text(value: Any, rules: Optional[Dict[str, Any]] = None) -> tuple[bool, Optional[str]]:
    """Validate a text value"""
    if value is None:
        return (False, "Value cannot be None")
    
    str_value = str(value)
    
    if rules:
        if "min_length" in rules and len(str_value) < rules["min_length"]:
            return (False, f"Text must be at least {rules['min_length']} characters")
        if "max_length" in rules and len(str_value) > rules["max_length"]:
            return (False, f"Text must be at most {rules['max_length']} characters")
        if "pattern" in rules:
            pattern = rules["pattern"]
            if not re.match(pattern, str_value):
                return (False, f"Text does not match required pattern")
    
    return (True, None)


def validate_date(value: Any, rules: Optional[Dict[str, Any]] = None) -> tuple[bool, Optional[str]]:
    """Validate a date value"""
    if value is None:
        return (False, "Value cannot be None")
    
    date_format = rules.get("format", "%Y-%m-%d") if rules else "%Y-%m-%d"
    
    if isinstance(value, str):
        try:
            datetime.strptime(value, date_format)
            return (True, None)
        except ValueError:
            return (False, f"Date must be in format {date_format}")
    elif isinstance(value, datetime):
        return (True, None)
    else:
        return (False, "Value must be a date string or datetime object")


def validate_dropdown(value: Any, rules: Optional[Dict[str, Any]] = None) -> tuple[bool, Optional[str]]:
    """Validate a dropdown value"""
    if value is None:
        return (False, "Value cannot be None")
    
    if not rules or "options" not in rules:
        return (True, None)  # No options specified, accept any value
    
    options = rules["options"]
    if isinstance(options, list):
        if value not in options:
            return (False, f"Value must be one of: {', '.join(map(str, options))}")
    
    return (True, None)


def validate_data_row(row_data: Dict[str, Any], columns: List[Dict[str, Any]], row_index: int) -> List[Dict[str, Any]]:
    """Validate a single data row against template columns"""
    errors = []
    
    # Check required columns
    for col in columns:
        col_name = col["name"]
        is_required = col.get("required", False)
        
        if col_name not in row_data:
            if is_required:
                errors.append({
                    "row": row_index,
                    "column": col_name,
                    "message": f"Required column '{col_name}' is missing"
                })
            continue
        
        value = row_data[col_name]
        col_type = col.get("type", "text")
        validation_rules = col.get("validation_rules")
        
        # Validate based on type
        if col_type == "number":
            is_valid, error_msg = validate_number(value, validation_rules)
            if not is_valid:
                errors.append({
                    "row": row_index,
                    "column": col_name,
                    "message": error_msg or "Invalid number"
                })
        elif col_type == "text":
            is_valid, error_msg = validate_text(value, validation_rules)
            if not is_valid:
                errors.append({
                    "row": row_index,
                    "column": col_name,
                    "message": error_msg or "Invalid text"
                })
        elif col_type == "date":
            is_valid, error_msg = validate_date(value, validation_rules)
            if not is_valid:
                errors.append({
                    "row": row_index,
                    "column": col_name,
                    "message": error_msg or "Invalid date"
                })
        elif col_type == "dropdown":
            is_valid, error_msg = validate_dropdown(value, validation_rules)
            if not is_valid:
                errors.append({
                    "row": row_index,
                    "column": col_name,
                    "message": error_msg or "Invalid dropdown value"
                })
    
    return errors


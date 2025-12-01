import re
from typing import Any, Dict, List, Optional
from app.utils.logger import logger


class FormulaEvaluator:
    """Evaluate Excel-like formulas with cell references and functions"""
    
    def __init__(self, data: List[Dict[str, Any]], columns: List[Dict[str, Any]]):
        self.data = data
        self.columns = columns
        self.column_map = {col["name"]: idx for idx, col in enumerate(columns)}
    
    def evaluate(self, formula: str) -> Any:
        """Evaluate a formula string"""
        try:
            # Remove whitespace
            formula = formula.strip()
            
            # Handle function calls
            if formula.startswith("SUM("):
                return self._evaluate_sum(formula)
            elif formula.startswith("AVG("):
                return self._evaluate_avg(formula)
            elif formula.startswith("MIN("):
                return self._evaluate_min(formula)
            elif formula.startswith("MAX("):
                return self._evaluate_max(formula)
            elif formula.startswith("COUNT("):
                return self._evaluate_count(formula)
            else:
                # Handle arithmetic expressions with cell references
                return self._evaluate_expression(formula)
        except Exception as e:
            logger.error(f"Error evaluating formula '{formula}': {e}")
            return None
    
    def _extract_range(self, range_str: str) -> List[Any]:
        """Extract values from a range (e.g., A1:A10 or column_name)"""
        range_str = range_str.strip()
        
        # Check if it's a column name
        if range_str in self.column_map:
            col_idx = self.column_map[range_str]
            return [row.get(self.columns[col_idx]["name"]) for row in self.data if row.get(self.columns[col_idx]["name"]) is not None]
        
        # Check if it's a cell range (A1:A10)
        cell_range_match = re.match(r'([A-Z]+)(\d+):([A-Z]+)(\d+)', range_str)
        if cell_range_match:
            start_col, start_row, end_col, end_row = cell_range_match.groups()
            start_col_idx = self._column_letter_to_index(start_col)
            end_col_idx = self._column_letter_to_index(end_col)
            start_row_idx = int(start_row) - 1
            end_row_idx = int(end_row) - 1
            
            values = []
            for row_idx in range(start_row_idx, min(end_row_idx + 1, len(self.data))):
                for col_idx in range(start_col_idx, min(end_col_idx + 1, len(self.columns))):
                    if row_idx < len(self.data) and col_idx < len(self.columns):
                        col_name = self.columns[col_idx]["name"]
                        value = self.data[row_idx].get(col_name)
                        if value is not None:
                            values.append(value)
            return values
        
        # Check if it's a single cell (A1)
        cell_match = re.match(r'([A-Z]+)(\d+)', range_str)
        if cell_match:
            col_letter, row_num = cell_match.groups()
            col_idx = self._column_letter_to_index(col_letter)
            row_idx = int(row_num) - 1
            
            if row_idx < len(self.data) and col_idx < len(self.columns):
                col_name = self.columns[col_idx]["name"]
                return [self.data[row_idx].get(col_name)]
        
        return []
    
    def _column_letter_to_index(self, col_letter: str) -> int:
        """Convert column letter (A, B, AA) to 0-based index"""
        result = 0
        for char in col_letter:
            result = result * 26 + (ord(char.upper()) - ord('A') + 1)
        return result - 1
    
    def _evaluate_sum(self, formula: str) -> float:
        """Evaluate SUM function"""
        match = re.match(r'SUM\((.*?)\)', formula)
        if not match:
            return 0.0
        
        range_str = match.group(1)
        values = self._extract_range(range_str)
        numeric_values = [float(v) for v in values if self._is_numeric(v)]
        return sum(numeric_values)
    
    def _evaluate_avg(self, formula: str) -> float:
        """Evaluate AVG function"""
        match = re.match(r'AVG\((.*?)\)', formula)
        if not match:
            return 0.0
        
        range_str = match.group(1)
        values = self._extract_range(range_str)
        numeric_values = [float(v) for v in values if self._is_numeric(v)]
        return sum(numeric_values) / len(numeric_values) if numeric_values else 0.0
    
    def _evaluate_min(self, formula: str) -> float:
        """Evaluate MIN function"""
        match = re.match(r'MIN\((.*?)\)', formula)
        if not match:
            return 0.0
        
        range_str = match.group(1)
        values = self._extract_range(range_str)
        numeric_values = [float(v) for v in values if self._is_numeric(v)]
        return min(numeric_values) if numeric_values else 0.0
    
    def _evaluate_max(self, formula: str) -> float:
        """Evaluate MAX function"""
        match = re.match(r'MAX\((.*?)\)', formula)
        if not match:
            return 0.0
        
        range_str = match.group(1)
        values = self._extract_range(range_str)
        numeric_values = [float(v) for v in values if self._is_numeric(v)]
        return max(numeric_values) if numeric_values else 0.0
    
    def _evaluate_count(self, formula: str) -> int:
        """Evaluate COUNT function"""
        match = re.match(r'COUNT\((.*?)\)', formula)
        if not match:
            return 0
        
        range_str = match.group(1)
        values = self._extract_range(range_str)
        return len([v for v in values if v is not None])
    
    def _evaluate_expression(self, expression: str) -> Any:
        """Evaluate arithmetic expression with cell references"""
        # Replace cell references with values
        pattern = r'([A-Z]+)(\d+)'
        
        def replace_cell(match):
            col_letter = match.group(1)
            row_num = match.group(2)
            col_idx = self._column_letter_to_index(col_letter)
            row_idx = int(row_num) - 1
            
            if row_idx < len(self.data) and col_idx < len(self.columns):
                col_name = self.columns[col_idx]["name"]
                value = self.data[row_idx].get(col_name)
                return str(value) if value is not None else "0"
            return "0"
        
        # Replace all cell references
        expression = re.sub(pattern, replace_cell, expression)
        
        # Replace column names
        for col_name, col_idx in self.column_map.items():
            # Simple replacement for column names (this is basic, could be improved)
            if col_name in expression and not re.search(r'[A-Z]+\d+', expression):
                # This is a simplified approach - in production, you'd want a more sophisticated parser
                pass
        
        try:
            # Evaluate the expression safely
            # Note: Using eval is not recommended for production - consider using a proper expression parser
            # For this example, we'll use eval with limited scope
            result = eval(expression, {"__builtins__": {}}, {})
            return result
        except Exception as e:
            logger.error(f"Error evaluating expression '{expression}': {e}")
            return None
    
    def _is_numeric(self, value: Any) -> bool:
        """Check if value is numeric"""
        try:
            float(value)
            return True
        except (ValueError, TypeError):
            return False


import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
from app.common.dao.generated_file_dao import GeneratedFileDAO
from app.services.template_service import get_template
from app.services.data_service import get_template_data
from app.services.formula_evaluator import FormulaEvaluator
from app.models.generated_file import GeneratedFile
from app.config import settings
from app.utils.logger import logger


async def generate_excel(
    template_id: str,
    user_id: str | UUID,
    session: AsyncSession,
    include_formulas: bool = True,
    include_summary_rows: bool = True
) -> GeneratedFile:
    """Generate Excel file from template and data"""
    generated_file_dao = GeneratedFileDAO(session)
    template = await get_template(template_id, user_id, session)
    if not template:
        raise ValueError("Template not found")
    
    # Get data
    data = await get_template_data(template_id, user_id, session)
    if not data:
        raise ValueError("No data found for template")
    
    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = template.name[:31]  # Excel sheet name limit
    
    # Write headers
    headers = [col["name"] for col in template.columns]
    if include_formulas and template.formula_columns:
        for formula_col in template.formula_columns:
            headers.append(formula_col["name"])
    
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        cell.alignment = Alignment(horizontal="center")
    
    # Write data rows
    formula_evaluator = FormulaEvaluator(data, template.columns)
    start_row = 2
    
    for row_idx, row_data in enumerate(data, start=start_row):
        # Write regular columns
        for col_idx, col_def in enumerate(template.columns, 1):
            col_name = col_def["name"]
            value = row_data.get(col_name)
            
            # Format based on type
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            if col_def.get("type") == "number":
                try:
                    cell.value = float(value) if value is not None else None
                except (ValueError, TypeError):
                    cell.value = value
            elif col_def.get("type") == "date" and isinstance(value, str):
                try:
                    from datetime import datetime as dt
                    cell.value = dt.strptime(value, "%Y-%m-%d")
                    cell.number_format = "YYYY-MM-DD"
                except ValueError:
                    cell.value = value
        
        # Write formula columns
        if include_formulas and template.formula_columns:
            base_col_idx = len(template.columns) + 1
            for formula_idx, formula_col in enumerate(template.formula_columns):
                col_idx = base_col_idx + formula_idx
                formula = formula_col["formula"]
                
                # Replace row references in formula (e.g., A1 becomes A2 for row 2)
                adjusted_formula = _adjust_formula_for_row(formula, row_idx)
                
                try:
                    # Evaluate formula for this row
                    evaluator = FormulaEvaluator([row_data], template.columns)
                    result = evaluator.evaluate(formula)
                    ws.cell(row=row_idx, column=col_idx, value=result)
                except Exception as e:
                    logger.error(f"Error evaluating formula {formula} for row {row_idx}: {e}")
                    ws.cell(row=row_idx, column=col_idx, value="ERROR")
    
    # Add summary rows
    if include_summary_rows and template.summary_rows:
        summary_start_row = len(data) + start_row + 1
        
        for summary_idx, summary_row in enumerate(template.summary_rows):
            row_num = summary_start_row + summary_idx
            
            # Label cell
            label = summary_row.get("label") or f"{summary_row['type']}({summary_row['column_name']})"
            ws.cell(row=row_num, column=1, value=label).font = Font(bold=True)
            
            # Find column index
            col_idx = None
            for idx, col in enumerate(template.columns, 1):
                if col["name"] == summary_row["column_name"]:
                    col_idx = idx
                    break
            
            if col_idx:
                summary_type = summary_row["type"]
                col_letter = get_column_letter(col_idx)
                start_cell = f"{col_letter}{start_row}"
                end_cell = f"{col_letter}{start_row + len(data) - 1}"
                
                if summary_type == "SUM":
                    formula = f"=SUM({start_cell}:{end_cell})"
                elif summary_type == "AVG":
                    formula = f"=AVERAGE({start_cell}:{end_cell})"
                elif summary_type == "MIN":
                    formula = f"=MIN({start_cell}:{end_cell})"
                elif summary_type == "MAX":
                    formula = f"=MAX({start_cell}:{end_cell})"
                else:
                    formula = f"=SUM({start_cell}:{end_cell})"
                
                cell = ws.cell(row=row_num, column=col_idx, value=formula)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="FFFF99", end_color="FFFF99", fill_type="solid")
    
    # Auto-adjust column widths
    for col_idx, header in enumerate(headers, 1):
        col_letter = get_column_letter(col_idx)
        ws.column_dimensions[col_letter].width = max(len(str(header)) + 2, 12)
    
    # Save file
    filename = f"{template.name}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.xlsx"
    file_path = os.path.join(settings.storage_path, filename)
    wb.save(file_path)
    
    # Save file record
    uuid_user_id = UUID(user_id) if isinstance(user_id, str) else user_id
    uuid_template_id = UUID(template_id) if isinstance(template_id, str) else template_id
    generated_file = GeneratedFile(
        user_id=uuid_user_id,
        template_id=uuid_template_id,
        filename=filename,
        file_path=file_path,
        file_status="completed"
    )
    
    generated_file = await generated_file_dao.create(generated_file)
    await session.commit()
    
    logger.info(f"Excel file generated: {filename} for template {template_id}")
    
    return generated_file


def _adjust_formula_for_row(formula: str, row_num: int) -> str:
    """Adjust cell references in formula for a specific row"""
    import re
    
    def replace_cell(match):
        col_letter = match.group(1)
        original_row = int(match.group(2))
        # Keep relative references, adjust absolute ones
        return f"{col_letter}{row_num}"
    
    # Replace cell references like A1, B2, etc.
    pattern = r'([A-Z]+)(\d+)'
    return re.sub(pattern, replace_cell, formula)


async def preview_excel_data(template_id: str, user_id: str | UUID, session: AsyncSession) -> Dict[str, Any]:
    """Preview Excel data as JSON"""
    template = await get_template(template_id, user_id, session)
    if not template:
        raise ValueError("Template not found")
    
    data = await get_template_data(template_id, user_id, session)
    
    # Evaluate formulas for preview
    formulas_result = {}
    if template.formula_columns:
        formula_evaluator = FormulaEvaluator(data, template.columns)
        for formula_col in template.formula_columns:
            try:
                result = formula_evaluator.evaluate(formula_col["formula"])
                formulas_result[formula_col["name"]] = result
            except Exception as e:
                formulas_result[formula_col["name"]] = f"ERROR: {str(e)}"
    
    # Calculate summary rows
    summary_results = []
    if template.summary_rows:
        for summary_row in template.summary_rows:
            col_name = summary_row["column_name"]
            summary_type = summary_row["type"]
            
            # Find column values
            col_idx = None
            for idx, col in enumerate(template.columns):
                if col["name"] == col_name:
                    col_idx = idx
                    break
            
            if col_idx is not None:
                values = [float(row.get(col_name)) for row in data if row.get(col_name) is not None and isinstance(row.get(col_name), (int, float))]
                
                if values:
                    if summary_type == "SUM":
                        result = sum(values)
                    elif summary_type == "AVG":
                        result = sum(values) / len(values)
                    elif summary_type == "MIN":
                        result = min(values)
                    elif summary_type == "MAX":
                        result = max(values)
                    else:
                        result = sum(values)
                    
                    summary_results.append({
                        "type": summary_type,
                        "column": col_name,
                        "value": result,
                        "label": summary_row.get("label")
                    })
    
    return {
        "template_id": template_id,
        "data": data,
        "formulas": formulas_result,
        "summary_rows": summary_results
    }


async def list_generated_files(user_id: str | UUID, session: AsyncSession, skip: int = 0, limit: int = 100) -> List[GeneratedFile]:
    """List generated files for a user"""
    generated_file_dao = GeneratedFileDAO(session)
    return await generated_file_dao.find_by_user_id(user_id, skip=skip, limit=limit)


async def get_generated_file(file_id: str, user_id: str | UUID, session: AsyncSession) -> Optional[GeneratedFile]:
    """Get a generated file by ID"""
    try:
        generated_file_dao = GeneratedFileDAO(session)
        uuid_user_id = UUID(user_id) if isinstance(user_id, str) else user_id
        file = await generated_file_dao.find_by_id(file_id)
        if not file or file.user_id != uuid_user_id:
            return None
        return file
    except Exception as e:
        logger.error(f"Error getting generated file: {e}")
        return None


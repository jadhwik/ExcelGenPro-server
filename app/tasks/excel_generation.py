from bson import ObjectId
from app.services.excel_service import generate_excel
from app.common.dao.generated_file_dao import GeneratedFileDAO
from app.utils.logger import logger


generated_file_dao = GeneratedFileDAO()


async def generate_excel_background(
    template_id: str,
    user_id: str,
    include_formulas: bool = True,
    include_summary_rows: bool = True
):
    """Background task to generate Excel file"""
    try:
        logger.info(f"Starting background Excel generation for template {template_id}")
        
        # Generate Excel
        generated_file = await generate_excel(
            template_id,
            ObjectId(user_id),
            include_formulas,
            include_summary_rows
        )
        
        logger.info(f"Background Excel generation completed: {generated_file.filename}")
        
    except Exception as e:
        logger.error(f"Error in background Excel generation: {e}", exc_info=True)
        
        # Update status to failed if file record exists
        files = await generated_file_dao.find_all({
            "template_id": ObjectId(template_id),
            "user_id": ObjectId(user_id)
        })
        if files:
            await generated_file_dao.update(str(files[0].id), {"status": "failed"})


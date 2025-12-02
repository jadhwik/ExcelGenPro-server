from uuid import UUID
from app.services.excel_service import generate_excel
from app.dao.generated_file_dao import GeneratedFileDAO
from app.utils.logger import logger
from app.database import async_session_maker


async def generate_excel_background(
    template_id: str,
    user_id: str,
    include_formulas: bool = True,
    include_summary_rows: bool = True
):
    """Background task to generate Excel file"""
    async with async_session_maker() as session:
        try:
            logger.info(f"Starting background Excel generation for template {template_id}")
            
            generated_file = await generate_excel(
                template_id,
                UUID(user_id) if isinstance(user_id, str) else user_id,
                session,
                include_formulas,
                include_summary_rows
            )
            
            await session.commit()
            logger.info(f"Background Excel generation completed: {generated_file.filename}")
            
        except Exception as e:
            await session.rollback()
            logger.error(f"Error in background Excel generation: {e}", exc_info=True)
            
            try:
                generated_file_dao = GeneratedFileDAO(session)
                files = await generated_file_dao.find_all({
                    "template_id": UUID(template_id) if isinstance(template_id, str) else template_id,
                    "user_id": UUID(user_id) if isinstance(user_id, str) else user_id
                })
                if files:
                    await generated_file_dao.update(str(files[0].id), {"file_status": "failed"})
                    await session.commit()
            except Exception as update_error:
                logger.error(f"Error updating file status: {update_error}", exc_info=True)
                await session.rollback()


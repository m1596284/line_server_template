from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from infrastructure.database import get_db
from infrastructure.logger import AppLogger
from ..schemas.line_webhook_schemas import LineWebhookRequest, LineEvent
from ..application.line_message_application_service import LineMessageApplicationService

router = APIRouter(tags=["line-bot"])


@router.post("/line_server/message_webhook/")
async def line_webhook(request_data: LineWebhookRequest, db: Session = Depends(get_db)):
    """
    API Layer - Only responsible for:
    1. Receiving LINE Webhook requests
    2. Basic validation
    3. Calling Application Service
    4. Handling exceptions and returning responses
    """
    logger = AppLogger.create_logger("line_webhook_routes")

    try:
        # Verify LINE signature (if needed)
        # verify_line_signature(request_data)

        # Call Application Service to handle business logic
        line_events = request_data.get_line_events()
        application_service = LineMessageApplicationService(db)
        logger.info(f"Processing LINE webhook request: {line_events}")
        results = await application_service.process_line_events(line_events)

        logger.info(f"LINE webhook processing completed: processed {len(results) - 1} events")
        return {"status": "success", "processed_events": len(results)}

    except Exception as e:
        logger.error(f"LINE webhook processing failed: {str(e)}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Webhook processing failed")

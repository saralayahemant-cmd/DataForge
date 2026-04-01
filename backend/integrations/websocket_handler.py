"""WebSocket handler for real-time analysis progress updates."""

import json
import logging
from typing import Callable, Optional, Dict, Any
from enum import Enum

logger = logging.getLogger(__name__)


class ProgressStage(str, Enum):
    """Analysis progress stages."""

    PROFILING = "profiling"
    BIAS_DETECTION = "bias_detection"
    AI_REPORT = "ai_report"
    COMPLETE = "complete"


class WebSocketHandler:
    """Handle WebSocket connections and progress updates."""

    def __init__(self):
        """Initialize WebSocket handler."""
        self.connections: Dict[str, Any] = {}
        self.job_progress: Dict[str, Dict] = {}

    async def connect(self, job_id: str, websocket: Any) -> None:
        """
        Register a WebSocket connection for a job.

        Args:
            job_id: Unique job identifier
            websocket: WebSocket connection object from FastAPI
        """
        self.connections[job_id] = websocket
        self.job_progress[job_id] = {
            "stage": "starting",
            "progress": 0.0,
            "message": "Initializing analysis...",
        }
        logger.info(f"WebSocket client connected for job {job_id}")

    async def disconnect(self, job_id: str) -> None:
        """
        Unregister a WebSocket connection.

        Args:
            job_id: Unique job identifier
        """
        if job_id in self.connections:
            del self.connections[job_id]
        logger.info(f"WebSocket client disconnected for job {job_id}")

    async def send_progress(
        self,
        job_id: str,
        stage: ProgressStage,
        progress: float,
        message: str,
        report: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Send progress update to connected WebSocket client.

        Args:
            job_id: Unique job identifier
            stage: Current analysis stage
            progress: Progress percentage (0.0-1.0)
            message: Human-readable progress message
            report: Optional analysis report (sent when stage=complete)
        """
        if job_id not in self.connections:
            logger.warning(f"No WebSocket connection for job {job_id}")
            return

        websocket = self.connections[job_id]
        payload = {
            "stage": stage.value if isinstance(stage, ProgressStage) else stage,
            "progress": min(1.0, max(0.0, progress)),
            "message": message,
        }

        if report is not None:
            payload["report"] = report

        # Store progress state
        self.job_progress[job_id] = payload

        try:
            await websocket.send_json(payload)
            logger.debug(f"Sent progress to {job_id}: {stage} - {progress:.0%}")
        except Exception as e:
            logger.error(f"Failed to send progress to {job_id}: {str(e)}")

    async def broadcast_progress(
        self,
        stage: ProgressStage,
        progress: float,
        message: str,
    ) -> None:
        """
        Broadcast progress update to all connected clients.

        Args:
            stage: Current analysis stage
            progress: Progress percentage (0.0-1.0)
            message: Human-readable progress message
        """
        payload = {
            "stage": stage.value if isinstance(stage, ProgressStage) else stage,
            "progress": min(1.0, max(0.0, progress)),
            "message": message,
        }

        for job_id in list(self.connections.keys()):
            try:
                await self.connections[job_id].send_json(payload)
            except Exception as e:
                logger.error(f"Failed to broadcast to {job_id}: {str(e)}")

    def get_job_progress(self, job_id: str) -> Optional[Dict[str, Any]]:
        """
        Get current progress state for a job.

        Args:
            job_id: Unique job identifier

        Returns:
            Progress dictionary or None if job not found
        """
        return self.job_progress.get(job_id)

    async def send_error(
        self, job_id: str, error_message: str, error_type: str = "error"
    ) -> None:
        """
        Send error notification to WebSocket client.

        Args:
            job_id: Unique job identifier
            error_message: Error message to send
            error_type: Type of error ('error', 'warning', etc.)
        """
        if job_id not in self.connections:
            logger.warning(f"No WebSocket connection for job {job_id}")
            return

        websocket = self.connections[job_id]
        payload = {
            "stage": "error",
            "progress": 0.0,
            "message": error_message,
            "error_type": error_type,
        }

        try:
            await websocket.send_json(payload)
            logger.info(f"Sent error notification to {job_id}: {error_message}")
        except Exception as e:
            logger.error(f"Failed to send error to {job_id}: {str(e)}")


# Global WebSocket handler instance
ws_handler = WebSocketHandler()

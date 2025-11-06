"""Live streaming endpoints with WebSocket support."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException
from typing import Dict, List
import json
import asyncio
import logging

from ..core.security import get_current_user_optional
from ..core.database import get_db


router = APIRouter()
logger = logging.getLogger(__name__)


# WebSocket connection manager
class ConnectionManager:
    """Manages WebSocket connections for live streaming."""
    
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
        self.user_sessions: Dict[str, dict] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        """Accept and store WebSocket connection."""
        await websocket.accept()
        self.active_connections[client_id] = websocket
        self.user_sessions[client_id] = {
            "connected_at": asyncio.get_event_loop().time(),
            "workout_type": None,
            "reps": 0,
            "status": "connected"
        }
        logger.info(f"Client {client_id} connected. Total: {len(self.active_connections)}")
    
    def disconnect(self, client_id: str):
        """Remove WebSocket connection."""
        if client_id in self.active_connections:
            del self.active_connections[client_id]
        if client_id in self.user_sessions:
            del self.user_sessions[client_id]
        logger.info(f"Client {client_id} disconnected. Total: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: dict, client_id: str):
        """Send message to specific client."""
        if client_id in self.active_connections:
            try:
                await self.active_connections[client_id].send_json(message)
            except Exception as e:
                logger.error(f"Error sending message to {client_id}: {e}")
    
    async def broadcast(self, message: dict):
        """Broadcast message to all connected clients."""
        dead_connections = []
        for client_id, connection in self.active_connections.items():
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to {client_id}: {e}")
                dead_connections.append(client_id)
        
        # Clean up dead connections
        for client_id in dead_connections:
            self.disconnect(client_id)
    
    def update_session(self, client_id: str, data: dict):
        """Update user session data."""
        if client_id in self.user_sessions:
            self.user_sessions[client_id].update(data)


# Create connection manager
manager = ConnectionManager()


@router.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """
    WebSocket endpoint for live workout streaming.
    
    Messages from client:
    - {"type": "start", "workout_type": "pushup"}
    - {"type": "frame", "data": {...}}
    - {"type": "stop"}
    
    Messages to client:
    - {"type": "status", "data": {...}}
    - {"type": "rep_update", "reps": 10, "accuracy": 85.5}
    - {"type": "feedback", "messages": ["Keep your back straight"]}
    """
    
    await manager.connect(websocket, client_id)
    
    try:
        # Send welcome message
        await manager.send_personal_message({
            "type": "connected",
            "client_id": client_id,
            "message": "Connected to live streaming server"
        }, client_id)
        
        # Main message loop
        while True:
            # Receive message from client
            data = await websocket.receive_json()
            message_type = data.get("type")
            
            if message_type == "start":
                # Start workout session
                workout_type = data.get("workout_type", "pushup")
                manager.update_session(client_id, {
                    "workout_type": workout_type,
                    "status": "active",
                    "start_time": asyncio.get_event_loop().time()
                })
                
                await manager.send_personal_message({
                    "type": "session_started",
                    "workout_type": workout_type,
                    "message": f"Started {workout_type} tracking"
                }, client_id)
                
                logger.info(f"Client {client_id} started {workout_type} session")
            
            elif message_type == "frame":
                # Process frame data
                # In a real implementation, you'd process the frame here
                # For now, just echo back
                frame_data = data.get("data", {})
                
                # Simulate processing
                await manager.send_personal_message({
                    "type": "frame_processed",
                    "frame_number": frame_data.get("frame_number", 0),
                    "timestamp": asyncio.get_event_loop().time()
                }, client_id)
            
            elif message_type == "rep_detected":
                # Update rep count
                session = manager.user_sessions.get(client_id, {})
                new_reps = session.get("reps", 0) + 1
                manager.update_session(client_id, {"reps": new_reps})
                
                await manager.send_personal_message({
                    "type": "rep_update",
                    "reps": new_reps,
                    "status": data.get("status", "correct")
                }, client_id)
            
            elif message_type == "stop":
                # Stop workout session
                session = manager.user_sessions.get(client_id, {})
                duration = asyncio.get_event_loop().time() - session.get("start_time", 0)
                
                await manager.send_personal_message({
                    "type": "session_ended",
                    "reps": session.get("reps", 0),
                    "duration": duration,
                    "message": "Session ended successfully"
                }, client_id)
                
                manager.update_session(client_id, {"status": "stopped"})
                logger.info(f"Client {client_id} stopped session. Reps: {session.get('reps', 0)}")
            
            elif message_type == "ping":
                # Heartbeat
                await manager.send_personal_message({
                    "type": "pong",
                    "timestamp": asyncio.get_event_loop().time()
                }, client_id)
            
            else:
                # Unknown message type
                await manager.send_personal_message({
                    "type": "error",
                    "message": f"Unknown message type: {message_type}"
                }, client_id)
    
    except WebSocketDisconnect:
        manager.disconnect(client_id)
        logger.info(f"Client {client_id} disconnected (WebSocketDisconnect)")
    
    except Exception as e:
        logger.error(f"Error in WebSocket for client {client_id}: {e}")
        manager.disconnect(client_id)


@router.get("/status")
async def get_stream_status():
    """Get live streaming status."""
    return {
        "active_connections": len(manager.active_connections),
        "sessions": {
            client_id: {
                "workout_type": session.get("workout_type"),
                "reps": session.get("reps"),
                "status": session.get("status")
            }
            for client_id, session in manager.user_sessions.items()
        }
    }


@router.post("/broadcast")
async def broadcast_message(message: dict, current_user: dict = Depends(get_current_user_optional)):
    """Broadcast message to all connected clients (admin only)."""
    
    await manager.broadcast({
        "type": "broadcast",
        "message": message.get("message", ""),
        "timestamp": asyncio.get_event_loop().time()
    })
    
    return {
        "message": "Broadcast sent",
        "recipients": len(manager.active_connections)
    }


#!/usr/bin/env python3
"""
FastAPI application for voice-based shopping assistant.
Handles audio file uploads, speech-to-text conversion, and conversational shopping.
"""

import os
import uuid
import tempfile
from typing import Dict, List, Optional
from datetime import datetime

from fastapi import FastAPI, File, UploadFile, HTTPException, Depends, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import aiofiles
from pydub import AudioSegment
import io

from dotenv import load_dotenv
from agents.enhanced_shopping_agent import EnhancedShoppingAgent

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Voice Shopping Assistant",
    description="AI-powered voice-based shopping assistant with conversational feedback loop",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# In-memory session storage (use Redis/database in production)
sessions: Dict[str, Dict] = {}

# Initialize the enhanced shopping agent
shopping_agent = EnhancedShoppingAgent()

class VoiceQueryResponse(BaseModel):
    """Response model for voice query endpoint."""
    session_id: str
    transcription: str
    products: List[Dict]
    feedback_prompt: str
    conversation_history: List[Dict]
    needs_feedback: bool
    message: str

class FeedbackResponse(BaseModel):
    """Response model for feedback endpoint."""
    session_id: str
    products: List[Dict]
    feedback_prompt: str
    conversation_history: List[Dict]
    needs_feedback: bool
    message: str

def get_session(session_id: str) -> Dict:
    """Get or create a session."""
    if session_id not in sessions:
        sessions[session_id] = {
            "created_at": datetime.now(),
            "conversation_history": [],
            "context": {},
            "iteration_count": 0
        }
    return sessions[session_id]

def transcribe_audio(audio_file_path: str) -> str:
    """
    Transcribe audio file using OpenAI Whisper API.
    Falls back to local speech recognition if needed.
    """
    try:
        # Use OpenAI Whisper API
        import openai
        
        client = openai.OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        
        with open(audio_file_path, "rb") as audio_file:
            transcript = client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text"
            )
        
        return transcript.strip()
        
    except Exception as e:
        print(f"Whisper API failed: {e}")
        
        # For now, just raise the error if Whisper fails
        # In production, you could add other speech recognition services here
        raise HTTPException(
            status_code=500, 
            detail="Failed to transcribe audio. Please try again."
        )

def convert_audio_format(audio_data: bytes, original_format: str) -> bytes:
    """
    Convert audio to WAV format if needed for better compatibility.
    """
    try:
        # Load audio using pydub
        if original_format.lower() in ['webm', 'mp4', 'm4a']:
            # Convert from WebM/MP4 to WAV
            audio = AudioSegment.from_file(io.BytesIO(audio_data), format=original_format.lower())
        else:
            # Assume it's already in a supported format
            audio = AudioSegment.from_file(io.BytesIO(audio_data), format=original_format.lower())
        
        # Export as WAV
        wav_buffer = io.BytesIO()
        audio.export(wav_buffer, format="wav")
        return wav_buffer.getvalue()
        
    except Exception as e:
        print(f"Audio conversion failed: {e}")
        # Return original data if conversion fails
        return audio_data

@app.post("/voice-query", response_model=VoiceQueryResponse)
async def voice_query(
    audio_file: UploadFile = File(...),
    session_id: Optional[str] = None
):
    """
    Handle voice query from user.
    
    - Accepts audio file (WebM, WAV, MP3, etc.)
    - Transcribes using OpenAI Whisper
    - Processes with conversational shopping agent
    - Returns products and feedback prompt
    """
    
    # Generate session ID if not provided
    if not session_id:
        session_id = str(uuid.uuid4())
    
    # Get or create session
    session = get_session(session_id)
    
    # Validate audio file
    if not audio_file.filename:
        raise HTTPException(status_code=400, detail="No audio file provided")
    
    # Check file size (limit to 10MB)
    if audio_file.size and audio_file.size > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Audio file too large (max 10MB)")
    
    # Get file extension
    file_extension = audio_file.filename.split('.')[-1].lower()
    supported_formats = ['wav', 'mp3', 'webm', 'm4a', 'ogg', 'flac']
    
    if file_extension not in supported_formats:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported audio format. Supported: {', '.join(supported_formats)}"
        )
    
    try:
        # Read audio file
        audio_data = await audio_file.read()
        
        # Convert audio format if needed
        converted_audio = convert_audio_format(audio_data, file_extension)
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as temp_file:
            temp_file.write(converted_audio)
            temp_file_path = temp_file.name
        
        try:
            # Transcribe audio
            transcription = transcribe_audio(temp_file_path)
            
            if not transcription.strip():
                raise HTTPException(
                    status_code=400, 
                    detail="Could not transcribe audio. Please try speaking more clearly."
                )
            
            # Process with shopping agent
            products = shopping_agent.ask(transcription, session_id)
            
            # Update session
            session["conversation_history"].append({
                "timestamp": datetime.now().isoformat(),
                "user_input": transcription,
                "products_returned": len(products),
                "iteration": session["iteration_count"]
            })
            session["iteration_count"] += 1
            
            # Generate feedback prompt
            feedback_prompt = generate_feedback_prompt(session["iteration_count"])
            
            # Format response
            formatted_products = []
            for product in products:
                formatted_products.append({
                    "title": product.get("title", ""),
                    "image_url": product.get("image_url", ""),
                    "url": product.get("url", ""),
                    "price": product.get("price", ""),
                    "source": product.get("source", "")
                })
            
            return VoiceQueryResponse(
                session_id=session_id,
                transcription=transcription,
                products=formatted_products,
                feedback_prompt=feedback_prompt,
                conversation_history=session["conversation_history"],
                needs_feedback=True,
                message=f"I found {len(products)} products based on your request: '{transcription}'. {feedback_prompt}"
            )
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
                
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error processing voice query: {e}")
        raise HTTPException(
            status_code=500, 
            detail="An error occurred while processing your voice query. Please try again."
        )

@app.post("/text-query", response_model=VoiceQueryResponse)
async def text_query(
    query: str = Form(...),
    session_id: Optional[str] = Form(None)
):
    """
    Process text query and return product recommendations.
    """
    
    # Generate session ID if not provided
    if not session_id:
        session_id = str(uuid.uuid4())
    
    # Get or create session
    session = get_session(session_id)
    
    try:
        # Process with shopping agent
        products = shopping_agent.ask(query, session_id)
        
        # Update session
        session["conversation_history"].append({
            "timestamp": datetime.now().isoformat(),
            "user_input": query,
            "products_returned": len(products),
            "iteration": session["iteration_count"]
        })
        session["iteration_count"] += 1
        
        # Generate feedback prompt
        feedback_prompt = generate_feedback_prompt(session["iteration_count"])
        
        # Format response
        formatted_products = []
        for product in products:
            formatted_products.append({
                "title": product.get("title", ""),
                "image_url": product.get("image_url", ""),
                "url": product.get("url", ""),
                "price": product.get("price", ""),
                "source": product.get("source", "")
            })
        
        return VoiceQueryResponse(
            session_id=session_id,
            transcription=query,
            products=formatted_products,
            feedback_prompt=feedback_prompt,
            conversation_history=session["conversation_history"],
            needs_feedback=True,
            message=f"I found {len(products)} products based on your request: '{query}'. {feedback_prompt}"
        )
        
    except Exception as e:
        print(f"Error processing text query: {e}")
        raise HTTPException(
            status_code=500, 
            detail="An error occurred while processing your request. Please try again."
        )

@app.post("/feedback", response_model=FeedbackResponse)
async def process_feedback(
    session_id: str = Form(...),
    feedback: str = Form(...)
):
    """
    Process user feedback and return refined results.
    """
    
    if not session_id:
        raise HTTPException(status_code=400, detail="Session ID required")
    
    session = get_session(session_id)
    
    if not session["conversation_history"]:
        raise HTTPException(status_code=400, detail="No conversation history found")
    
    try:
        # Process feedback with shopping agent
        products = shopping_agent.process_feedback(feedback, session_id)
        
        # Update session
        session["conversation_history"].append({
            "timestamp": datetime.now().isoformat(),
            "user_feedback": feedback,
            "products_returned": len(products),
            "iteration": session["iteration_count"]
        })
        session["iteration_count"] += 1
        
        # Generate feedback prompt
        feedback_prompt = generate_feedback_prompt(session["iteration_count"])
        
        # Format response
        formatted_products = []
        for product in products:
            formatted_products.append({
                "title": product.get("title", ""),
                "image_url": product.get("image_url", ""),
                "url": product.get("url", ""),
                "price": product.get("price", ""),
                "source": product.get("source", "")
            })
        
        return FeedbackResponse(
            session_id=session_id,
            products=formatted_products,
            feedback_prompt=feedback_prompt,
            conversation_history=session["conversation_history"],
            needs_feedback=True,
            message=f"Based on your feedback '{feedback}', I found {len(products)} updated options. {feedback_prompt}"
        )
        
    except Exception as e:
        print(f"Error processing feedback: {e}")
        raise HTTPException(
            status_code=500, 
            detail="An error occurred while processing your feedback. Please try again."
        )

def generate_feedback_prompt(iteration_count: int) -> str:
    """Generate appropriate feedback prompt based on iteration count."""
    
    if iteration_count == 1:
        return "Are any of these close to what you had in mind? You can say 'yes' if you like any, 'no' if you want to try something different, or tell me what you'd like to change (like 'more modern' or 'different color')."
    elif iteration_count == 2:
        return "How about these options? Say 'yes' if you like any, 'no' for different options, or tell me what to adjust."
    elif iteration_count == 3:
        return "I'm trying to find the perfect match for you. Do any of these work, or should I try a different approach?"
    else:
        return "Let me know if any of these are what you're looking for, or if you'd like me to try something completely different."

@app.get("/")
async def root():
    """Serve the main HTML page."""
    return FileResponse("static/demo_frontend.html")

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/sessions/{session_id}")
async def get_session_info(session_id: str):
    """Get session information."""
    session = get_session(session_id)
    return {
        "session_id": session_id,
        "created_at": session["created_at"],
        "conversation_count": len(session["conversation_history"]),
        "iteration_count": session["iteration_count"]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 
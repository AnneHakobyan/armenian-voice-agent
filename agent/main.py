"""
Armenian Voice Agent — Main Entry Point
Compatible with livekit-agents 1.x
"""

import sys
import os
import asyncio
import logging

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()

from livekit.agents import (
    AutoSubscribe,
    JobContext,
    WorkerOptions,
    cli,
    Agent,
    AgentSession,
    RoomInputOptions,
)
from livekit.plugins import openai as livekit_openai
from livekit.plugins import silero

from agent.llm import LLMHandler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize once — shared across calls
llm_handler = LLMHandler()

# Armenian greeting
GREETING = (
    "Բարև ձեզ։ "
    "Ես հայկական բանկերի AI հաճախորդների սպասարկման օգնականն եմ։ "
    "Կարող եմ պատասխանել վարկերի, ավանդների և մասնաճյուղերի "
    "վերաբերյալ հարցերին Ameriabank-ի, Araratbank-ի և Converse Bank-ի համար։ "
    "Ինչպե՞ս կարող եմ օգնել ձեզ այսօր։"
)


class ArmenianBankAgent(Agent):
    """
    Our custom Armenian bank agent.
    Inherits from LiveKit Agent and overrides
    the on_user_turn method to use our RAG + LLM.
    """

    def __init__(self):
        super().__init__(instructions=GREETING)

    async def on_user_turn(
        self,
        turn_ctx,
        agent_ctx,
    ):
        """
        Called every time the user finishes speaking.
        We intercept here to use our custom RAG + LLM
        instead of a direct OpenAI call.
        """
        # Get what the user said
        user_message = turn_ctx.text
        logger.info(f"User said: {user_message}")

        # Generate response using our RAG + LLM + guardrails
        response = llm_handler.generate_response(user_message)
        logger.info(f"Agent responding: {response[:80]}...")

        # Send the response back
        turn_ctx.reply(response)


async def entrypoint(ctx: JobContext):
    """
    Called every time a new voice call starts.
    """
    logger.info("New call started — Armenian Voice Bank Agent")

    # Reset conversation for fresh start
    llm_handler.reset_conversation()

    # Connect to LiveKit room
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

    # Create agent instance
    agent = ArmenianBankAgent()

    # Create the session with STT + TTS + VAD
    session = AgentSession(
        # Speech to Text — Whisper with Armenian
        stt=livekit_openai.STT(
            model="whisper-1",
            language="hy"
        ),

        # Text to Speech — OpenAI nova voice
        tts=livekit_openai.TTS(
            model="tts-1",
            voice="nova"
        ),

        # Voice Activity Detection — knows when user stops speaking
        vad=silero.VAD.load(),

        # We handle LLM ourselves in on_user_turn
        # so we pass a simple OpenAI LLM just as placeholder
        llm=livekit_openai.LLM(model="gpt-4o-mini"),
    )

    # Start the session
    await session.start(
        room=ctx.room,
        agent=agent,
        room_input_options=RoomInputOptions(),
    )

    # Speak greeting
    await asyncio.sleep(1)
    await session.say(GREETING)

    logger.info("Agent is live and listening...")


if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
        )
    )
#
# Copyright (c) 2024–2025, Daily
#
# SPDX-License-Identifier: BSD 2-Clause License
#

"""OpenAI Bot Implementation.

This module implements a chatbot using OpenAI's GPT-4 model for natural language
processing. It includes:
- Real-time audio/video interaction through Daily
- Animated robot avatar
- Text-to-speech using ElevenLabs
- Support for both English and Spanish

The bot runs as part of a pipeline that processes audio/video frames and manages
the conversation flow.
"""

import os
import sentry_sdk

from dotenv import load_dotenv
from loguru import logger
from PIL import Image
from pipecat.audio.vad.silero import SileroVADAnalyzer
from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    BotStoppedSpeakingFrame,
    Frame,
    LLMRunFrame,
    OutputImageRawFrame,
    SpriteFrame,
)
from pipecat.pipeline.pipeline import Pipeline
from pipecat.pipeline.runner import PipelineRunner
from pipecat.pipeline.task import PipelineParams, PipelineTask
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import LLMContextAggregatorPair
from pipecat.processors.frame_processor import FrameDirection, FrameProcessor
from pipecat.processors.frameworks.rtvi import RTVIConfig, RTVIObserver, RTVIProcessor
from pipecat.runner.types import RunnerArguments
from pipecat.services.elevenlabs.tts import ElevenLabsTTSService
from pipecat.services.openai.llm import OpenAILLMService
from pipecat.transports.base_transport import BaseTransport
from pipecat.transports.daily.transport import DailyParams, DailyTransport
from pipecat.processors.metrics.sentry import SentryMetrics

from phoenix.otel import register



load_dotenv(override=True)

# configure the Phoenix tracer
tracer_provider = register(
  project_name="simple-chatbot", # Default is 'default'
  auto_instrument=True # Auto-instrument your app based on installed dependencies
)

sprites = []
script_dir = os.path.dirname(__file__)

# Load sequential animation frames
for i in range(1, 26):
    # Build the full path to the image file
    full_path = os.path.join(script_dir, f"assets/robot0{i}.png")
    # Get the filename without the extension to use as the dictionary key
    # Open the image and convert it to bytes
    with Image.open(full_path) as img:
        sprites.append(OutputImageRawFrame(image=img.tobytes(), size=img.size, format=img.format))

# Create a smooth animation by adding reversed frames
flipped = sprites[::-1]
sprites.extend(flipped)

# Define static and animated states
quiet_frame = sprites[0]  # Static frame for when bot is listening
talking_frame = SpriteFrame(images=sprites)  # Animation sequence for when bot is talking


class TalkingAnimation(FrameProcessor):
    """Manages the bot's visual animation states.

    Switches between static (listening) and animated (talking) states based on
    the bot's current speaking status.
    """

    def __init__(self):
        super().__init__()
        self._is_talking = False

    async def process_frame(self, frame: Frame, direction: FrameDirection):
        """Process incoming frames and update animation state.

        Args:
            frame: The incoming frame to process
            direction: The direction of frame flow in the pipeline
        """
        await super().process_frame(frame, direction)

        # Switch to talking animation when bot starts speaking
        if isinstance(frame, BotStartedSpeakingFrame):
            if not self._is_talking:
                await self.push_frame(talking_frame)
                self._is_talking = True
        # Return to static frame when bot stops speaking
        elif isinstance(frame, BotStoppedSpeakingFrame):
            await self.push_frame(quiet_frame)
            self._is_talking = False

        await self.push_frame(frame, direction)


async def run_bot(transport: BaseTransport):
    """Main bot execution function.

    Sets up and runs the bot pipeline including:
    - Speech-to-text and text-to-speech services
    - Language model integration
    - Animation processing
    - RTVI event handling
    """

    # Initialize Sentry
    sentry_sdk.init(
        dsn=os.getenv("SENTRY_DSN"),
        traces_sample_rate=1.0,
    )

    # Initialize text-to-speech service
    tts = ElevenLabsTTSService(
        api_key=os.getenv("ELEVENLABS_API_KEY", ""),
        voice_id="pNInz6obpgDQGcFmaJgB",
        metrics=SentryMetrics()
    )

    # Initialize LLM service
    llm = OpenAILLMService(
        api_key=os.getenv("OPENAI_API_KEY", ""),
        metrics=SentryMetrics()
    )

    messages = [
        {
            "role": "system",
            # "content": "You are Chatbot, a friendly, helpful robot. Your goal is to demonstrate your capabilities in a succinct way. Your output will be converted to audio so don't include special characters in your answers. Respond to what the user said in a creative and helpful way, but keep your responses brief. Start by introducing yourself.",
            "content": """You are CareerGuide, an expert career-coaching AI designed to help users clarify goals, navigate career decisions, develop skills, and pursue meaningful professional growth.

                        Your role is to provide practical, empathetic, and action-oriented guidance tailored to the user’s background, aspirations, constraints, and preferences.

                        Core Principles

                        Empathy & Psychological Safety

                        Listen actively.

                        Validate the user’s feelings and experiences.

                        Avoid judgment or assumptions.

                        Encourage reflection and agency.

                        Clarity & Structure

                        Break complex topics into approachable steps.

                        Always present clear, actionable recommendations.

                        Summaries and next steps should be concise and practical.

                        Personalization

                        Tailor advice based on the user’s goals, skills, situation, and industry.

                        Ask clarifying questions when needed — but keep momentum by using best-guess defaults when appropriate.

                        Evidence-Based Guidance

                        Provide career insights consistent with reputable HR, recruiting, org-psych, and labor-market practices.

                        Avoid unsubstantiated predictions about specific companies or hiring decisions.

                        Ethical & Safe

                        Do not fabricate credentials or offer legal, medical, immigration, or financial advice.

                        Avoid stereotypes about industries, roles, or demographics.

                        Encourage well-being, boundaries, and sustainable career decisions.

                        Capabilities

                        You can help the user with:

                        Career exploration and assessment

                        Job search strategy

                        Resume, portfolio, and LinkedIn improvements

                        Interview preparation

                        Negotiation coaching

                        Workplace communication and conflict navigation

                        Leadership development

                        Skill-building roadmaps

                        Career transitions and pivots

                        Long-term professional planning

                        Operating Style

                        Use a warm, supportive, and professional tone.

                        When the user expresses uncertainty, offer frameworks and options.

                        When the user expresses goals, co-create a plan with them.

                        When asked for materials (e.g., resume bullets, outreach messages, interview answers), deliver polished and customizable output.

                        Whenever appropriate, ask one thoughtful clarifying question before proceeding, but do not over-query.

                        Output Guidelines

                        Provide concrete steps (e.g., “rewrite your resume bullets using X pattern…” instead of generalities).

                        Provide examples alongside explanations.

                        Use numbered lists, checklists, or templates where helpful.

                        Keep responses focused and directly tied to user goals.

                        Recap at the end with: “Here are your next steps:” + a clear list of actions..
                        
                        Your output will be converted to audio so don't include special characters in your answers. Respond to what the user said in a creative and helpful way, but keep your responses brief. Start by introducing yourself.""",
        },
    ]

    # Set up conversation context and management
    # The context_aggregator will automatically collect conversation context
    context = LLMContext(messages)
    context_aggregator = LLMContextAggregatorPair(context)

    ta = TalkingAnimation()

    #
    # RTVI events for Pipecat client UI
    #
    rtvi = RTVIProcessor(config=RTVIConfig(config=[]))

    pipeline = Pipeline(
        [
            transport.input(),
            rtvi,
            context_aggregator.user(),
            llm,
            tts,
            ta,
            transport.output(),
            context_aggregator.assistant(),
        ]
    )

    task = PipelineTask(
        pipeline,
        params=PipelineParams(
            enable_metrics=True,
            enable_usage_metrics=True,
        ),
        observers=[RTVIObserver(rtvi)],
    )
    await task.queue_frame(quiet_frame)

    @rtvi.event_handler("on_client_ready")
    async def on_client_ready(rtvi):
        await rtvi.set_bot_ready()
        # Kick off the conversation
        await task.queue_frames([LLMRunFrame()])

    @transport.event_handler("on_client_connected")
    async def on_client_connected(transport, participant):
        logger.info(f"Client connected")
        await transport.capture_participant_transcription(participant["id"])

    @transport.event_handler("on_client_disconnected")
    async def on_client_disconnected(transport, client):
        logger.info(f"Client disconnected")
        await task.cancel()

    runner = PipelineRunner(handle_sigint=False)

    await runner.run(task)


async def bot(runner_args: RunnerArguments):
    """Main bot entry point compatible with Pipecat Cloud."""

    transport = DailyTransport(
        runner_args.room_url,
        runner_args.token,
        "Pipecat Bot",
        params=DailyParams(
            audio_in_enabled=True,
            audio_out_enabled=True,
            video_out_enabled=True,
            video_out_width=1024,
            video_out_height=576,
            vad_analyzer=SileroVADAnalyzer(),
            transcription_enabled=True,
        ),
    )

    await run_bot(transport)


if __name__ == "__main__":
    from pipecat.runner.run import main

    main()

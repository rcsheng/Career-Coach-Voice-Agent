# Career Coach Chatbot

I have created a Career Coach chatbot that works with OpenAI or Gemini Live by adapting the original Simple Chatbot template provided by Pipecat AI template.

## Key changes:
- System prompt: I changed the prompt used by the AI to give it specific guidance to act as a career coach
- Evaluation framework: I also installed and have running locally Arize Phoenix (https://arize.com/docs/phoenix) where I can trace through messages with the LLM
- Sentry Monitoring: Specific to voice, I installed Sentry to trace things like Time-to-first-byte and processing times, which is crucial for monitoring voice agent performance

## Demo video: 

https://youtu.be/Bo6gIbmhnQk

## Arize from Phoenix AI:

Useful for tracing through conversations between user and LLM. Data can be used then for evaluation purposes, along with experimentation to test out performance of different prompts or models.

<img src="phoenix-arize.png" width="420px">

## Sentry Traces:

Useful for understanding detailed traces and aggregating to understand average performance across voice pipelines

<img src="sentry-traces.png" width="420px">


# Original Simple Chatbot Instructions Below

<img src="image.png" width="420px">

This repository demonstrates a simple AI chatbot with real-time audio/video interaction, implemented using different client and server options. The bot server supports multiple AI backends, and you can connect to it using five different client approaches.

## Two Bot Options

1. **OpenAI Bot**

   - Uses gpt-4o for conversation
   - Requires OpenAI API key

2. **Gemini Bot**
   - Uses Google's Gemini Live model
   - Requires Gemini API key

## Six Client Options

1. **Daily Prebuilt** (Simplest)

   - Direct connection through a Daily Prebuilt room
   - For demo purposes only; handy for quick testing

2. **JavaScript**

   - Basic implementation using [Pipecat JavaScript SDK](https://docs.pipecat.ai/client/js/introduction)
   - No framework dependencies
   - Good for learning the fundamentals

3. **React**

   - Basic impelmentation using [Pipecat React SDK](https://docs.pipecat.ai/client/react/introduction)
   - Demonstrates the basic client principles with Pipecat React

4. **React Native**

   - Basic impelmentation using [Pipecat React Native SDK](https://docs.pipecat.ai/client/react-native/introduction)
   - Demonstrates the basic client principles with Pipecat React Native

5. **Android**

   - Basic implementation using [Pipecat Android SDK](https://docs.pipecat.ai/client/android/introduction)
   - Demonstrates the basic client principles with Pipecat Android

6. **iOS**
   - Basic implementation using [Pipecat iOS SDK](https://docs.pipecat.ai/client/ios/introduction)
   - Demonstrates the basic client principles with Pipecat iOS

## Quick Start

### First, start the bot server:

Follow the instructions in the [server directory](server/).

### Next, connect using your preferred client app:

- [Android Guide](client/android/README.md)
- [iOS Guide](client/ios/README.md)
- [Daily Prebuilt](client/prebuilt/README.md)
- [JavaScript Guide](client/javascript/README.md)
- [React Guide](client/react/README.md)

## Important Note

The bot server must be running for any of the client implementations to work. Start the server first before trying any of the client apps.

## Requirements

- Python 3.10+
- Node.js 16+ (for JavaScript and React implementations)
- Daily API key
- OpenAI API key (for OpenAI bot)
- Gemini API key (for Gemini bot)
- ElevenLabs API key
- Modern web browser with WebRTC support

## Project Structure

```
simple-chatbot/
├── server/              # Bot server implementation
│   ├── assets.py        # Sprite images
│   ├── bot-openai.py    # OpenAI bot implementation
│   ├── bot-gemini.py    # Gemini bot implementation
│   ├── env.example      # Env variable example
│   ├── README.md        # More specific server setup instructions
│   └── requirements.txt
└── client/              # Client implementations
    ├── android/         # Daily Android connection
    ├── ios/             # Daily iOS connection
    ├── javascript/      # Daily JavaScript connection
    ├── prebuilt/        # Pipecat Prebuilt client
    ├── react/           # Pipecat React client
    └── react-native/    # Pipecat React Native client
```
# simple-chatbot

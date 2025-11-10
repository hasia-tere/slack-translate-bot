from dotenv import load_dotenv
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
import os

load_dotenv()

bot_token = os.getenv("SLACK_BOT_TOKEN")
app_token = os.getenv("SLACK_APP_TOKEN")

if not bot_token or not app_token:
    raise ValueError("SLACK_BOT_TOKEN and SLACK_APP_TOKEN must be set")

app = App(token=bot_token)

@app.event("app_mention")
def handle_hello(body, say):
    event = body["event"]
    prompt = "You are a helpful translation assistant. If the message is in a foreign language,translate messages accurately to English. If it's in English, translate it to Korean. Only respond with the translated message, no other text and remove @slack-translate-bot'. Format your reponse nicely for a Slack message."
    message = event["text"]
    thread_ts = event.get("thread_ts", event["ts"])

    model = ChatOpenAI(model="gpt-4o-mini")
    agent = create_agent(model, tools=[])
    
    response = agent.invoke({"messages": [{"role": "user", "content": prompt + "\n\n" + message}]})
    text = response["messages"][-1].content

    say(text=text, thread_ts=thread_ts)

if __name__ == "__main__":
    handler = SocketModeHandler(app, app_token)
    handler.start()
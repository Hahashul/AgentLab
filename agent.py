"""AgentLab agent: direct LLM answer vs tool-using agent."""
import os
import time

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_groq import ChatGroq

import tools

load_dotenv()
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")


@tool
def calculator(expression: str) -> dict:
    """Evaluate arithmetic such as '(2+3)*4'. Use ** for powers."""
    return tools.calculator(expression)


@tool
def unit_converter(value: float, from_unit: str, to_unit: str) -> dict:
    """Convert length (m, km, cm, mm, mile, ft, inch) or mass (kg, g, lb)."""
    return tools.unit_converter(value, from_unit, to_unit)


@tool
def csv_summary(filename: str, column: str) -> dict:
    """Stats for a numeric column. Files: students.csv (name, marks, attendance)."""
    return tools.csv_summary(filename, column)


def run(task: str, use_tools: bool = True, require: bool = False) -> dict:
    llm = ChatGroq(model=MODEL, temperature=0)
    agent = create_agent(llm, [calculator, unit_converter, csv_summary] if use_tools else [],
                         system_prompt="Always use the tools for any calculation, conversion or file data. Never compute yourself." if require else None)
    start = time.time()
    messages = agent.invoke({"messages": [("user", task)]},
                            {"recursion_limit": 12})["messages"]
    return {
        "answer": messages[-1].content,
        "tool_calls": [{"tool": c["name"], "args": c["args"]}
                       for m in messages for c in getattr(m, "tool_calls", [])],
        "tool_results": [m.content for m in messages if m.type == "tool"],
        "tokens": sum((getattr(m, "usage_metadata", None) or {}).get("total_tokens", 0)
                      for m in messages),
        "seconds": round(time.time() - start, 2),
    }


if __name__ == "__main__":
    task = "What is 384*27? Also convert 5 km to miles."
    print("DIRECT:", run(task, use_tools=False))
    print("AGENT:", run(task))
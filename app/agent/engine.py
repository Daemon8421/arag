# /app/agent/engine.py
# ReAct (Reasoning and Acting) 智能体的核心引擎 - 基于 LangChain 重构

from typing import List
# from langchain.agents import AgentExecutor, create_react_agent
# from langchain.tools import StructuredTool
from langchain_openai import ChatOpenAI
# from langchain import hub
# from langchain_classic import hub
from langchain_core.prompts import ChatPromptTemplate
from langchain_classic.agents import AgentExecutor, create_react_agent, create_structured_chat_agent
from langchain_classic.tools import StructuredTool

# 从我们的工具箱中导入所有工具函数
from .toolbox import calculator, search, trend_analyzer
import config

# 主要职责:
# 1. 使用 LangChain 框架来驱动 ReAct Agent。
# 2. 初始化 LLM 模型。
# 3. 将我们自定义的 Python 函数（工具）封装成 LangChain `Tool` 对象。
# 4. 从 LangChain Hub 加载标准 ReAct 提示词模板。
# 5. 创建 Agent 执行器（AgentExecutor），它将负责运行整个 ReAct 循环。


class ReActEngine:
    """
    ReAct Engine (LangChain based)
    """

    def __init__(self, llm_provider=None):
        """
        初始化 LangChain ReAct 引擎。
        llm_provider: 允许在测试时注入一个假的 LLM
        """
        # 1. 初始化 LLM
        if llm_provider:
            self.llm = llm_provider
        else:
            # 温度设为0，以获得更稳定、更具确定性的输出
            self.llm = ChatOpenAI(model=config.LLM_MODEL_NAME,
                                  temperature=0.2,
                                  api_key=config.LLM_API_KEY,
                                  base_url=config.LLM_API_BASE,
                                  request_timeout=60) # 设置60秒的请求超时

        # 2. 定义工具列表
        # 使用 StructuredTool.from_function 可以更好地处理具有多个参数的工具。
        # 它会自动根据函数的签名和 docstring 创建工具。
        self.tools: List[StructuredTool] = [
            StructuredTool.from_function(
                func=search.hybrid_search,
                name="hybrid_search",
            ),
            StructuredTool.from_function(
                func=calculator.calculate,
                name="calculator",
            ),
            StructuredTool.from_function(
                func=trend_analyzer.analyze_trend,
                name="trend_analyzer",
            ),
        ]

        # 3. 从 LangChain Hub 获取 ReAct 提示词模板 - 已被本地化替代
        # prompt_template = hub.pull("hwchase17/structured-chat-agent")
        # 使用用户提供的、更健壮的官方提示词模板
        prompt_template = ChatPromptTemplate.from_messages([
            ("system",
             """Respond to the human as helpfully and accurately as possible. You have access to the following tools:

{tools}

Use a json blob to specify a tool by providing an action key (tool name) and an action_input key (tool input).

Valid "action" values: "Final Answer" or {tool_names}

Provide only ONE action per $JSON_BLOB, as shown:

```
{{
  "action": $TOOL_NAME,
  "action_input": $INPUT
}}
```

Follow this format:

Question: input question to answer
Thought: consider previous and subsequent steps
Action:
```
$JSON_BLOB
```
Observation: action result
... (repeat Thought/Action/Observation N times)
Thought: I know what to respond
Action:
```
{{
  "action": "Final Answer",
  "action_input": "Final response to human"
}}

Begin! Reminder to ALWAYS respond with a valid json blob of a single action. Use tools if necessary. Respond directly if appropriate. Format is Action:```$JSON_BLOB```then Observation"""
             ),
            ("human", "{input}\n\n{agent_scratchpad}"),
        ])

        # 4. 创建 Agent
        # 这个函数将 LLM, 工具列表, 提示词模板粘合在一起
        # agent = create_react_agent(self.llm, self.tools, prompt_template)
        agent = create_structured_chat_agent(self.llm, self.tools,
                                             prompt_template)

        # 5. 创建 Agent 执行器
        # 这是实际运行 Agent 的对象
        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,  # 设置为 True，可以在控制台看到完整的思考过程
            handle_parsing_errors=True,  # 处理LLM输出格式错误的情况
            max_iterations=5  # 增加最大迭代次数限制，防止无限循环
        )

    def run(self, query: str) -> str:
        """
        使用 LangChain Agent Executor 运行查询。

        Args:
            query: 用户的初始问题。

        Returns:
            最终的答案字符串。
        """
        response = self.agent_executor.invoke({"input": query})

        # AgentExecutor 的返回是一个字典，答案在 'output' 键中
        return response.get('output', 'No output found.')


# 这是一个可以直接运行本文件进行测试的示例
if __name__ == '__main__':
    # 在运行前，请确保你已经在 config.py 或环境变量中设置了 LLM_API_KEY
    if not config.LLM_API_KEY or "Your_API_Key" in config.LLM_API_KEY:
        print("请先在 config.py 文件中设置你的 LLM_API_KEY。")
    else:
        engine = ReActEngine()
        # 使用 PRD 中的经典用例进行测试
        test_query = "请帮我分析英伟达(NVDA) 2023财年Q1到Q4的数据中心业务营收趋势，并结合财报说明主要驱动力。"
        final_answer = engine.run(test_query)
        print("=" * 50)
        print(f"最终答案:\n{final_answer}")
        print("=" * 50)

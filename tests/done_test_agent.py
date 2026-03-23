# /tests/test_agent.py
# 针对 app/agent 模块的单元测试和集成测试（已适配 LangChain）。
# 使用 pytest 框架。

import pytest
from langchain_community.llms.fake import FakeListLLM

from app.agent.toolbox import calculator, trend_analyzer
from app.agent.engine import ReActEngine

# =========== 1. Toolbox Unit Tests (依然有效) ===========


def test_calculator_basic_ops():
    """测试计算器的基本运算"""
    assert calculator.calculate("1 + 2") == 3.0
    assert calculator.calculate("10 - 5.5") == 4.5
    assert calculator.calculate("2 * 3.5") == 7.0
    assert calculator.calculate("10 / 4") == 2.5


def test_calculator_with_parentheses():
    """测试计算器的括号优先级"""
    assert calculator.calculate("(1 + 2) * 3") == 9.0
    assert calculator.calculate("10 / (2 + 3)") == 2.0
    assert calculator.calculate("10 - (5 - 2)") == 7.0


def test_trend_analyzer_yoy():
    """测试趋势分析器的 YoY 计算"""
    series = [100, 120, 150]
    expected = "Year-on-Year growth rates are: [20.00%, 25.00%]"
    assert trend_analyzer.analyze_trend(series, 'YoY') == expected


def test_trend_analyzer_cagr():
    """测试趋势分析器的 CAGR 计算"""
    series = [100, 120, 150, 200]
    expected = "Compound Annual Growth Rate (CAGR) over 3 periods is 25.99%"
    assert trend_analyzer.analyze_trend(series, 'CAGR') == expected


# =========== 2. LangChain Engine Integration Test (修正后) ===========


def test_langchain_react_engine_full_run():
    """
    测试重构后的 LangChain ReAct 引擎的完整运行流程。
    我们使用 FakeListLLM 来模拟一个可控的、多步的 LLM 响应。
    """
    # 1. 使用 Python 的多行字符串 (triple quotes) 预设响应，避免繁琐的转义符号
    responses = [
        # 第一次调用: LLM 决定使用搜索工具
        """Thought: 我需要找到英伟达2023年的数据中心营收数据。我应该使用 hybrid_search 工具。
Action:
```json
{
  "action": "hybrid_search",
  "action_input": {
    "query": "英伟达 2023 数据中心 营收"
  }
}
```""",

        # 第二次调用: LLM 看到搜索结果后，决定使用趋势分析工具
        """Thought: 我已经获得了 Q1 到 Q4 的营收数据 [4.28B, 10.32B, 14.51B, 18.40B]。现在我需要计算它们的增长趋势。我应该使用 trend_analyzer 工具。
Action:
```json
{
  "action": "trend_analyzer",
  "action_input": {
    "data_series": [4.28, 10.32, 14.51, 18.40],
    "analysis_type": "YoY"
  }
}
```""",

        # 第三次调用: LLM 看到分析结果后，组织最终答案
        """Thought: 我已经获得了营收数据和趋势分析结果 'Year-on-Year growth rates are: [141.03%, 40.60%, 26.81%]'。现在我可以总结并给出最终答案了。
Action:
```json
{
  "action": "Final Answer",
  "action_input": "根据财报，英伟达2023年数据中心业务营收呈现爆发式增长，季度环比增速分别约为141.03%, 40.60%和26.81%。"
}
```"""
    ]

    # 2. 初始化一个假的 LLM，它会按顺序返回我们预设的响应
    fake_llm = FakeListLLM(responses=responses)

    # 3. 初始化引擎，并注入这个假的 LLM
    engine = ReActEngine(llm_provider=fake_llm)

    # 4. 定义用户查询
    query = "分析英伟达2023年数据中心业务的营收趋势"

    # 5. 运行引擎
    final_answer = engine.run(query)

    # 6. 验证最终答案是否和我们预设的最后一步一致
    expected_answer = "根据财报，英伟达2023年数据中心业务营收呈现爆发式增长，季度环比增速分别约为141.03%, 40.60%和26.81%。"
    assert final_answer == expected_answer

    print(f"\n--- LangChain Engine Test Passed ---")
    print(f"Final Answer Received: {final_answer}")
    print("------------------------------------")

# /app/agent/toolbox/__init__.py
# 这个文件使得 `toolbox` 目录成为一个 Python 子包 (subpackage)。
# 同时，它也可以用来定义该工具箱对外暴露的接口。

# 例如，可以创建一个工具注册表
# from . import calculator, search, trend_analyzer
#
# available_tools = {
#     "calculator": calculator.run,
#     "hybrid_search": search.run,
#     "trend_analysis": trend_analyzer.run,
# }

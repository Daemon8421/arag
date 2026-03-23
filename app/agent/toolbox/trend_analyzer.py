# /app/agent/toolbox/trend_analyzer.py
# 趋势与模型分析工具。

from typing import List

# 主要职责:
# 1. 提供一个或多个函数，用于对时间序列数据进行分析。
# 2. 接收一个数据序列（如 `[100, 120, 150, 200]`）和分析类型（如 `'CAGR'`, `'YoY'`）。
# 3. 实现复合增长率（CAGR）、同比增长率（YoY）等常用财经分析算法。
# 4. 将计算出的分析结果返回给 Agent。

def analyze_trend(data_series: List[float], analysis_type: str) -> str:
    """
    对一个时间序列数据进行趋势分析。
    当你需要计算一组数字的增长趋势时，应使用此工具。

    Args:
        data_series (List[float]): 一个包含至少两个数字的时间序列列表。例如：[100, 120, 150, 200]。
        analysis_type (str): 要执行的分析类型。支持的值为 'YoY'（计算连续值之间的同比增长率）或 'CAGR'（计算复合年均增长率）。
    """
    if not isinstance(data_series, list) or len(data_series) < 2:
        return "Error: data_series must be a list with at least two numbers."

    analysis_type = analysis_type.upper()

    if analysis_type == 'YOY':
        # 计算每两个连续数据点之间的同比增长率
        growth_rates = []
        for i in range(len(data_series) - 1):
            start_value = data_series[i]
            end_value = data_series[i+1]
            if start_value == 0:
                growth = float('inf') if end_value > 0 else 0
            else:
                growth = ((end_value - start_value) / start_value) * 100
            growth_rates.append(f"{growth:.2f}%")
        return f"Year-on-Year growth rates are: [{', '.join(growth_rates)}]"

    elif analysis_type == 'CAGR':
        # 计算复合年均增长率
        start_value = data_series[0]
        end_value = data_series[-1]
        num_periods = len(data_series) - 1
        
        if start_value <= 0:
            return "Error: Cannot calculate CAGR with a non-positive starting value."

        cagr = ((end_value / start_value) ** (1 / num_periods) - 1) * 100
        return f"Compound Annual Growth Rate (CAGR) over {num_periods} periods is {cagr:.2f}%"

    else:
        return f"Error: Unsupported analysis_type '{analysis_type}'. Supported types are 'YoY', 'CAGR'."

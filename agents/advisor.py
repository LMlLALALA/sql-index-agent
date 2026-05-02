import json
import re
from config import OLLAMA_MODEL, USE_MOCK_LLM
import ollama

class IndexAdvisor:
    def __init__(self):
        self.model = OLLAMA_MODEL
        self.use_mock = USE_MOCK_LLM

    def generate_advice(self, slow_sql: str, schema_info: dict) -> dict:
        if self.use_mock:
            return self._mock_advice(slow_sql)
        else:
            return self._llm_advice(slow_sql, schema_info)

    def _llm_advice(self, slow_sql, schema_info):
        prompt = f"""
你是一个数据库索引专家。请按以下思维链步骤分析SQL并给出建议：
1. 提取WHERE/JOIN/GROUP BY/ORDER BY中的列
2. 分析这些列的基数（选择性），高选择性列适合索引，低选择性列不适合
3. 检查现有索引是否已覆盖
4. 决定单列或复合索引，并确定列顺序
5. 给出预估性能提升百分比

Schema信息（JSON）：
{json.dumps(schema_info, indent=2)}

慢SQL：{slow_sql}

输出必须是JSON格式：
{{
    "analysis": "简短分析",
    "recommended_index": "CREATE INDEX ...",
    "sql_rewrite_suggestion": "改写建议（若无则空字符串）",
    "estimated_improvement": "预估提升百分比，如80%"
}}
"""
        try:
            response = ollama.chat(model=self.model, messages=[{'role': 'user', 'content': prompt}])
            content = response['message']['content']
            json_match = re.search(r'\{.*\}', content, re.DOTALL)
            if json_match:
                return json.loads(json_match.group(0))
            else:
                return {"error": "LLM输出不是JSON", "raw": content}
        except Exception as e:
            return self._mock_advice(slow_sql, error=str(e))

    def _mock_advice(self, slow_sql, error=None):
        # 基于简单规则模拟
        sql_lower = slow_sql.lower()
        if "where" in sql_lower and "customer_id" in sql_lower and "status" in sql_lower:
            return {
                "analysis": "WHERE条件包含customer_id(高基数)和status(低基数)，建议复合索引",
                "recommended_index": "CREATE INDEX idx_orders_cust_status ON orders(customer_id, status);",
                "sql_rewrite_suggestion": "",
                "estimated_improvement": "95%"
            }
        elif "group by" in sql_lower:
            return {
                "analysis": "GROUP BY customer_id 需要排序，建议索引(customer_id, amount)覆盖查询",
                "recommended_index": "CREATE INDEX idx_orders_cust_amount ON orders(customer_id, amount);",
                "sql_rewrite_suggestion": "",
                "estimated_improvement": "70%"
            }
        else:
            return {
                "analysis": "建议检查JOIN字段是否有索引",
                "recommended_index": "CREATE INDEX idx_orders_customer_id ON orders(customer_id);",
                "sql_rewrite_suggestion": "",
                "estimated_improvement": "50%"
            }
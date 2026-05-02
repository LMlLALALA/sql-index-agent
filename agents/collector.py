import pandas as pd
from sqlalchemy import inspect

class SlowQueryCollector:
    def __init__(self, engine):
        self.engine = engine

    def collect_from_log(self, limit=5):
        """从慢查询日志表获取，若无则返回内置示例"""
        try:
            df = pd.read_sql(
                f"SELECT sql_text FROM slow_query_log ORDER BY duration_ms DESC LIMIT {limit}",
                self.engine
            )
            return df['sql_text'].tolist()
        except Exception:
            # 演示用的慢查询样例
            return [
                "SELECT * FROM orders WHERE customer_id = 12345 AND status = 'pending'",
                "SELECT customer_id, SUM(amount) AS total FROM orders GROUP BY customer_id ORDER BY total DESC",
                "SELECT o.id, c.name FROM orders o LEFT JOIN customers c ON o.customer_id = c.id WHERE o.created_at > '2025-01-01'"
            ][:limit]
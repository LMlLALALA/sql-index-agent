import pandas as pd
from sqlalchemy import inspect

class SchemaAnalyzer:
    def __init__(self, engine):
        self.engine = engine
        self.inspector = inspect(engine)

    def analyze(self):
        schema = {}
        for table in self.inspector.get_table_names():
            columns = self.inspector.get_columns(table)
            indexes = self.inspector.get_indexes(table)
            # 行数估算
            row_count = pd.read_sql(f"SELECT COUNT(*) as cnt FROM {table}", self.engine).iloc[0]['cnt']
            # 列统计（基于前1000行采样）
            sample = pd.read_sql(f"SELECT * FROM {table} LIMIT 1000", self.engine)
            col_stats = {}
            for col in columns:
                col_name = col['name']
                if col_name in sample.columns:
                    distinct = sample[col_name].nunique()
                    selectivity = distinct / max(row_count, 1)
                    col_stats[col_name] = {
                        'type': str(col['type']),
                        'nullable': col['nullable'],
                        'distinct_approx': distinct,
                        'selectivity': selectivity
                    }
            schema[table] = {
                'row_count': row_count,
                'columns': col_stats,
                'indexes': [idx['column_names'] for idx in indexes]
            }
        return schema
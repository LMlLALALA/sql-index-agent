import re
import sqlite3
from sqlalchemy import text, inspect

class IndexValidator:
    def __init__(self, main_engine, shadow_engine):
        self.main_engine = main_engine
        self.shadow_engine = shadow_engine

    def validate(self, sql: str, index_ddl: str, schema_info: dict) -> dict:
        tables = self._extract_tables(sql)
        self._clone_tables(tables)

        plan_before = self._explain_query(self.shadow_engine, sql)
        if index_ddl and not index_ddl.startswith("ERROR"):
            try:
                with self.shadow_engine.connect() as conn:
                    conn.execute(text(index_ddl))
                    conn.commit()
            except Exception as e:
                return {"error": f"索引创建失败: {e}", "plan_before": plan_before}
        plan_after = self._explain_query(self.shadow_engine, sql)
        return {
            "plan_before": plan_before,
            "plan_after": plan_after,
            "improved": plan_before != plan_after,
            "index_ddl": index_ddl
        }

    def _extract_tables(self, sql: str):
        # 简单提取，生产环境建议用sqlparse
        return list(set(re.findall(r'(?:FROM|JOIN)\s+(\w+)', sql, re.IGNORECASE)))

    def _clone_tables(self, tables):
        """复制表结构和数据到影子库（SQLite专用）"""
        main_url = str(self.main_engine.url)
        shadow_url = str(self.shadow_engine.url)
        
        with sqlite3.connect(main_url.replace('sqlite:///', '')) as src:
            with sqlite3.connect(shadow_url.replace('sqlite:///', '')) as dst:
                src_cur = src.cursor()
                dst_cur = dst.cursor()
                
                for table in tables:
                    src_cur.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}'")
                    row = src_cur.fetchone()
                    if row and row[0]:
                        dst_cur.execute(f"DROP TABLE IF EXISTS {table}")
                        dst_cur.execute(row[0])
                        
                        src_cur.execute(f"SELECT * FROM {table}")
                        data = src_cur.fetchall()
                        
                        if data:
                            cols = [col['name'] for col in inspect(self.main_engine).get_columns(table)]
                            placeholders = ','.join(['?' for _ in cols])
                            dst_cur.executemany(f"INSERT INTO {table} VALUES ({placeholders})", data)
                        
                        dst.commit()

    def _explain_query(self, engine, sql: str):
        try:
            with engine.connect() as conn:
                result = conn.execute(text(f"EXPLAIN QUERY PLAN {sql}"))
                return "\n".join(str(row) for row in result.fetchall())
        except Exception as e:
            return f"EXPLAIN失败: {e}"
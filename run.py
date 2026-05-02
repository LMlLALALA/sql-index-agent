#!/usr/bin/env python3
"""主入口：编排多Agent协作"""
import sys
import json
from pathlib import Path

from config import DB_PATH, SHADOW_DB_PATH
from utils.db_helper import init_test_database
from agents.collector import SlowQueryCollector
from agents.schema_analyzer import SchemaAnalyzer
from agents.advisor import IndexAdvisor
from agents.validator import IndexValidator
from sqlalchemy import create_engine

class IndexOptimizationAgent:
    def __init__(self, db_path: str, shadow_db_path: str):
        self.main_engine = create_engine(f"sqlite:///{db_path}")
        self.shadow_engine = create_engine(f"sqlite:///{shadow_db_path}")
        self.collector = SlowQueryCollector(self.main_engine)
        self.analyzer = SchemaAnalyzer(self.main_engine)
        self.advisor = IndexAdvisor()
        self.validator = IndexValidator(self.main_engine, self.shadow_engine)

    def run(self):
        print("[Agent] 启动智能索引优化流程...")
        # 1. 采集慢SQL
        slow_sqls = self.collector.collect_from_log(limit=2)
        if not slow_sqls:
            print("[Agent] 未采集到慢SQL，退出")
            return

        # 2. 分析Schema
        schema_info = self.analyzer.analyze()
        print(f"[Agent] Schema分析完成，涉及表: {list(schema_info.keys())}")

        results = []
        for sql in slow_sqls:
            print(f"\n[Agent] 处理SQL: {sql[:80]}...")
            # 3. 长链推理生成索引建议
            advice = self.advisor.generate_advice(sql, schema_info)
            index_ddl = advice.get("recommended_index", "")
            sql_rewrite = advice.get("sql_rewrite_suggestion", "")
            # 4. 影子库验证
            validation = self.validator.validate(sql, index_ddl, schema_info)
            results.append({
                "original_sql": sql,
                "analysis": advice.get("analysis", ""),
                "recommended_index": index_ddl,
                "sql_rewrite": sql_rewrite,
                "estimated_improvement": advice.get("estimated_improvement", ""),
                "validation": validation
            })

        self._print_report(results)

    def _print_report(self, results):
        print("\n" + "="*80)
        print("智能优化报告")
        print("="*80)
        for idx, res in enumerate(results, 1):
            print(f"\n--- 慢查询 {idx} ---")
            print(f"SQL: {res['original_sql']}")
            print(f"分析: {res['analysis']}")
            print(f"建议索引: {res['recommended_index']}")
            if res['sql_rewrite']:
                print(f"SQL重写: {res['sql_rewrite']}")
            print(f"预估提升: {res['estimated_improvement']}")
            print("验证结果:")
            val = res['validation']
            if 'error' in val:
                print(f"  错误: {val['error']}")
            else:
                print(f"  优化前计划:\n{val['plan_before']}")
                print(f"  优化后计划:\n{val['plan_after']}")
                print(f"  是否改善: {val['improved']}")

if __name__ == "__main__":
    # 初始化数据库（如果不存在）
    if not Path(DB_PATH).exists():
        print("[Init] 创建测试数据库及模拟数据...")
        init_test_database(DB_PATH)
    agent = IndexOptimizationAgent(DB_PATH, SHADOW_DB_PATH)
    agent.run()
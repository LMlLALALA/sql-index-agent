import os

# 数据库配置
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "test.db")
SHADOW_DB_PATH = os.path.join(BASE_DIR, "shadow_test.db")

# LLM 配置
OLLAMA_MODEL = "qwen2:7b"          # 可选: deepseek-coder:6.7b
USE_MOCK_LLM = True                # 若True则使用模拟规则（无需Ollama）

# 慢查询采集
SLOW_QUERY_LOG_TABLE = "slow_query_log"
MAX_SLOW_QUERIES = 2                # 演示取2条